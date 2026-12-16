"""
How much glass fits in one cell?
================================

The same 8.2 µm core can occupy very different numbers of cells as its
center moves across a grid. Hold the geometry and sampling points fixed
to compare three estimates of its area. The grid spacing is 1.25 µm.
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from FiberFusing import Fiber, FiberBundle
from FiberFusing.coordinate_system import CoordinateSystem

fiber = Fiber.from_catalog(name="SMF28")
radius = fiber.layers[-1][1]
bundle = FiberBundle(fibers=(fiber,), positions=((0.35e-6, -0.2e-6),))
grid = CoordinateSystem(nx=121, ny=121, x_min=-75e-6, x_max=75e-6, y_min=-75e-6, y_max=75e-6)
methods = {"binary": "Cell center", "supersampling": "4 × 4 subcells", "conservative": "Polygon overlap"}
fractions = {}
for method in methods:
    section = bundle.rasterize(wavelength=1.55e-6, grid=grid, method=method, samples=4)
    fractions[method] = section.material_fractions[section.names.index("0:core")]

# %%
# The orange outline marks the analytical circle. Color encodes the fraction
# of each cell inside the core. Summing these fractions and multiplying by
# cell area gives an estimate to compare with the analytical area.

figure = make_subplots(cols=3, subplot_titles=list(methods.values()), horizontal_spacing=0.05)
for column, method in enumerate(methods, 1):
    coverage = fractions[method]
    area = coverage.sum() * grid.dx * grid.dy
    error = abs(area / (np.pi * radius**2) - 1)
    print(f"{method:14}   {area * 1e12:.5f} µm²   {error:.5%} error")
    figure.add_heatmap(x=grid.x_vector * 1e6, y=grid.y_vector * 1e6, z=coverage, coloraxis="coloraxis",
                       hovertemplate="Coverage %{z:.3%}<extra></extra>", xgap=1, ygap=1, row=1, col=column)
    figure.add_shape(type="circle", x0=0.35 - radius * 1e6, x1=0.35 + radius * 1e6,
                     y0=-0.2 - radius * 1e6, y1=-0.2 + radius * 1e6, line_color="#e47628", row=1, col=column)
    figure.update_xaxes(title_text=f"{error:.5%} area error", row=1, col=column)
    figure.update_yaxes(scaleanchor="x" if column == 1 else f"x{column}", row=1, col=column)
figure.update_xaxes(range=[-6.875, 6.875], showticklabels=False, constrain="domain")
figure.update_yaxes(range=[-6.875, 6.875], showticklabels=False, constrain="domain")
figure.update_layout(template="plotly_white", height=430, margin=dict(t=60, l=20, r=20, b=110),
                     coloraxis=dict(cmin=0, cmax=1, colorscale=["#f1f6fa", "#51c4bf", "#09466b"],
                                    colorbar=dict(orientation="h", len=0.65, y=-0.46, thickness=12, title="Core fraction")))
figure.show()

# %%
# A change of grid origin can change which cells cross the boundary.
# Sweep the core across one grid interval with the same vertical offset.
# Conservative sampling integrates a 1024-sided polygon, so a small
# residual remains even when the grid fully contains the core.

offsets = np.linspace(0, grid.dx, 25)
errors = {method: [] for method in methods}
for offset in offsets:
    shifted = FiberBundle(fibers=(fiber,), positions=((offset, -0.2e-6),))
    for method in methods:
        section = shifted.rasterize(wavelength=1.55e-6, grid=grid, method=method, samples=4)
        fraction = section.material_fractions[section.names.index("0:core")]
        area = fraction.sum() * grid.dx * grid.dy
        errors[method].append(abs(area / (np.pi * radius**2) - 1))
assert max(errors["conservative"]) < 1e-5

# %%
# The vertical scale is logarithmic. A factor of ten separates successive
# powers of ten. This test measures area alone.

figure = go.Figure()
for (method, title), color in zip(methods.items(), ("#bc5424", "#177d80", "#173e64")):
    figure.add_scatter(x=offsets * 1e6, y=np.array(errors[method]) * 100, name=title, line_color=color)
figure.update_layout(template="plotly_white", xaxis_title="Horizontal core offset (µm)",
                     yaxis_title="Absolute area error (%)", yaxis_type="log", legend_orientation="h")
figure.show()
