"""
Resolve the waist on a fixed grid
==================================

A fixed field of view gives fewer cells across a shrinking core.
Measure the area error at the waist for three independent grids.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle
from FiberFusing.coordinate_system import CoordinateSystem

fiber = Fiber.from_catalog(name="SMF28")
bundle = FiberBundle.circular(fiber=fiber, count=1)
device = bundle.taper(length=20e-3, waist_ratio=0.2)
waist = device.at(z=device.length)
radius = fiber.layers[-1][1] * waist.core_scale
counts = [65, 129, 257]

# %%
# Compare a center test with fractional cell coverage over the same
# 140 µm window. The signed error can change sign under refinement.

figure = go.Figure()
for method in ("binary", "conservative"):
    errors = []
    for count in counts:
        grid = CoordinateSystem(nx=count, ny=count, x_min=-70e-6, x_max=70e-6, y_min=-70e-6, y_max=70e-6)
        mesh = waist.rasterize(wavelength=1.55e-6, grid=grid, method=method)
        area = mesh.material_fractions[2].sum() * grid.dx * grid.dy
        errors.append(100 * (area / (np.pi * radius**2) - 1))
    print(method, "area errors (%)", np.round(errors, 5))
    figure.add_bar(x=[str(count) for count in counts], y=errors, name=method)
figure.update_layout(template="plotly_white", xaxis_title="Cells per axis", xaxis_type="category", yaxis_title="Core area error (%)")
figure.show()
