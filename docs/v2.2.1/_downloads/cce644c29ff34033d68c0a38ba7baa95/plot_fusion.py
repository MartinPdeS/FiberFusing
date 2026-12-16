"""
Recover a hidden fusion degree
==============================

Use a known pitch measurement from an independent synthetic layout. Constrain the search to a physical range.
"""

from dataclasses import replace
from FiberFusing import measurements
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
truth = replace(pair, fusion_degree=0.68)
spacing = measurements(bundle=truth)["core_spacing"]
fit = pair.optimize(targets={"core_spacing":spacing}, variables=["fusion_degree"], bounds={"fusion_degree":(0.1,0.9)})
print("Recovered degree", fit.parameters["fusion_degree"])
assert abs(fit.parameters["fusion_degree"]-0.68) < 1e-4

# %%
fit.plot()
