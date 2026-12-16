"""
Join dissimilar shoulders
=========================

Use a smooth contraction and a longer linear return. The return multiplies the reduced radius by its reciprocal.
"""

import numpy as np
from FiberFusing import Taper
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = Taper(bundle=pair)
device.add_transition(length=5e-3, waist_ratio=0.4, profile="quintic")
device.add_waist(length=2e-3)
device.add_transition(length=10e-3, waist_ratio=2.5, profile="linear")
np.testing.assert_allclose(device.ratio(z=device.breaks), [1,0.4,0.4,1])

# %%
device.plot_longitudinal()
