"""
Rotate a twisted two-core taper in 3D
=====================================

Two different catalog fibers share one glass boundary. Follow each core
through a half turn and check the view against three transverse slices.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle(
    fibers=(Fiber.from_catalog(name="SMF28"), Fiber.from_catalog(name="HI1060")),
    positions=((-62.5e-6, 0), (62.5e-6, 0)),
    fusion_degree=0.6,
)
device = bundle.taper(length=24e-3, waist_ratio=0.3, twist=np.pi)

# %%
# Drag to rotate and use the legend to isolate a core. The blue surface
# represents the cladding. Each line marks a center, with no core diameter.

device.plot_3d(count=41, samples=128, opacity=0.32)

# %%
# The pair is vertical at 12 mm. At 24 mm the cores have exchanged sides.
# The shared axes preserve the change in size.

device.plot_cross_sections(count=3)
