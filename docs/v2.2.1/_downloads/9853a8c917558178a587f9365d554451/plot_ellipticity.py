"""
Deform a core while preserving its area
=======================================

Set the outer scale to one to isolate ellipticity. The vertical to
horizontal axis ratio rises from one to four in the laboratory frame.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
device = bundle.taper(length=8e-3, waist_ratio=1.0, ellipticity=4.0)

# %%
# Zoom in on the core boundary. The two semiaxes change reciprocally.
# A common axis scale makes the aspect ratio visible.

figure = go.Figure()
for z, dash in zip((0, 4e-3, 8e-3), ("solid", "dash", "dot")):
    core = device.at(z=z).regions[1][0]
    x, y = core.exterior.xy
    np.testing.assert_allclose(core.area, np.pi * (4.1e-6)**2, rtol=1e-5, atol=0)
    figure.add_scatter(x=np.array(x) * 1e6, y=np.array(y) * 1e6, name=f"{z * 1e3:g} mm", line=dict(dash=dash))
figure.update_layout(template="plotly_white", xaxis_title="x (µm)", yaxis_title="y (µm)", yaxis_scaleanchor="x")
figure.show()
