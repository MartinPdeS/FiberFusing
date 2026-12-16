"""
Compare two catalog fibers on the same grid
===========================================

Compare SMF28 and F2028M21 at the same outer cladding index. The latter
has an additional inner cladding. A common domain and sampling interval
make its radial steps directly comparable to those of SMF28.
"""

import plotly.graph_objects as go
import numpy as np
from FiberFusing import Geometry
from FiberFusing.profile import Profile

profile = Profile().add_single_fiber(fiber_radius=62.5e-6)
profile.refractive_index = 1.4444

# %%
figure = go.Figure()
for fiber_name in ("SMF28", "F2028M21"):
    geometry = Geometry.from_profile(
        profile=profile, fiber_name=fiber_name, resolution=301,
        x_bounds=(-15e-6, 15e-6), y_bounds=(-15e-6, 15e-6),
    )
    grid = geometry.coordinate_system
    center_row = np.argmin(np.abs(grid.y_vector))
    positive_x = grid.x_vector >= 0
    figure.add_scatter(x=grid.x_vector[positive_x] * 1e6, y=geometry.mesh[center_row, positive_x],
                       mode="lines", line_shape="hvh", name=fiber_name)
    print(f"{fiber_name} material indices:", np.round(geometry.get_index_range(), 6))

figure.update_layout(template="plotly_white", xaxis_title="Distance from core center (µm)", yaxis_title="Refractive index")
figure.show()
