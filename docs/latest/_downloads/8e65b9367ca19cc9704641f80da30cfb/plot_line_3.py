"""
3x3 Line - Geometry Visualization
=================================
This script demonstrates how to create and visualize a 3x3 line geometry using the FiberFusing library.
"""

from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

profile = Profile()

profile.add_structure(
    structure_type=StructureType.LINEAR,
    number_of_fibers=3,
    fusion_degree=0.3,
    fiber_radius=62.5e-6
)

profile.refractive_index = 1.4444

# %%
geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=250)

# %%
geometry.plot()
