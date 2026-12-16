"""
How much glass fits in one cell?
================================

The same 8.2 µm core can occupy very different numbers of cells as its
center moves across a grid. Hold the geometry and sampling points fixed
to compare three estimates of its area. The grid spacing is 1.25 µm.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle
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

palette = LinearSegmentedColormap.from_list("coverage", ["#f1f6fa", "#51c4bf", "#09466b"])
figure, axes = plt.subplots(1, 3, figsize=(10, 4.1), layout="constrained")
for axis, (method, title) in zip(axes, methods.items()):
    coverage = fractions[method]
    area = coverage.sum() * grid.dx * grid.dy
    error = abs(area / (np.pi * radius**2) - 1)
    print(f"{method:14}   {area * 1e12:.5f} µm²   {error:.5%} error")
    image = axis.pcolormesh(grid.x_vector * 1e6, grid.y_vector * 1e6, coverage,
                            cmap=palette, shading="nearest", vmin=0, vmax=1)
    axis.add_patch(Circle((0.35, -0.2), radius * 1e6, fill=False, color="#e47628", linewidth=1.7))
    axis.set(aspect="equal", xlim=(-6.875, 6.875), ylim=(-6.875, 6.875))
    axis.set_xticks(np.arange(-6.875, 7, 1.25))
    axis.set_yticks(np.arange(-6.875, 7, 1.25))
    axis.grid(color="white", linewidth=0.6, alpha=0.65)
    axis.tick_params(length=0, labelbottom=False, labelleft=False)
    axis.spines[:].set_visible(False)
    axis.set_title(title, fontsize=14, weight="bold", color="#163859", pad=10)
    axis.set_xlabel(f"{error:.3%} area error" if error >= 1e-4 else f"{error:.5%} area error", color="#163859", fontsize=12)
figure.colorbar(image, ax=axes, orientation="horizontal", shrink=0.55, aspect=40, label="Core fraction per cell")
plt.show()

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

figure, axis = plt.subplots(figsize=(8, 4), layout="constrained")
for (method, title), color in zip(methods.items(), ("#bc5424", "#177d80", "#173e64")):
    axis.semilogy(offsets * 1e6, np.array(errors[method]) * 100, ".-", label=title, color=color)
axis.set(xlabel="Horizontal core offset (µm)", ylabel="Absolute area error (%)", xlim=(0, grid.dx * 1e6))
axis.grid(alpha=0.2)
axis.legend(ncol=3, loc="center")
plt.show()
