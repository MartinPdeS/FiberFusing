"""
Look inside a narrowing capillary
=================================

An offset bore makes the inner wall visible through the glass. Partial
collapse keeps one hole in every section so the surfaces can be joined.
"""

from FiberFusing import Fiber, FiberBundle

tube = Fiber(name="tube", layers=(("glass", 60e-6, 0),))
bundle = FiberBundle.circular(fiber=tube, count=1, bores=((12e-6, 0, 30e-6),))
device = bundle.taper(length=12e-3, waist_ratio=0.6, collapse=0.5)

# %%
# Rotate towards an end face to distinguish the cavity from the cladding.

device.plot_3d(count=25, samples=128, opacity=0.45)

# %%
# Collapse removes half the bore radius before the overall scale applies.
# The final bore radius is 30 × 0.5 × 0.6 = 9 µm.

device.plot_cross_sections(count=3)
