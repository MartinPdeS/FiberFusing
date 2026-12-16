"""
Check unit-bearing inputs against SI
====================================

Specify the same taper using millimeters and meters. Validate degrees against radians at an interior section.
"""

from TypedUnit import ureg
import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
first = pair.taper(length=20*ureg.mm, waist_ratio=0.4, twist=90*ureg.degree)
second = pair.taper(length=.02, waist_ratio=.4, twist=np.pi/2)
np.testing.assert_allclose(first.at(z=5*ureg.mm).geometry[1], second.at(z=.005).geometry[1])

# %%
first.plot_cross_sections(count=3)
