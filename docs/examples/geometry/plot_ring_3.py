"""
Model a 3-fiber ring
====================
Place SMF28 cores in a fused silica cladding surrounded by air.
"""

from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType

profile = Profile().add_structure(
    structure_type=StructureType.CIRCULAR,
    number_of_fibers=3,
    fusion_degree=0.4,
    fiber_radius=62.5e-6,
)
profile.refractive_index = 1.4444
geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=350)

# %%
geometry.plot(gamma=1, figure_size=(9, 4), style={"axes.formatter.limits": (-3, 3)})
