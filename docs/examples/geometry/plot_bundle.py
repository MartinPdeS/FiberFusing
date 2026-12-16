"""
Sample a heterogeneous taper
=============================

The central SMF28 core and six HI1060 cores share a silica cladding.
Lengths below are in metres. The bundle API also accepts quantities
with a metre conversion method. Numerical apertures remain fixed as
the silica index changes with vacuum wavelength.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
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
figure, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
for axis, half_width, lower, title in zip(
    axes, (205, 8), section.indices[:2], ("Seven fibers in air", "Center core in silica")
):
    image = axis.pcolormesh(grid.x_vector * 1e6, grid.y_vector * 1e6, section.mesh,
                            shading="nearest", cmap="viridis", vmin=lower, vmax=section.indices[2])
    axis.set(xlim=(-half_width, half_width), ylim=(-half_width, half_width), aspect="equal",
             xlabel="x (µm)", ylabel="y (µm)", title=title)
    figure.colorbar(image, ax=axis, shrink=0.78, label="Refractive index")
axes[0].add_patch(Rectangle((-8, -8), 16, 16, fill=False, edgecolor="#103d60", linewidth=1.5))
plt.show()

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
# Compare the input, midpoint, and waist on shared axes.

device.plot_cross_sections(count=3)

# %%
# The radial, core, and pitch scales follow the same exponential law.

distances = np.linspace(0, device.length, 51)
sections = [device.at(z=z) for z in distances]
figure, axis = plt.subplots(figsize=(8, 3.5), layout="constrained")
axis.plot(distances * 1e3, [part.scale for part in sections], color="#165775", linewidth=2.5,
          label="Cladding, core and pitch scale")
axis.plot(distances * 1e3, [part.fusion_degree for part in sections], color="#bb5427", linewidth=2.5,
          label="Fusion degree")
axis.set(xlabel="Axial position (mm)", ylabel="Dimensionless value", xlim=(0, 30))
axis.grid(alpha=0.18)
axis.legend(frameon=False)
plt.show()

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
