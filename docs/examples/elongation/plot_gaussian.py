"""
Locate peak contraction of a Gaussian shoulder
==============================================

The normalized Gaussian progress reaches the requested radius at a finite endpoint. Find the largest logarithmic slope on a dense grid.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = pair.taper(length=15e-3, waist_ratio=0.35, profile="gaussian")
z = np.linspace(0,device.length,501)
rate = device.contraction(z=z)
print(f"Peak location {z[rate.argmax()]*1e3:.2f} mm")

# %%
figure = go.Figure(go.Scatter(x=z*1e3,y=rate))
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Contraction (1/m)")
figure.show()
