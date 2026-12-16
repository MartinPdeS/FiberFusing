"""
Core spacing and mesh accuracy across a fusion sweep
====================================================

Three identical SMF28 fibers form an equilateral ring. The shortest pairwise
distance measures the core spacing. The area residual compares the fused
polygon to the summed areas of the original fiber polygons.
"""

from plotly.subplots import make_subplots
import numpy as np
from scipy.spatial.distance import pdist
from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

fusion_degrees = [0.1, 0.25, 0.4, 0.55, 0.7]
spacing_um = []
area_residuals = []
profiles = []
for degree in fusion_degrees:
    profile = Profile().add_structure(
        structure_type=StructureType.CIRCULAR, number_of_fibers=3,
        fiber_radius=62.5e-6, fusion_degree=degree,
    )
    profile.refractive_index = 1.4444
    profiles.append(profile)
    centers = [(point.x, point.y) for point in profile.cores]
    spacing_um.append(pdist(centers).min() * 1e6)
    area_residuals.append(profile.fusion_diagnostics[0]["relative_area_residual"])

# %%
figure = make_subplots(rows=2, shared_xaxes=True)
figure.add_scatter(x=fusion_degrees, y=spacing_um, name="Core spacing", row=1, col=1)
figure.add_scatter(x=fusion_degrees, y=area_residuals, name="Area residual", row=2, col=1)
figure.update_yaxes(title_text="Core spacing (µm)", row=1, col=1)
figure.update_yaxes(title_text="Relative area error", row=2, col=1)
figure.update_xaxes(title_text="Fusion degree", row=2, col=1)
figure.update_layout(template="plotly_white", showlegend=False, height=550)
figure.show()

# %%
# At fusion degree 0.4, compare the sampled area of each isolated core to its
# circular area and its sampled centroid to the modeled position. Report the
# worst core for each error. Boundary pixels can move in or out on refinement,
# so individual refinements need not reduce both errors.
profile = profiles[fusion_degrees.index(0.4)]
core_radius = 4.1e-6  # SMF28 catalog radius in meters
print("Grid   dx, dy (µm)    Samples/diameter (x, y)   Max area error   Max centroid error (µm)")
upper_core = max(profile.cores, key=lambda core: core.y)

# %%
figure = make_subplots(cols=3, subplot_titles=["101 × 101", "251 × 251", "501 × 501"], horizontal_spacing=0.07)
for column, resolution in enumerate((101, 251, 501), 1):
    geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=resolution)
    grid = geometry.coordinate_system
    rows, columns = np.nonzero(geometry.mesh > profile.refractive_index)
    x, y = grid.x_vector[columns], grid.y_vector[rows]
    area_errors = []
    centroid_errors = []
    for core in profile.cores:
        # The cores are widely separated. A window of two radii isolates each one.
        inside = (abs(x - core.x) < 2 * core_radius) & (abs(y - core.y) < 2 * core_radius)
        area_errors.append(abs(inside.sum() * grid.dx * grid.dy / (np.pi * core_radius**2) - 1))
        centroid_errors.append(np.hypot(x[inside].mean() - core.x, y[inside].mean() - core.y))
    print(f"{resolution:4}   {grid.dx*1e6:4.2f}, {grid.dy*1e6:4.2f}        "
          f"{2*core_radius/grid.dx:4.1f}, {2*core_radius/grid.dy:4.1f}            "
          f"{max(area_errors):7.2%}              {max(centroid_errors)*1e6:.3f}")

    # Display the original grid samples around the upper core.
    x_um = (grid.x_vector - upper_core.x) * 1e6
    y_um = (grid.y_vector - upper_core.y) * 1e6
    columns = abs(x_um) <= 9
    rows = abs(y_um) <= 9
    sampled_core = geometry.mesh[np.ix_(rows, columns)] > profile.refractive_index
    figure.add_heatmap(x=x_um[columns], y=y_um[rows], z=sampled_core.astype(int), showscale=False,
                       colorscale=["#fafafa", "#77b4cb"], row=1, col=column)
    figure.add_shape(type="circle", x0=-4.1, x1=4.1, y0=-4.1, y1=4.1, line_color="#833810", row=1, col=column)
    figure.update_yaxes(scaleanchor="x" if column == 1 else f"x{column}", row=1, col=column)
figure.update_xaxes(title="x from center (µm)", range=[-7, 7], constrain="domain")
figure.update_yaxes(range=[-7, 7], constrain="domain")
figure.update_yaxes(title="y from center (µm)", row=1, col=1)
figure.update_layout(template="plotly_white", height=395)
figure.show()
