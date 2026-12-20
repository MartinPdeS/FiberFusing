"""
Map a hollow central defect
===========================

Sample the air core and its first ring of holes. The center cell should be air.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.photonic_crystal(radius=55e-6, pitch=16e-6, hole_radius=5e-6, core_radius=9e-6, rings=2)
mesh = guide.rasterize(wavelength=1.55e-6, resolution=301)
assert mesh.material_ids[150, 150] == 0

# %%
mesh.plot()
