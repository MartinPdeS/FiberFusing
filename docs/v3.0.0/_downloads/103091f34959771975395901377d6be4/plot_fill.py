"""
Tune the fraction of a bounding rectangle occupied by glass
===========================================================

The filling fraction here uses the axis-aligned bounding box, including its empty corners. Hold the orientation fixed.
"""

from FiberFusing import measurements
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
fit = pair.optimize(targets={"filling_fraction":0.82}, variables=["fusion_degree"])
print("Fusion", fit.parameters)
print("Fraction", measurements(bundle=fit.bundle)["filling_fraction"])
assert fit.success

# %%
fit.plot()
