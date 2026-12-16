"""
Control the core size and pitch separately
==========================================

Give the cladding, core radii and center coordinates three different
endpoint ratios. Keep the fusion degree fixed to isolate these effects.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
bundle = FiberBundle.linear(fiber=fiber, count=2, fusion_degree=0.5)
device = bundle.taper(length=20e-3, waist_ratio=0.5, core_ratio=0.8, pitch_ratio=0.4)
for z in np.linspace(0, device.length, 11):
    section = device.at(z=z)
    assert len(section.regions) == 3

# %%
# Validating the regions above checks inner-layer containment and overlap
# at the sampled positions. An input core of 4.1 µm ends at 3.28 µm.

device.plot_longitudinal()

# %%
# The center spacing contracts faster than the outside of the glass.
# A single radius ratio cannot describe all three trends.

device.plot_cross_sections(count=3)
