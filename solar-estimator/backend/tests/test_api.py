import io
import sqlite3

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core import supabase
from app.main import app
from app.services.geo_engine import geo_engine
from app.services.imagery import imagery_service

client = TestClient(app)
LAT, LNG = 17.385, 78.4867
SQUARE = [[LNG, LAT], [LNG + 1e-4, LAT], [LNG + 1e-4, LAT + 1e-4], [LNG, LAT + 1e-4]]


def scene(background, roof=None, half=25):
    """512x512 noisy ground with an optional square roof in the centre."""
    rng = np.random.default_rng(0)
    img = np.zeros((512, 512, 3)) + background
    if roof is not None:
        img[256 - half:256 + half, 256 - half:256 + half] = roof
    return np.clip(img + rng.normal(0, 4, img.shape), 0, 255).astype(np.uint8)


@pytest.fixture
def tile(monkeypatch):
    """Offline stand-ins for Esri and NASA. Set tile['img'] to choose the scene."""
    state = {"img": None}

    async def fake_tile(lat, lng, zoom=18):
        return state["img"], imagery_service.get_projection_metadata(lat, lng)

    async def fake_ghi(lat, lng):
        return 1957.3, "NASA POWER"

    monkeypatch.setattr(imagery_service, "fetch_satellite_tile", fake_tile)
    monkeypatch.setattr(geo_engine, "fetch_nasa_ghi", fake_ghi)
    return state


def estimate(**extra):
    return client.post("/api/v1/estimate", json={"latitude": LAT, "longitude": LNG, **extra})


def test_finds_roof(tile):
    tile["img"] = scene([110, 85, 60], [205, 200, 190])
    r = estimate()
    assert r.status_code == 200
    gsd = imagery_service.get_projection_metadata(LAT, LNG)["gsd"]
    assert r.json()["total_area_m2"] == pytest.approx((50 * gsd) ** 2, rel=0.1)
    assert r.json()["warning"] is None


def test_widens_search_for_large_roof(tile):
    tile["img"] = scene([110, 85, 60], [205, 200, 190], half=75)
    gsd = imagery_service.get_projection_metadata(LAT, LNG)["gsd"]
    assert estimate().json()["total_area_m2"] == pytest.approx((150 * gsd) ** 2, rel=0.1)


@pytest.mark.parametrize("ground", [[38, 70, 50], [45, 75, 45], [204, 204, 204]], ids=["lake", "trees", "blank tile"])
def test_no_roof_is_an_error(tile, ground):
    tile["img"] = scene(ground)
    r = estimate()
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str)


def test_missing_imagery_is_an_error(tile):
    assert estimate().status_code == 503


def test_settings_change_the_result(tile):
    base = estimate(custom_polygon=SQUARE).json()
    assert estimate(custom_polygon=SQUARE, panel_efficiency=0.25).json()["annual_energy_kwh"] > base["annual_energy_kwh"]
    assert estimate(custom_polygon=SQUARE, electricity_rate=15).json()["payback_years"] < base["payback_years"]


@pytest.mark.parametrize("polygon", [
    SQUARE[:2],
    [SQUARE[0], SQUARE[2], SQUARE[1], SQUARE[3]],
    [[LNG, LAT], [LNG + 1e-6, LAT], [LNG, LAT + 1e-6]],
], ids=["two corners", "crosses itself", "tiny"])
def test_bad_polygon(tile, polygon):
    assert estimate(custom_polygon=polygon).status_code == 422


def test_bad_coordinates():
    assert client.post("/api/v1/estimate", json={"latitude": 999, "longitude": 78}).status_code == 422


def test_saved_scan_keeps_full_result(tile):
    result = estimate(custom_polygon=SQUARE, address="Saved site").json()
    saved = next(s for s in client.get("/api/v1/reports").json()["scans"] if s["address"] == "Saved site")
    for key, value in result.items():
        assert saved[key] == value, key


def test_reopened_scan_is_not_saved_twice(tile):
    assert estimate(custom_polygon=SQUARE, address="Reopened site", save=False).status_code == 200
    assert all(s["address"] != "Reopened site" for s in client.get("/api/v1/reports").json()["scans"])


def test_old_database_is_upgraded(tmp_path, monkeypatch):
    path = str(tmp_path / "old.db")
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE processed_scans (id TEXT PRIMARY KEY, created_at TEXT)")
    db.execute("INSERT INTO processed_scans VALUES ('a', 'b')")
    db.commit()
    monkeypatch.setattr(supabase, "DB_PATH", path)
    supabase.init_local_db()
    supabase.init_local_db()
    assert db.execute("SELECT id, metrics_json FROM processed_scans").fetchall() == [("a", None)]


def upload(size, **data):
    img = np.full((size, size, 3), 60, np.uint8)
    img[: size // 2] = 210
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, "PNG")
    return client.post("/api/v1/segment-image", files={"file": ("a.png", buf.getvalue())}, data=data)


def test_upload_uses_resolution_and_photo_size():
    assert upload(1024, pixel_resolution_m=0.1).json()["total_area_m2"] == pytest.approx(1024 * 512 * 0.01, rel=0.02)
    assert upload(512, pixel_resolution_m=0.5).json()["total_area_m2"] == pytest.approx(512 * 256 * 0.25, rel=0.02)


def test_upload_rejects_plain_or_broken_images():
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), (120, 120, 120)).save(buf, "PNG")
    assert client.post("/api/v1/segment-image", files={"file": ("a.png", buf.getvalue())}).status_code == 422
    assert client.post("/api/v1/segment-image", files={"file": ("a.png", b"not an image")}).status_code == 422
