"""
Place stress rods in a PANDA layout
===================================

Measure the geometry of the two stress rods. Their scalar indices describe no stress or birefringence.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.panda(fiber=fiber, rod_radius=11e-6, offset=24e-6, rod_index=1.46)
mesh = guide.rasterize(wavelength=1.55e-6, resolution=201)
print(mesh.names)

# %%
mesh.plot(region="rod +1")
