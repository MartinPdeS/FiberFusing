"""
Build a six-tube hollow guide
=============================

Inspect the negative curvature of six thin walls. The geometry alone cannot predict a transmission band.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.antiresonant(radius=60e-6, jacket=8e-6, tube_radius=14e-6, wall=1.2e-6)
print("Air regions", len(guide.geometry[0].interiors))

# %%
guide.plot()
