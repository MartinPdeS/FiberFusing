"""
Stream a rectangular field in parallel
======================================

Measure the area of one core without retaining the full three-dimensional fraction array. Adjacent row tiles share no cells.
"""

import numpy as np
from FiberFusing.coordinate_system import CoordinateSystem
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
grid = CoordinateSystem(nx=221, ny=157, x_min=-150e-6, x_max=150e-6, y_min=-90e-6, y_max=90e-6)
area = 0.
for rows, tile in pair.iter_tiles(grid=grid, wavelength=1.55e-6, rows=40, workers=2, method="conservative"):
    area += tile.material_fractions[2].sum()*grid.dx*grid.dy
print(f"Area {area*1e12:.3f} µm²")
np.testing.assert_allclose(area, np.pi*fiber.layers[-1][1]**2, rtol=1e-5, atol=0)

# %%
# Display the geometry used for the integration.

pair.plot()
