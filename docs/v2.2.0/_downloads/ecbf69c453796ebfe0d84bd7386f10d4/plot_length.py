"""
Stretch the transition over a longer distance
=============================================

Compare three exponential transitions with the same final radius ratio.
Length changes the local slope while preserving the endpoint geometry.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
ratio = 0.25
devices = [bundle.taper(length=length, waist_ratio=ratio) for length in (10e-3, 20e-3, 40e-3)]

# %%
# Doubling the length halves the logarithmic contraction rate.
# The legend gives this rate in inverse metres.

figure = go.Figure()
for device, dash in zip(devices, ("solid", "dash", "dot")):
    z = np.linspace(0, device.length, 81)
    scale = [device.at(z=position).scale for position in z]
    rate = -np.log(ratio) / device.length
    figure.add_scatter(x=z * 1e3, y=scale, name=f"{rate:.1f} /m", line=dict(dash=dash, width=3))
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Radius / input radius")
figure.show()
