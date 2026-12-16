"""
Extract a horizontal refractive-index cross-section
===================================================

Sample a single SMF28 core displaced from the origin. A horizontal cut fixes
the row nearest the core's y coordinate and varies the column along x.
"""

import plotly.graph_objects as go
import numpy as np
from FiberFusing import Geometry
from FiberFusing.profile import Profile

core_x, core_y = 8e-6, -6e-6
profile = Profile().add_single_fiber(fiber_radius=62.5e-6, position=(core_x, core_y))
profile.refractive_index = 1.4444
geometry = Geometry.from_profile(
    profile=profile, fiber_name="SMF28", resolution=201,
    x_bounds=(-40e-6, 40e-6), y_bounds=(-20e-6, 20e-6),
)
grid = geometry.coordinate_system
row = np.argmin(np.abs(grid.y_vector - core_y))

# %%
figure = go.Figure(go.Scatter(x=grid.x_vector * 1e6, y=geometry.mesh[row, :], mode="lines", line_shape="hvh"))
figure.update_layout(template="plotly_white", xaxis_title="x (µm)", yaxis_title="Refractive index",
                     title=f"Horizontal cut at y = {grid.y_vector[row]*1e6:.1f} µm")
figure.show()

# %%
# The field of view lies inside the cladding. Air is part of the assembly,
# while the sampled row contains just the core and cladding indices.
print("Assigned material indices:", np.round(geometry.get_index_range(), 6))
print("Indices on the cut:", np.round(np.unique(geometry.mesh[row, :]), 6))
