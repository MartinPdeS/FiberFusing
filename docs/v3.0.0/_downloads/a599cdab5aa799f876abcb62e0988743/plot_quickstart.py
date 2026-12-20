"""
Measure the center core of a seven-fiber bundle
===============================================

Lengths are in meters. The SMF28 core has a radius of 4.1 µm.
"""

from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.hexagonal(
    center=Fiber.from_catalog(name="SMF28"),
    surrounding=Fiber.from_catalog(name="HI1060"),
    rings=1,
    fusion_degree=0.4,
)
section = bundle.rasterize(
    wavelength=1.55e-6,
    padding=20e-6,
    resolution=350,
    method="conservative",
)

grid = section.coordinate_system
core = section.material_fractions[section.names.index("0:core")]
print(section.refractive_index.shape)
print(f"Center core area = {core.sum() * grid.dx * grid.dy * 1e12:.3f} µm²")
