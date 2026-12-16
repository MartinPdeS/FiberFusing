"""
Clip a jacket to a D shape
==========================

Intersect a glass disk with a strip while preserving an offset core. Coordinates in a Shapely polygon use meters.
"""

from shapely.geometry import Point, box
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
jacket = Point(0,0).buffer(60e-6, quad_segs=128)
domain = jacket.intersection(box(-65e-6,-65e-6,0,65e-6))
sensor = FiberBundle.from_polygon(polygon=domain, fiber=fiber, centers=[(-10e-6,0)])

# %%
sensor.plot()
