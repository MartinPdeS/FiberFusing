"""
Animate closure of an air channel
=================================

The hole disappears in the last frame. Two-dimensional slices support this topology change.
"""

from FiberFusing import Fiber, FiberBundle

tube = Fiber(name="tube", layers=(("glass",55e-6,0),))
guide = FiberBundle.circular(fiber=tube, count=1, bores=((10e-6,0,30e-6),))
collapse = guide.taper(length=6e-3, waist_ratio=0.8, collapse=1)

# %%
collapse.plot_evolution(count=13)
