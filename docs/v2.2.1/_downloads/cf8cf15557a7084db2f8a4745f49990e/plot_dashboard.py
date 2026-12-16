"""
Move a plane through a twisted pair
===================================

Drag the slider to link the orange plane, transverse outline, radius marker and index map. Both transverse panels use micrometers.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = pair.taper(length=20e-3, waist_ratio=0.45, twist=np.pi, profile="cubic")

# %%
device.plot_dashboard(wavelength=1.55e-6, count=11, resolution=101)
