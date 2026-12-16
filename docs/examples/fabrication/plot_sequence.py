"""
Combine two heating stages
==========================

Follow two one-sided shoulders, each relative to its own input, and terminate with a straight section.
"""

from FiberFusing import Taper
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = Taper(bundle=pair)
device.add_pull(heating_length=4e-3, stretching_length=3e-3, symmetric=False)
device.add_pull(heating_length=2e-3, stretching_length=3e-3, alpha=0.3, symmetric=False)
device.add_waist(length=2.9e-3)
print("Radius ratios at joins", device.ratio(z=device.breaks))

# %%
device.plot_longitudinal()
