"""
Compare two tapers at equal scale
=================================

The left transition is linear. Rotate each panel to see where the exponential transition on the right narrows fastest.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
linear = pair.taper(length=25e-3, waist_ratio=0.15, profile="linear")
exponential = pair.taper(length=25e-3, waist_ratio=0.15)

# %%
linear.compare(other=exponential, count=17)
