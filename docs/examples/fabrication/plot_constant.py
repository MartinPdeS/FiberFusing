"""
Pull with a constant hot zone
=============================

The radius is reduced by exp(−1) when the total extension equals twice the heated length.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = pair.pull(heating_length=5e-3, stretching_length=10e-3)
np.testing.assert_allclose(device.ratio(z=device.length/2), np.exp(-1))
print("Join positions (mm)", device.breaks*1e3)

# %%
device.plot_longitudinal()
