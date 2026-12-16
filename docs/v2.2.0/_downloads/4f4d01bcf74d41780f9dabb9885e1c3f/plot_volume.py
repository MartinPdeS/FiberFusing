"""
Recover the initial heated length
=================================

For a symmetric hot-zone draw, integrate the squared radius ratio over both shoulders and the final waist.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.circular(fiber=fiber, count=1)
for alpha in (-0.1,0,0.3):
    device = guide.pull(heating_length=6e-3, stretching_length=12e-3, alpha=alpha)
    print(f"Growth {alpha:.1f}, original length {device.material_length*1e3:.4f} mm")
    np.testing.assert_allclose(device.material_length, 6e-3, rtol=1e-10)

# %%
# Inspect the final case with a growing hot zone.

device.plot_longitudinal()
