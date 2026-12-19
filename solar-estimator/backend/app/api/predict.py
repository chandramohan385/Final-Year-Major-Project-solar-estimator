import io
import base64
import logging
from typing import Optional, Dict, Any, List, Union
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from PIL import Image, UnidentifiedImageError
from shapely.geometry import Polygon
import numpy as np

from app.services.geo_engine import geo_engine
from app.services.imagery import imagery_service
from app.ml.segmentation import segmentation_pipeline, NoRoofDetected
from app.core.supabase import supabase_service

MIN_DRAWN_ROOF_M2 = 10.0

logger = logging.getLogger("solar-estimator.predict")

router = APIRouter()

class EstimationRequest(BaseModel):
    latitude: float = Field(..., ge=-85, le=85, description="Target site latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Target site longitude")
    zoom: int = Field(default=18, description="Map zoom level, stored with the scan")
    address: Optional[str] = Field(default=None, description="Optional textual address")
    ghi_override: Optional[float] = Field(default=None, gt=0, description="Manual GHI solar irradiance override (kWh/m²/yr)")
    panel_efficiency: float = Field(default=0.20, ge=0.05, le=0.35, description="Solar panel efficiency (0.20 for 20%)")
    performance_ratio: float = Field(default=0.75, ge=0.3, le=1.0, description="System performance ratio / losses")
    electricity_rate: float = Field(default=7.50, gt=0, description="Tariff in INR per kWh (Indian sites only)")
    cost_per_kwp: float = Field(default=55000.0, gt=0, description="Installed cost in INR per kWp (Indian sites only)")
    custom_polygon: Optional[Union[Dict[str, Any], List[Any]]] = Field(default=None, description="Optional user-drawn polygon: GeoJSON or a [[lng, lat], ...] ring")
    save: bool = Field(default=True, description="Keep this result in the scan history")

class EstimationResponse(BaseModel):
    total_area_m2: float
    usable_area_m2: float
    annual_energy_kwh: float
    carbon_offset_tons: float
    payback_years: float
    roi_percentage: float
    rooftop_polygon_geojson: dict
    trees_equivalent: int
    estimated_cost: float
    subsidy_amount: float
    net_cost: float
    currency_symbol: str
    currency_code: str
    subsidy_name: str
    building_category: str
    annual_savings: float
    estimated_panels: int
    system_capacity_kw: float
    solar_irradiance_kwh_m2: float
    irradiance_source: str
    co2_factor_used: float
    state_applied: str
    electricity_rate: float
    cost_per_kwp: float
    panel_efficiency: float
    performance_ratio: float
    address: str
    warning: Optional[str] = None

def parse_polygon(cp: Union[Dict[str, Any], List[Any]]) -> Polygon:
    """Reads a drawn roof from GeoJSON or a bare ring; raises ValueError with a user-facing message."""
    try:
        if isinstance(cp, dict):
            if cp.get("type") == "FeatureCollection":
                cp = cp["features"][0]
            if cp.get("type") == "Feature":
                cp = cp["geometry"]
            cp = cp["coordinates"]
        ring = cp[0] if isinstance(cp[0][0], (list, tuple)) else cp
        poly = Polygon([(float(p[0]), float(p[1])) for p in ring])
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError("The drawn roof could not be read. It needs at least 3 corners.")
    if not poly.is_valid:
        raise ValueError("The roof outline crosses itself. Please redraw it.")
    return poly

@router.post("/estimate", response_model=EstimationResponse)
@router.post("/predict", response_model=EstimationResponse)
async def estimate_solar_potential(payload: EstimationRequest):
    lat, lng = payload.latitude, payload.longitude
    warning = None

    # 1. Roof outline: drawn by the user, or detected in the satellite image
    try:
        if payload.custom_polygon:
            poly = parse_polygon(payload.custom_polygon)
        else:
            tile_rgb, proj = await imagery_service.fetch_satellite_tile(lat, lng, payload.zoom)
            if tile_rgb is None:
                raise HTTPException(status_code=503, detail="Satellite imagery could not be downloaded. Please try again.")
            poly, cut_off = segmentation_pipeline.extract_rooftop(tile_rgb, proj)
            if cut_off:
                warning = "This roof is larger than the scan window, so the outline may be incomplete. Check it or use Draw roof."
    except (NoRoofDetected, ValueError) as e:
        raise HTTPException(status_code=422, detail=str(e))

    ring = [list(p) for p in poly.exterior.coords]
    area_m2 = geo_engine.calculate_polygon_geodesic_area(ring, ring[0][1])
    if area_m2 < MIN_DRAWN_ROOF_M2:
        raise HTTPException(status_code=422, detail=f"The roof outline is too small ({area_m2:.1f} m²) to hold solar panels.")

    # 2. Solar irradiance
    if payload.ghi_override:
        irradiance, source = payload.ghi_override, "Manual"
    else:
        irradiance, source = await geo_engine.fetch_nasa_ghi(lat, lng)

    # 3. Energy, carbon and cost
    metrics = geo_engine.calculate_potential(
        total_area_m2=area_m2,
        latitude=lat,
        longitude=lng,
        irradiance=irradiance,
        panel_efficiency=payload.panel_efficiency,
        performance_ratio=payload.performance_ratio,
        electricity_rate=payload.electricity_rate,
        cost_per_kwp=payload.cost_per_kwp,
    )
    geojson_data = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "id": "roof-1",
            "properties": {
                "id": "roof-1",
                "name": "Drawn Rooftop" if payload.custom_polygon else "Detected Rooftop",
                "area_m2": metrics["usable_area_m2"],
                "gross_area_m2": metrics["total_area_m2"],
                "panel_capacity": metrics["estimated_panels"],
                "system_kwp": metrics["system_capacity_kw"],
                "annual_kwh": metrics["annual_energy_kwh"],
                "active": True,
            },
            "geometry": {"type": "Polygon", "coordinates": [ring]},
        }],
    }
    result = {
        **metrics,
        "irradiance_source": source,
        "address": payload.address or f"{lat:.5f}, {lng:.5f}",
        "warning": warning,
    }

    response = {**result, "rooftop_polygon_geojson": geojson_data}
    if not payload.save:
        return response

    # 4. Keep the scan in history; a storage failure must not lose the result
    try:
        await supabase_service.save_scan_report({
            "latitude": lat,
            "longitude": lng,
            "zoom": payload.zoom,
            **{k: result[k] for k in (
                "address", "total_area_m2", "usable_area_m2", "annual_energy_kwh",
                "carbon_offset_tons", "payback_years", "roi_percentage")},
            "rooftop_polygon_geojson": geojson_data,
            "metrics": result,
        })
    except Exception as e:
        logger.warning(f"Scan was not saved: {e}")

    return response

@router.post("/segment-image")
async def segment_uploaded_image(
    file: UploadFile = File(...),
    panel_efficiency: float = Form(0.20, ge=0.05, le=0.35),
    performance_ratio: float = Form(0.75, ge=0.3, le=1.0),
    electricity_rate: float = Form(7.50, gt=0),
    pixel_resolution_m: float = Form(0.25, gt=0, le=5),
    solar_irradiance: Optional[float] = Form(None),
    cost_per_kwp: float = Form(55000.0, gt=0)
):
    """
    Estimates solar potential from an uploaded aerial photo. `pixel_resolution_m` is the
    ground size of one pixel in the original photo. Costs assume an Indian site.
    """
    try:
        rgb_image, orig_size = imagery_service.process_uploaded_image(await file.read())
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=422, detail="This file could not be read as an image.")
    try:
        mask = segmentation_pipeline.predict_mask(rgb_image)
    except NoRoofDetected as e:
        raise HTTPException(status_code=422, detail=str(e))

    # The photo was resized to 512x512, so each mask pixel covers more (or less) ground
    pixel_area = pixel_resolution_m ** 2 * (orig_size[0] * orig_size[1]) / mask.size
    total_area = float(mask.sum()) * pixel_area
    metrics = geo_engine.calculate_potential(
        total_area_m2=total_area,
        irradiance=solar_irradiance or 1957.3,  # NASA POWER value for Hyderabad
        panel_efficiency=panel_efficiency,
        performance_ratio=performance_ratio,
        electricity_rate=electricity_rate,
        cost_per_kwp=cost_per_kwp,
    )

    rgba_overlay = np.zeros((*mask.shape, 4), dtype=np.uint8)
    rgba_overlay[mask == 1] = [0, 245, 212, 175]
    overlay_buffer = io.BytesIO()
    Image.fromarray(rgba_overlay).save(overlay_buffer, format="PNG")
    mask_base64 = base64.b64encode(overlay_buffer.getvalue()).decode("utf-8")

    return {
        "success": True,
        "filename": file.filename,
        "original_dimensions": orig_size,
        "building_pixels": int(mask.sum()),
        **metrics,
        "mask_png_base64": f"data:image/png;base64,{mask_base64}"
    }
