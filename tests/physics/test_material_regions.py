"""Verify wavelength-dependent continuous material regions."""
import numpy as np
from FiberFusing import Fiber, FiberBundle, Material


def test_material_regions():
    """Match the sampling order and retain analytical core dimensions."""
    fiber = Fiber.from_catalog(name="SMF28", cladding=Material.fused_silica)
    bundle = FiberBundle.circular(fiber=fiber, count=1)
    for wavelength in (1.31e-6, 1.55e-6):
        regions = bundle.material_regions(wavelength=wavelength)
        assert regions[0].polygon is None
        assert regions[1].index == Material.fused_silica(wavelength)
        assert regions[1].polygon.covers(regions[2].polygon)
        assert regions[2].ellipse[2] == fiber.layers[1][1]
        sampled = bundle.rasterize(wavelength=wavelength, resolution=21)
        assert tuple(region.name for region in regions) == sampled.names
        np.testing.assert_array_equal([region.index for region in regions], sampled.indices)
