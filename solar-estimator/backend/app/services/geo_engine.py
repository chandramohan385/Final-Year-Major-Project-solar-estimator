import math
import httpx
import logging
from typing import Dict, Any, List, Tuple, Optional
from app.core.config import settings, INDIA_GRID_CO2_FACTOR

logger = logging.getLogger("solar-estimator.geo_engine")

class GeospatialMathEngine:
    """Geospatial calculations and physical solar energy modeling engine."""
    
    _ghi_cache: Dict[str, float] = {}

    @staticmethod
    def estimate_solar_irradiance(latitude: float, longitude: float) -> float:
        """
        Estimates global horizontal irradiance (GHI in kWh/m²/year)
        based on geographical latitude and atmospheric clearance index.
        Used as an instant mathematical fallback.
        """
        abs_lat = abs(latitude)
        if abs_lat <= 25:
            base_ghi = 2150 - (abs_lat * 12)
        elif abs_lat <= 45:
            base_ghi = 1850 - ((abs_lat - 25) * 22)
        else:
            base_ghi = 1410 - ((abs_lat - 45) * 20)
            
        regional_factor = 1.0 + 0.05 * math.sin(math.radians(longitude * 2))
        return round(max(850.0, min(2400.0, base_ghi * regional_factor)), 1)

    @classmethod
    async def fetch_nasa_ghi(cls, latitude: float, longitude: float) -> Tuple[float, str]:
        """
        Fetches climatological Global Horizontal Irradiance (GHI in kWh/m²/yr)
        from NASA POWER Climatology API (All Sky Surface Shortwave Downward Irradiance).
        Returns (GHI, source). Only real NASA values are cached, so an outage is retried next time.
        """
        cache_key = f"{round(latitude, 2)},{round(longitude, 2)}"
        if cache_key in cls._ghi_cache:
            return cls._ghi_cache[cache_key], "NASA POWER"

        try:
            url = (
                f"https://power.larc.nasa.gov/api/temporal/climatology/point"
                f"?parameters=ALLSKY_SFC_SW_DWN"
                f"&community=RE"
                f"&longitude={longitude:.4f}&latitude={latitude:.4f}"
                f"&format=JSON"
            )
            async with httpx.AsyncClient(timeout=4.5) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    data = resp.json()
                    daily_ghi = data.get("properties", {}).get("parameter", {}).get("ALLSKY_SFC_SW_DWN", {}).get("ANN")
                    if daily_ghi and daily_ghi > 0:
                        annual_ghi = round(float(daily_ghi) * 365.25, 1)
                        cls._ghi_cache[cache_key] = annual_ghi
                        logger.info(f"Retrieved NASA POWER GHI for ({latitude}, {longitude}): {annual_ghi} kWh/m²/yr")
                        return annual_ghi, "NASA POWER"
        except Exception as e:
            logger.warning(f"NASA POWER API unavailable or timed out ({e}). Using algorithmic irradiance estimate.")

        fallback = cls.estimate_solar_irradiance(latitude, longitude)
        return fallback, "Latitude estimate"

    @classmethod
    def calculate_polygon_geodesic_area(cls, ring_coords: List[List[float]], center_lat: float) -> float:
        """
        Calculates exact metric ground area in m² for a polygon ring given as [[lng, lat], ...]
        using ellipsoidal metric projection around center_lat.
        """
        if not ring_coords or len(ring_coords) < 3:
            return 0.0
        
        # Metric conversion factors at center latitude
        lat_rad = math.radians(center_lat)
        m_per_deg_lat = 111132.954 - 559.822 * math.cos(2 * lat_rad) + 1.175 * math.cos(4 * lat_rad)
        m_per_deg_lng = 111412.84 * math.cos(lat_rad) - 93.5 * math.cos(3 * lat_rad)
        
        # Project each vertex to local metric meters (x, y) relative to ring_coords[0]
        x0, y0 = ring_coords[0][0], ring_coords[0][1]
        pts = []
        for p in ring_coords:
            x = (p[0] - x0) * m_per_deg_lng
            y = (p[1] - y0) * m_per_deg_lat
            pts.append((x, y))
            
        # Standard Shoelace formula in metric meters
        area_sum = 0.0
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            area_sum += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
            
        return round(abs(area_sum) * 0.5, 2)

    @classmethod
    def get_regional_profile(cls, latitude: float, longitude: float) -> Dict[str, Any]:
        """
        Intelligently resolves regional electricity grid, emission factor,
        currency symbol, and tariff rates from geographical coordinates.
        """
        # India Bounding Box: 6.5N - 37.5N, 68.0E - 97.5E
        if 6.5 <= latitude <= 37.5 and 68.0 <= longitude <= 97.5:
            return {
                "country": "India",
                "grid_name": "Indian Grid (CEA v22)",
                "co2_factor": INDIA_GRID_CO2_FACTOR,
                "currency_symbol": "₹",
                "currency_code": "INR",
                "electricity_rate": 7.50,
                "cost_per_kwp": 55000.0,
                "is_india": True,
                "subsidy_name": "PM Surya Ghar (DBT)"
            }
        
        # United States & Canada: 24.0N - 50.0N, -125.0W to -65.0W
        if 24.0 <= latitude <= 50.0 and -125.0 <= longitude <= -65.0:
            is_california = 32.5 <= latitude <= 42.0 and -124.5 <= longitude <= -114.0
            return {
                "country": "United States",
                "grid_name": "California (CAISO Grid)" if is_california else "US eGRID Subregion",
                "co2_factor": 0.23 if is_california else 0.38,
                "currency_symbol": "$",
                "currency_code": "USD",
                "electricity_rate": 0.24 if is_california else 0.18,
                "cost_per_kwp": 1800.0,
                "is_india": False,
                "subsidy_name": "Federal ITC (30%)"
            }
        
        # Europe: 35.0N - 65.0N, -10.0W to 35.0E
        if 35.0 <= latitude <= 65.0 and -10.0 <= longitude <= 35.0:
            return {
                "country": "Europe",
                "grid_name": "ENTSO-E European Grid",
                "co2_factor": 0.26,
                "currency_symbol": "€",
                "currency_code": "EUR",
                "electricity_rate": 0.28,
                "cost_per_kwp": 1200.0,
                "is_india": False,
                "subsidy_name": "EU Clean Energy Grant"
            }
        
        # UAE / Middle East: 20.0N - 32.0N, 45.0E to 60.0E
        if 20.0 <= latitude <= 32.0 and 45.0 <= longitude <= 60.0:
            return {
                "country": "UAE",
                "grid_name": "DEWA Regional Grid",
                "co2_factor": 0.42,
                "currency_symbol": "AED ",
                "currency_code": "AED",
                "electricity_rate": 0.38,
                "cost_per_kwp": 4200.0,
                "is_india": False,
                "subsidy_name": "Shams Dubai Initiative"
            }
        
        # Japan: 30.0N - 46.0N, 128.0E to 146.0E
        if 30.0 <= latitude <= 46.0 and 128.0 <= longitude <= 146.0:
            return {
                "country": "Japan",
                "grid_name": "TEPCO Regional Grid",
                "co2_factor": 0.45,
                "currency_symbol": "¥",
                "currency_code": "JPY",
                "electricity_rate": 28.0,
                "cost_per_kwp": 240000.0,
                "is_india": False,
                "subsidy_name": "Tokyo Metropolitan Subsidy"
            }
        
        # Australia: -45.0S to -10.0S, 112.0E to 155.0E
        if -45.0 <= latitude <= -10.0 and 112.0 <= longitude <= 155.0:
            return {
                "country": "Australia",
                "grid_name": "NEM Australian Grid",
                "co2_factor": 0.58,
                "currency_symbol": "A$",
                "currency_code": "AUD",
                "electricity_rate": 0.29,
                "cost_per_kwp": 1400.0,
                "is_india": False,
                "subsidy_name": "STC Solar Rebate"
            }
        
        # Global Fallback
        return {
            "country": "International",
            "grid_name": "IEA Global Baseline Grid",
            "co2_factor": 0.48,
            "currency_symbol": "$",
            "currency_code": "USD",
            "electricity_rate": 0.20,
            "cost_per_kwp": 1500.0,
            "is_india": False,
            "subsidy_name": "Clean Energy Tax Credit"
        }

    # Usable area (m²) by gross roof area (m²). Houses keep the household-scale sizing
    # (about 1.6-4.8 kWp up to 250 m²); the share then rises smoothly to
    # DEFAULT_USABLE_RATIO at 1000 m², so there is no jump at any roof size.
    USABLE_AREA_CURVE = [
        (0.0, 0.0), (40.0, 8.0), (80.0, 12.0), (120.0, 16.0), (250.0, 24.0),
        (1000.0, 1000.0 * settings.DEFAULT_USABLE_RATIO),
    ]
    RESIDENTIAL_MAX_M2 = 250.0

    @classmethod
    def usable_area_for(cls, total_area_m2: float) -> float:
        """Usable roof area: continuous and never decreasing with gross area."""
        curve = cls.USABLE_AREA_CURVE
        if total_area_m2 >= curve[-1][0]:
            return total_area_m2 * settings.DEFAULT_USABLE_RATIO
        for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
            if total_area_m2 <= x1:
                return y0 + (y1 - y0) * (max(total_area_m2, 0.0) - x0) / (x1 - x0)
        return 0.0

    @staticmethod
    def pm_surya_ghar_subsidy(capacity_kw: float) -> float:
        """Rs 30,000/kW for the first 2 kW, Rs 18,000 for the third kW, capped at Rs 78,000."""
        return round(min(capacity_kw, 2.0) * 30000.0 + min(max(capacity_kw - 2.0, 0.0), 1.0) * 18000.0, 2)

    @classmethod
    def calculate_potential(
        cls,
        total_area_m2: float,
        latitude: float = 17.385,
        longitude: float = 78.4867,
        irradiance: Optional[float] = None,
        panel_efficiency: float = 0.20,
        performance_ratio: float = 0.75,
        electricity_rate: float = 7.50,
        cost_per_kwp: float = 55000.0,
    ) -> Dict[str, Any]:
        """
        Roof area -> panels, capacity, yearly energy, CO2, cost, payback and 25-year ROI.
        `electricity_rate` and `cost_per_kwp` are in INR and apply to Indian sites only;
        elsewhere the regional values are used.
        Keep in step with frontend/src/utils/solar.js (shared cases: solar-estimator/solar_cases.json).
        """
        total_area = float(total_area_m2)
        profile = cls.get_regional_profile(latitude, longitude)
        is_india = profile["is_india"]
        rate = electricity_rate if is_india else profile["electricity_rate"]
        unit_cost = cost_per_kwp if is_india else profile["cost_per_kwp"]

        target_usable = cls.usable_area_for(total_area)
        panels = max(1, math.floor(target_usable / settings.DEFAULT_MODULE_AREA_M2 + 1e-9))
        # 1 kW/m² test irradiance: a 2 m² module at 20% efficiency is rated 400 W
        panel_w = 1000.0 * settings.DEFAULT_MODULE_AREA_M2 * panel_efficiency
        capacity_kw = round(panels * panel_w / 1000.0, 2)

        is_residential = total_area <= cls.RESIDENTIAL_MAX_M2
        total_capex = round(capacity_kw * unit_cost, 2)
        if not is_residential:
            subsidy = 0.0
        elif is_india:
            subsidy = cls.pm_surya_ghar_subsidy(capacity_kw)
        else:
            subsidy = round(total_capex * 0.30, 2)
        net_cost = round(max(total_capex - subsidy, 0.0), 2)

        ghi = irradiance if (irradiance is not None and irradiance > 0) else cls.estimate_solar_irradiance(latitude, longitude)
        annual_energy = capacity_kw * ghi * performance_ratio
        carbon_tons = annual_energy * profile["co2_factor"] / 1000.0
        annual_savings = annual_energy * rate

        # 0.7%/year degradation; 8% of savings reserved for O&M and inverter replacement
        lifetime_savings = annual_savings * 0.92 * sum(
            (1.0 - settings.ANNUAL_DEGRADATION_RATE) ** yr for yr in range(25)
        )
        return {
            "total_area_m2": round(total_area, 1),
            "usable_area_m2": round(target_usable, 1),
            "solar_irradiance_kwh_m2": ghi,
            "annual_energy_kwh": round(annual_energy, 1),
            "carbon_offset_tons": round(carbon_tons, 2),
            "co2_factor_used": profile["co2_factor"],
            "state_applied": profile["grid_name"],
            "currency_symbol": profile["currency_symbol"],
            "currency_code": profile["currency_code"],
            "subsidy_name": profile["subsidy_name"],
            "trees_equivalent": round(carbon_tons * 45),
            "estimated_cost": total_capex,
            "subsidy_amount": subsidy,
            "net_cost": net_cost,
            "building_category": "Residential House" if is_residential else "Commercial / Industrial Complex",
            "annual_savings": round(annual_savings, 2),
            "payback_years": round(net_cost / max(annual_savings, 1.0), 1),
            "roi_percentage": round((lifetime_savings - net_cost) / max(net_cost, 1.0) * 100.0, 1),
            "estimated_panels": panels,
            "system_capacity_kw": capacity_kw,
            "electricity_rate": rate,
            "cost_per_kwp": unit_cost,
            "panel_efficiency": panel_efficiency,
            "performance_ratio": performance_ratio,
        }

geo_engine = GeospatialMathEngine()
