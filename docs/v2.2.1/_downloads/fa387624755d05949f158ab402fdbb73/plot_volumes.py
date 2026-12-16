"""
Color core surfaces by bulk index
=================================

The two catalog fibers have different indices at 1550 nm. Toggle the cladding to reveal both core boundaries.
"""

from FiberFusing import Fiber, FiberBundle

fibers = tuple(Fiber.from_catalog(name=name) for name in ("SMF28", "HI1060"))
pair = FiberBundle(fibers=fibers, positions=((-60e-6,0),(60e-6,0)), fusion_degree=0.5)
device = pair.taper(length=24e-3, waist_ratio=0.4, twist=1.57)

# %%
device.plot_3d(volumetric=True, wavelength=1.55e-6, opacity=0.18)
