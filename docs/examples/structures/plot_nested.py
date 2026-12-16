"""
Nest capillaries inside the jacket
==================================

The smaller tubes attach to the outward wall of each larger tube. Examine the attachment at high zoom.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.antiresonant(radius=60e-6, jacket=8e-6, tube_radius=14e-6, wall=1.2e-6, nested_radius=6e-6)
assert len(guide.geometry[0].interiors) == 13

# %%
guide.plot()
