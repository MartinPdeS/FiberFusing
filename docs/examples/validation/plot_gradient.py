"""
Measure convergence of a numerical derivative
=============================================

Hold the evaluation position fixed and halve the difference step. Compare to the analytical slope of the exponential profile.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
device = pair.taper(length=20e-3, waist_ratio=.25)
z = .01
steps = .002/2**np.arange(6)
central = (device.ratio(z=z+steps)-device.ratio(z=z-steps))/(2*steps)
errors = np.abs(central-device.gradient(z=z))
print("Observed orders", np.log2(errors[:-1]/errors[1:]))

# %%
figure = go.Figure(go.Scatter(x=steps*1e6,y=errors))
figure.update_layout(template="plotly_white", xaxis_type="log", yaxis_type="log", xaxis_title="Step (µm)", yaxis_title="Absolute error (1/m)")
figure.show()
