"""
Follow seven cores through a full turn
======================================

A ring of six fibers surrounds one on the axis. The central fiber provides
a stationary reference for the winding paths of its neighbors.
"""

import numpy as np
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.hexagonal(
    center=Fiber.from_catalog(name="SMF28"),
    surrounding=Fiber.from_catalog(name="HI1060"),
    rings=1,
    fusion_degree=0.6,
)
device = bundle.taper(length=40e-3, waist_ratio=0.45, profile="linear", twist=2 * np.pi)

# %%
# A full turn needs enough slices to avoid drawing chords across the helix.
# Toggle an outer path and compare it with core zero.

device.plot_3d(count=65, samples=192, opacity=0.22)

# %%
# Identical end orientations alone would hide the twist. A quarter turn
# takes 10 mm and moves the outer centers counterclockwise by 90 degrees.

quarter = device.at(z=10e-3)
print(f"Quarter turn at {np.degrees(quarter.angle):.0f}°, scale {quarter.scale:.4f}")
quarter.plot()
