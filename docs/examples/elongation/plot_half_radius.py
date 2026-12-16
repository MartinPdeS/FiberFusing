"""
Find the half-radius station
============================

Solve for a physical axial position with a bracketed root finder. Each transition below crosses a ratio of one half exactly once.
"""

from scipy.optimize import brentq
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
positions = {}
for law in ("linear","cubic","quintic","gaussian","exponential"):
    device = pair.taper(length=20e-3, waist_ratio=0.25, profile=law)
    positions[law] = brentq(lambda z: device.ratio(z=z)-0.5, 0, device.length)

# %%
figure = go.Figure(go.Bar(x=list(positions), y=[z*1e3 for z in positions.values()]))
figure.update_layout(template="plotly_white", yaxis_title="Half-radius position (mm)")
figure.show()
