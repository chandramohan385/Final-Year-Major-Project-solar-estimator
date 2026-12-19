import logging
import math
import numpy as np
import cv2
from typing import Tuple, Dict, Any, Optional
from shapely.geometry import Polygon, MultiPolygon

from app.ml.unet_model import LightweightUNet, HAS_TORCH

logger = logging.getLogger("solar-estimator.segmentation")

class NoRoofDetected(Exception):
    """No believable roof was found. The message is shown to the user."""
    def __init__(self, message: str = "No roof detected here. Centre the target on a roof, or use Draw roof to trace it."):
        super().__init__(message)


class RooftopSegmentationPipeline:
    """
    Precision Geospatial Computer Vision pipeline for satellite building extraction.
    Uses target-seeded GrabCut segmentation constrained strictly to the building under the
    reticle, preventing bleeding onto adjacent properties, village blocks, or skyscraper facades.
    """
    def __init__(self):
        self.model = None
        self.device = "cpu"
        self._init_model()

    def _init_model(self):
        if HAS_TORCH:
            try:
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
                self.model = LightweightUNet(n_channels=3, n_classes=1)
                self.model.to(self.device)
                self.model.eval()
                logger.info(f"Segmentation pipeline ready with PyTorch on {self.device}.")
            except Exception as e:
                logger.warning(f"PyTorch model init note: {e}.")
        else:
            logger.info("Running precision computer-vision rooftop segmentation pipeline.")

    @staticmethod
    def pixel_to_geo(u: float, v: float, proj: Dict[str, Any]) -> Tuple[float, float]:
        """
        Maps a 512x512 tile pixel coordinate (u, v) into exact standard
        WGS84 [longitude, latitude] coordinates using inverse Web Mercator projection.
        """
        px = proj["px"] + (u - 256.0)
        py = proj["py"] + (v - 256.0)
        n = proj["n"]
        xtile = px / 256.0
        ytile = py / 256.0
        lon = (xtile / n) * 360.0 - 180.0
        y_merc = math.pi * (1.0 - 2.0 * (ytile / n))
        lat = math.degrees(math.atan(math.sinh(y_merc)))
        return lon, lat

    # Checks that separate roofs from water, trees, roads and blank tiles. On 13 hand-picked
    # roofs and 10 non-roof spots, roofs scored contrast >= 16 and greenness <= 0.07, while
    # water and trees scored contrast <= 1 and greenness >= 0.19.
    MIN_CONTRAST = 8.0      # Lab colour distance between the outline and its surroundings
    MAX_GREENNESS = 0.15    # (2G - R - B) / (R + G + B)
    MIN_ROOF_M2 = 20.0
    BLANK_TILE_STD = 10.0   # Esri's "map data not yet available" tile is almost uniform
    SEARCH_RADII_PX = (55, 85, 130)  # about 16, 24 and 37 m in Hyderabad

    def extract_rooftop(self, img_rgb: np.ndarray, proj: Dict[str, Any]) -> Tuple[Polygon, bool]:
        """
        Finds the roof under the reticle (pixel 256, 256) with seeded GrabCut.
        Returns (polygon in lng/lat, may_be_cut_off). Raises NoRoofDetected instead of guessing.
        """
        if float(img_rgb.std()) < self.BLANK_TILE_STD:
            # Plain water is also near-uniform, but it is clearly coloured rather than grey
            if abs(self._greenness(img_rgb.reshape(-1, 3))) < 0.02:
                raise NoRoofDetected("No satellite imagery is available at this location.")

        # Widen the search only when the outline is cut off by the search window
        for radius in self.SEARCH_RADII_PX:
            contour = self._grabcut_contour(img_rgb, radius)
            if contour is None:
                raise NoRoofDetected()
            x, y, w, h = cv2.boundingRect(contour)
            cut_off = min(x, y) <= 257 - radius or max(x + w, y + h) >= 255 + radius
            if not cut_off:
                break

        area_m2 = cv2.contourArea(contour) * proj["gsd"] ** 2
        if area_m2 < self.MIN_ROOF_M2 or not self._looks_like_roof(img_rgb, contour):
            raise NoRoofDetected()

        approx = cv2.approxPolyDP(contour, 0.006 * cv2.arcLength(contour, True), True)
        if len(approx) < 3:
            raise NoRoofDetected()
        poly = Polygon([self.pixel_to_geo(int(p[0][0]), int(p[0][1]), proj) for p in approx])
        if not poly.is_valid:
            poly = poly.buffer(0)
        if isinstance(poly, MultiPolygon):
            poly = max(poly.geoms, key=lambda part: part.area)
        if poly.is_empty:
            raise NoRoofDetected()
        return poly, cut_off

    @staticmethod
    def _grabcut_contour(img_rgb: np.ndarray, radius: int) -> Optional[np.ndarray]:
        c, core = 256, 5
        mask = np.full((512, 512), cv2.GC_BGD, dtype=np.uint8)
        mask[c - radius:c + radius + 1, c - radius:c + radius + 1] = cv2.GC_PR_FGD
        mask[c - core:c + core + 1, c - core:c + core + 1] = cv2.GC_FGD
        cv2.setRNGSeed(0)  # same place, same answer
        try:
            cv2.grabCut(img_rgb, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
        except cv2.error as e:
            logger.warning(f"GrabCut failed: {e}")
            return None
        binary = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        near = [(cv2.pointPolygonTest(k, (float(c), float(c)), True), i) for i, k in enumerate(contours)]
        near = [n for n in near if n[0] >= -12.0]
        return contours[max(near)[1]] if near else None

    @staticmethod
    def _greenness(pixels: np.ndarray) -> float:
        r, g, b = pixels.astype(np.float64).mean(axis=0)
        return float((2 * g - r - b) / max(r + g + b, 1.0))

    @classmethod
    def _looks_like_roof(cls, img_rgb: np.ndarray, contour: np.ndarray) -> bool:
        inside = np.zeros(img_rgb.shape[:2], np.uint8)
        cv2.drawContours(inside, [contour], -1, 255, -1)
        ring = cv2.dilate(inside, np.ones((25, 25), np.uint8)) & ~cv2.dilate(inside, np.ones((5, 5), np.uint8))
        lab = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2LAB).astype(np.float64)
        contrast = np.linalg.norm(lab[inside > 0].mean(axis=0) - lab[ring > 0].mean(axis=0))
        return contrast >= cls.MIN_CONTRAST and cls._greenness(img_rgb[inside > 0]) <= cls.MAX_GREENNESS

    def predict_mask(self, rgb_image: np.ndarray) -> np.ndarray:
        """
        Splits an uploaded photo into bright and dark areas (Otsu threshold) and returns the
        bright mask. This is a rough stand-in until a trained model exists: it marks anything
        bright, including roads. Raises NoRoofDetected when the photo has no clear split.
        """
        gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
        _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        bright = mask > 0
        if bright.all() or not bright.any() or gray[bright].mean() - gray[~bright].mean() < 20:
            raise NoRoofDetected("No roof could be separated from the background in this image.")
        return bright.astype(np.uint8)

segmentation_pipeline = RooftopSegmentationPipeline()
