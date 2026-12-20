"""
Check rigid rotation of center coordinates
==========================================

Rotating a two-core bundle by 90 degrees preserves pitch and glass area. Compare every coordinate to the analytical rotation.
"""

from dataclasses import replace
import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
rotated = replace(pair, angle=np.pi/2)
expected = pair.geometry[1] @ np.array([[0,1],[-1,0]])
np.testing.assert_allclose(rotated.geometry[1], expected, atol=1e-16)
np.testing.assert_allclose(rotated.geometry[0].area, pair.geometry[0].area, rtol=1e-12, atol=0)

# %%
rotated.plot()
