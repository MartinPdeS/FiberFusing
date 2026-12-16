"""
Explore fusion and twist in three dimensions
============================================

Move the slider to compare calculated glass boundaries. The two
core paths are distinguishable by catalog name and legend color.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle(
    fibers=(Fiber.from_catalog(name="SMF28"), Fiber.from_catalog(name="HI1060")),
    positions=((-62.5e-6, 0), (62.5e-6, 0)),
    fusion_degree=0.4,
)

# %%
# Each slider step recomputes the layout before rendering. Zoom to
# inspect a core or click its legend entry to hide it.

bundle.plot_fusion(degrees=np.linspace(0.1, 0.9, 9))

# %%
# The selected slider step only affects the display. This transition
# starts from the original fusion degree of 0.4.

device = bundle.taper(length=30e-3, waist_ratio=0.25, twist=np.pi, fusion_degree=(0.4, 0.8))

# %%
# Drag to rotate. The transverse dimensions are exaggerated. Hover over
# a core line for its position in micrometers and axial distance in millimeters.

device.plot_3d(count=31, theme="dark")
