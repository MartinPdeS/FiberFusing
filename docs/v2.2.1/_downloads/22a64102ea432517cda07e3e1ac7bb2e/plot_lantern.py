"""
Design a seven-port lantern transition
======================================

Follow the outer cores toward a central core in a common jacket. Check all inner layers at the output before studying modal conversion.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
centers = [(0.,0.)] + [(36e-6*np.cos(a),36e-6*np.sin(a)) for a in np.arange(6)*np.pi/3]
ports = FiberBundle.multicore(fiber=fiber, centers=centers, radius=65e-6)
lantern = ports.taper(length=20e-3, waist_ratio=0.3, pitch_ratio=0.2, core_ratio=0.45, profile="cubic")
assert len(lantern.at(z=lantern.length).regions) == 8

# %%
lantern.plot_3d(volumetric=True, count=25, opacity=0.2)
