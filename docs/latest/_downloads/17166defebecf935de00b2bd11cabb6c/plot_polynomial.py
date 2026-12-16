"""
Compare cubic and quintic slopes
================================

Both laws have zero end slopes. The quintic also has vanishing second derivatives at the joins.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
z = np.linspace(0,0.02,101)

# %%
figure = go.Figure()
for law in ("cubic","quintic"):
    taper = pair.taper(length=z[-1], waist_ratio=0.3, profile=law)
    figure.add_scatter(x=z*1e3, y=taper.gradient(z=z), name=law)
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Scale derivative (1/m)")
figure.show()
