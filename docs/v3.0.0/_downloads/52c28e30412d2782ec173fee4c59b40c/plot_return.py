"""
Trace a mirrored return in 3D
=============================

The return retraces the twist as well as the radius. The intermediate straight waist holds both fixed.
"""

from FiberFusing import Taper
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = Taper(bundle=pair)
device.add_exponential(length=8e-3, waist_ratio=0.35, twist=1.57)
device.add_waist(length=3e-3)
device.add_mirrored_transition()

# %%
device.plot_3d(count=31, volumetric=True)
