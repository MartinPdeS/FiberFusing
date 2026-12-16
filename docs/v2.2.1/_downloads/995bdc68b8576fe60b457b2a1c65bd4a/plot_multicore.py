"""
Pack four cores into a common jacket
====================================

The jacket radius and core coordinates are independent. Compare the minimum center separation with the diagonal distance.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
centers = [(x*1e-6,y*1e-6) for x in (-18,18) for y in (-18,18)]
bundle = FiberBundle.multicore(fiber=fiber, centers=centers, radius=62.5e-6)
print("Diagonal (µm)", np.linalg.norm(bundle.geometry[1][0]-bundle.geometry[1][-1])*1e6)

# %%
bundle.plot()
