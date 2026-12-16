"""
Check the scalar dielectric mixing rule
=======================================

Locate a cell containing both air and glass. Compare index averaging to the square root of averaged relative permittivity.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=101, method="conservative")
row, column = np.unravel_index(abs(mesh.material_fractions[0]-0.5).argmin(), mesh.mesh.shape)
fractions = mesh.material_fractions[:,row,column]
print("Linear average of indices", fractions@mesh.indices)
print("Effective scalar index", mesh.mesh[row,column])
np.testing.assert_allclose(mesh.mesh[row,column]**2, fractions@(mesh.indices**2))

# %%
mesh.plot(region="background")
