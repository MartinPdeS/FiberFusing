"""
4x4 Ring - Geometry Visualization
=================================
This script demonstrates how to create and visualize a 4x4 ring geometry using the FiberFusing library.
"""

from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

profile = Profile()

profile.add_structure(
    structure_type=StructureType.CIRCULAR,
    number_of_fibers=4,
    fusion_degree=0.4,
    fiber_radius=62.5e-6
)

profile.refractive_index = 1.4444  # Refractive index of silica at the specified wavelength
profile.rotate(45)  # Rotate the profile for better visualization

# %%
profile.plot(show_cores=True, show_centers=True)

# %%
geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=250)

# %%
geometry.plot()
