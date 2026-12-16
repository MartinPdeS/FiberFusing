"""
Inspect bridges in an air-clad fiber
====================================

A circular row of cavities leaves narrow glass webs. Check the bridge between neighboring holes before sampling.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
count = 18
orbit = 48e-6
hole = 7e-6
bores = [(orbit*np.cos(theta), orbit*np.sin(theta), hole) for theta in np.arange(count)*2*np.pi/count]
guide = FiberBundle.circular(fiber=fiber, count=1, bores=bores)
print(f"Bridge width {(2*orbit*np.sin(np.pi/count)-2*hole)*1e6:.2f} µm")

# %%
guide.plot()
