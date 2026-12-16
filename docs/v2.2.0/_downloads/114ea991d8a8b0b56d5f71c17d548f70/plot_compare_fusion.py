"""
How fusion changes a three-fiber ring
=====================================

Compare the same three SMF28 fibers at three fusion degrees. Keep the
field of view, cladding index, and grid spacing fixed across all panels.
"""

from plotly.subplots import make_subplots
from scipy.spatial.distance import pdist
from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

# %%
figure = make_subplots(cols=3, subplot_titles=["Input", "Middle", "Final"], horizontal_spacing=0.06)
for column, degree in enumerate((0.10, 0.40, 0.70), 1):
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
    # Distinct colors keep the small core index step visible next to air.
    figure.add_heatmap(x=grid.x_vector * 1e6, y=grid.y_vector * 1e6, z=geometry.mesh,
                       colorscale=[[0, "#f5f8fa"], [0.985, "#89cadd"], [1, "#ad4317"]], showscale=False,
                       hovertemplate="n = %{z:.7f}<extra></extra>", row=1, col=column)
    spacing = pdist([(core.x, core.y) for core in profile.cores]).min()
    figure.layout.annotations[column - 1].text = f"Fusion {degree:.2f}<br>{spacing * 1e6:.1f} µm spacing"
    figure.update_yaxes(scaleanchor="x" if column == 1 else f"x{column}", constrain="domain", row=1, col=column)
figure.update_xaxes(title_text="x (µm)", constrain="domain")
figure.update_yaxes(title_text="y (µm)", row=1, col=1)
figure.update_layout(template="plotly_white", height=410)
figure.show()
