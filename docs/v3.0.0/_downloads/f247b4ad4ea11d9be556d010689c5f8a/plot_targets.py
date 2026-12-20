"""
Fit three dimensions simultaneously
===================================

Let cladding, pitch and core diameter scale independently. Inspect residuals before using the fitted geometry.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
fit = pair.optimize(
    targets={"outer_diameter":120e-6, "core_spacing":50e-6, "core_diameter":5e-6},
    variables=["waist_ratio","pitch_ratio","core_ratio"],
)
assert fit.success
print("Fitted ratios", fit.parameters)
print("Relative residuals", fit.residuals)

# %%
fit.plot()
