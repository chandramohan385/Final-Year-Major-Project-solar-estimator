import json
from pathlib import Path

import pytest

from app.services.geo_engine import geo_engine

CASES = json.loads((Path(__file__).parents[2] / "solar_cases.json").read_text(encoding="utf8"))


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_shared_cases(case):
    i = case["in"]
    got = geo_engine.calculate_potential(
        i["area"], i["lat"], i["lng"], irradiance=i["ghi"], panel_efficiency=i["eff"],
        performance_ratio=i["pr"], electricity_rate=i["rate"], cost_per_kwp=i["cost"])
    for key, want in case["out"].items():
        assert got[key] == (want if isinstance(want, str) else pytest.approx(want, abs=0.051)), key


def test_no_size_jump():
    """One more square metre never adds more than one panel, and never removes one."""
    panels = [geo_engine.calculate_potential(a)["estimated_panels"] for a in range(10, 1500)]
    assert all(0 <= b - a <= 1 for a, b in zip(panels, panels[1:]))


@pytest.mark.parametrize("kw,want", [(1, 30000), (2, 60000), (2.4, 67200), (2.8, 74400), (3, 78000), (4.8, 78000)])
def test_subsidy_slabs(kw, want):
    assert geo_engine.pm_surya_ghar_subsidy(kw) == want


def test_area_of_known_square():
    d_lat, d_lng = 10 / 110660, 10 / 106260  # about 10 m at 17.385 N
    ring = [[78.0, 17.385], [78.0 + d_lng, 17.385], [78.0 + d_lng, 17.385 + d_lat], [78.0, 17.385 + d_lat], [78.0, 17.385]]
    assert geo_engine.calculate_polygon_geodesic_area(ring, 17.385) == pytest.approx(100, rel=0.01)
