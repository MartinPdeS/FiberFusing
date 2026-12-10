"""
1x1 Geometry Visualization
==========================
This script demonstrates how to create and visualize a 1x1 geometry using the FiberFusing library.
"""

from FiberFusing import Geometry
from FiberFusing.profile import Profile

profile = Profile()

profile.add_center_fiber(
    fiber_radius=62.5e-6
)

profile.refractive_index = 1.4444  # Refractive index of silica at the specified wavelength
geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=250)

# %%
geometry.plot()
