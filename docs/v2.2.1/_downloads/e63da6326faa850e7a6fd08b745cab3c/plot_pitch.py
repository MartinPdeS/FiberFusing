"""
Measure actual separation as fusion changes
===========================================

Compare two identical radius laws with different fusion schedules.
Center spacing includes the change in the underlying fused layout.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
bundle = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.2)
z = np.linspace(0, 20e-3, 41)

# %%
# Read the coordinates from each calculated geometry. Dividing by the
# scale removes the uniform draw and exposes the effect of fusion.

figure = go.Figure()
for final, dash in zip((0.2, 0.8), ("solid", "dash")):
    taper = bundle.taper(length=z[-1], waist_ratio=0.4, fusion_degree=(0.2, final))
    spacing = []
    for position in z:
        section = taper.at(z=position)
        centers = section.geometry[1]
        spacing.append(np.linalg.norm(centers[1] - centers[0]) / section.scale * 1e6)
    figure.add_scatter(x=z * 1e3, y=spacing, name=f"Final fusion {final}", line=dict(dash=dash))
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Pitch / scale (µm)")
figure.show()
