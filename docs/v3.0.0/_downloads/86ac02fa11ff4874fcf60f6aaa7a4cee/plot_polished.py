"""
Set the residual glass above a core
===================================

Locate a flat sensing face 2 µm from the core edge. Subtract the desired clearance and the core radius from the jacket radius.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
clearance = 2e-6
depth = fiber.layers[0][1] - fiber.layers[-1][1] - clearance
sensor = FiberBundle.polished(fiber=fiber, depth=depth)
print(f"Polish depth {depth*1e6:.2f} µm")

# %%
sensor.plot()
