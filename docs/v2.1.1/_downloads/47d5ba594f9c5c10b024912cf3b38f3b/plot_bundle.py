"""
Sample a heterogeneous taper
=============================

The central SMF28 core and six HI1060 cores share a silica cladding.
Lengths below are in metres. The bundle API also accepts quantities
with a metre conversion method. Numerical apertures remain fixed as
the silica index changes with vacuum wavelength.
"""

from plotly.subplots import make_subplots
import numpy as np
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.hexagonal(
    center=Fiber.from_catalog(name="SMF28"),
    surrounding=Fiber.from_catalog(name="HI1060"),
    rings=1,
    fusion_degree=0.4,
)
section = bundle.rasterize(wavelength=1.55e-6, padding=20e-6, resolution=350, method="conservative")
second = bundle.rasterize(wavelength=1.31e-6, padding=20e-6, resolution=350, method="conservative")
assert section.material_fractions is second.material_fractions
print("Region order", section.names)
print("Central core indices", section.indices[2], second.indices[2])

# %%
# The air boundary dominates the full index range. Use the same mesh
# with a narrower color range inside the central 16 µm window.

grid = section.coordinate_system
figure = make_subplots(cols=2, subplot_titles=["Seven fibers in air", "Center core in silica"], horizontal_spacing=0.2)
for column, (half_width, lower) in enumerate(zip((205, 8), section.indices[:2]), 1):
    figure.add_heatmap(x=grid.x_vector * 1e6, y=grid.y_vector * 1e6, z=section.mesh, colorscale="Viridis",
                       zmin=lower, zmax=section.indices[2], colorbar=dict(x=0.4 if column == 1 else 1, title="n", thickness=12),
                       hovertemplate="x = %{x:.3f} µm<br>y = %{y:.3f} µm<br>n = %{z:.6f}<extra></extra>", row=1, col=column)
    figure.update_xaxes(range=[-half_width, half_width], title="x (µm)", constrain="domain", row=1, col=column)
    figure.update_yaxes(range=[-half_width, half_width], title="y (µm)", scaleanchor="x" if column == 1 else "x2",
                        constrain="domain", row=1, col=column)
figure.add_shape(type="rect", x0=-8, x1=8, y0=-8, y1=8, line_color="#103d60", row=1, col=1)
figure.update_layout(template="plotly_white", height=440)
figure.show()

# %%
# Each cell holds one fraction per region, including background. Later
# layers replace earlier ones. Conservative sampling clips polygons at
# cell edges. Circular cores use 1024 segments in this bundle.
# Binary sampling tests cell centers and supersampling averages a regular
# subgrid. Scalar permittivity averages the squared indices. For vector
# boundary conditions use the fractions with the solver's interface rule.

areas = section.material_fractions.sum(axis=(1, 2)) * grid.dx * grid.dy
print("Central core area in square micrometres", areas[2] * 1e12)
np.testing.assert_allclose(areas[2], np.pi * (4.1e-6)**2, rtol=1e-5, atol=0)

# %%
# Prescribe a single transition. Twist is in radians. A diffusion width
# specifies a Gaussian approximation to dopant smoothing inside glass.

device = bundle.taper(length=30e-3, waist_ratio=0.2, fusion_degree=(0.4, 0.7), twist=np.pi / 6)

# %%
# Compare the input, midpoint, and waist at a common transverse scale.

device.plot_cross_sections(count=3)

# %%
# The radial, core, and pitch scales follow the same exponential law.

device.plot_longitudinal()

# %%
# A hollow tube
# -------------
# Each bore is specified by its center and radius in metres. Here a
# prescribed collapse closes the bore while the outer surface contracts
# to conserve glass area. The collapse fraction is an input to the
# geometric model, independent of viscous evolution.

tube = Fiber(name="tube", layers=(("glass", 60e-6, 0),))
capillary = FiberBundle.circular(fiber=tube, count=1, bores=((0, 0, 40e-6),))
transition = capillary.taper(length=10e-3, waist_ratio=1, collapse=1)

# %%
# The glass area stays constant as the explicitly prescribed bore closes.

transition.plot_cross_sections(count=3)
