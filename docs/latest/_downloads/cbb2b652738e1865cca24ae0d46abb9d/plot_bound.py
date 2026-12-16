"""
Recognize an infeasible target
==============================

A 30 µm core exceeds the permitted growth of an 8.2 µm core. A minimum residual at the bound still misses the target.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
fit = pair.optimize(targets={"core_diameter":30e-6}, variables=["core_ratio"], bounds={"core_ratio":(0.5,1.5)})
print("Feasible", fit.success)
print("Relative mismatch", fit.residuals)
assert not fit.success

# %%
# This is the closest feasible geometry inside the bounds.

fit.plot()
