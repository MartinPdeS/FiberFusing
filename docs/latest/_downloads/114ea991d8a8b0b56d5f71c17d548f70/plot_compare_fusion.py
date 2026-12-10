"""
How fusion changes a three-fiber ring
=====================================

Compare the same three SMF28 fibers at three fusion degrees. Keep the
field of view, cladding index, and grid spacing fixed across all panels.
"""

import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from scipy.spatial.distance import pdist
from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

colors = ["#fafafa", "#b8d7e3", "#9d3e12"]
materials = ListedColormap(colors)

# %%
figure, axes = plt.subplots(1, 3, figsize=(9, 3.6), sharex=True, sharey=True)
for axis, degree in zip(axes, (0.10, 0.40, 0.70)):
    profile = Profile().add_structure(
        structure_type=StructureType.CIRCULAR, number_of_fibers=3,
        fiber_radius=62.5e-6, fusion_degree=degree,
    )
    profile.refractive_index = 1.4444
    geometry = Geometry.from_profile(
        profile=profile, fiber_name="SMF28", resolution=401,
        x_bounds=(-145e-6, 145e-6), y_bounds=(-130e-6, 145e-6),
    )
    grid = geometry.coordinate_system
    # Thresholds lie between the three assigned material indices.
    axis.pcolormesh(grid.x_vector * 1e6, grid.y_vector * 1e6, geometry.mesh,
                    cmap=materials, norm=BoundaryNorm([0.9, 1.2, 1.448, 1.5], materials.N))
    spacing = pdist([(core.x, core.y) for core in profile.cores]).min()
    axis.set(aspect="equal", xlabel="x (µm)", xticks=[-100, 0, 100],
             title=f"Fusion {degree:.2f}\nCore spacing {spacing * 1e6:.1f} µm")
axes[0].set_ylabel("y (µm)")
legend = [Patch(facecolor=color, edgecolor="#555555", label=name)
          for color, name in zip(colors, ("Air", "Fused cladding", "SMF28 cores"))]
figure.legend(handles=legend, loc="lower center", ncols=3, frameon=False)
figure.tight_layout(rect=(0, 0.1, 1, 1))
plt.show()
