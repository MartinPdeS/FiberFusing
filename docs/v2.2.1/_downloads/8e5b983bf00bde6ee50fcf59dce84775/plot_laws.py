"""
Compare linear and exponential elongation
=========================================

Both paths start at a radius of 62.5 µm and end at 12.5 µm over 30 mm.
The difference is largest inside the transition. Hover to compare radii.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
bundle = FiberBundle.circular(fiber=fiber, count=1)
length = 30e-3
positions = np.linspace(0, length, 121)
radii = {}
for law in ("linear", "exponential"):
    taper = bundle.taper(length=length, waist_ratio=0.2, profile=law)
    radii[law] = fiber.layers[0][1] * np.array([taper.at(z=z).scale for z in positions])
    print(f"{law} at 15 mm = {radii[law][60] * 1e6:.2f} µm")
np.testing.assert_allclose([radii[law][60] for law in radii], 62.5e-6 * np.array([0.6, np.sqrt(0.2)]))

# %%
# The linear profile loses equal increments of radius over equal distances.
# The exponential profile loses equal fractions of its remaining radius.

figure = go.Figure()
for law, dash in zip(radii, ("solid", "dash")):
    figure.add_scatter(x=positions * 1e3, y=radii[law] * 1e6, name=law, line=dict(dash=dash, width=3))
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Outer radius (µm)", hovermode="x unified")
figure.show()

# %%
# A constant negative logarithmic derivative gives a horizontal curve here.
# This rate enters scalar coupled-mode propagation. It has units of inverse length.

figure = go.Figure()
for law, dash in zip(radii, ("solid", "dash")):
    rate = -np.gradient(np.log(radii[law] / radii[law][0]), positions, edge_order=2)
    figure.add_scatter(x=positions * 1e3, y=rate, name=law, line=dict(dash=dash, width=3))
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Contraction rate (1/m)", hovermode="x unified")
figure.show()
