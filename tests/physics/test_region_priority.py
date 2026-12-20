"""Check continuous geometry independently of Cartesian sampling."""
import numpy as np
import pytest
from shapely import Point
from FiberFusing import Fiber, FiberBundle


def test_nested_material_priority(monkeypatch):
    """Preserve layer priority, analytical semiaxes and a displaced inclusion."""
    fiber = Fiber(name="nested", cladding=1.44, layers=(("cladding", 50e-6, 0), ("ring", 8e-6, 0.1), ("core", 3e-6, 0.08)))
    insert = Point(20e-6, -12e-6).buffer(2e-6)
    bundle = FiberBundle.circular(fiber=fiber, count=1, ellipticity=1.44, inserts=(("marker", insert, 1.47),))

    def reject_sampling(**kwargs):
        """Fail if evaluating materials invokes the Cartesian sampler."""
        pytest.fail("Continuous regions must be independent of sampling.")

    monkeypatch.setattr("FiberFusing.bundle.sample", reject_sampling)
    regions = bundle.material_regions(wavelength=1.55e-6)
    assert [region.name for region in regions] == ["background", "cladding", "0:ring", "0:core", "marker"]
    np.testing.assert_allclose(regions[3].ellipse, [0, 0, 2.5e-6, 3.6e-6], atol=1e-18)
    for point, expected in (
        ((0, 0), np.sqrt(1.44**2 + 0.1**2 + 0.08**2)),
        ((0, 6e-6), np.sqrt(1.44**2 + 0.1**2)),
        ((20e-6, -12e-6), 1.47),
        ((-12e-6, 20e-6), 1.44),
        ((60e-6, 0), 1.0),
    ):
        winner = next(region for region in reversed(regions) if region.polygon is None or region.polygon.covers(Point(point)))
        assert winner.index == pytest.approx(expected)
    with pytest.raises(ValueError, match="Wavelength"):
        bundle.material_regions(wavelength=0)
