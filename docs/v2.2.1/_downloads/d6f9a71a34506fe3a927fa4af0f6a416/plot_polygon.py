"""
Import an asymmetric polygon
============================

Parse a polygon encoded as WKT. Scale the original micrometer coordinates exactly once before placing the core.
"""

from shapely import from_wkt, affinity
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
outline = from_wkt("POLYGON ((-30 -30, 42 -20, 45 12, 10 38, -30 20, -30 -30))")
jacket = affinity.scale(outline, xfact=1e-6, yfact=1e-6, origin=(0,0))
guide = FiberBundle.from_polygon(polygon=jacket, fiber=fiber)

# %%
guide.plot()
