"""
Close a bore at constant glass area
====================================

A 40 µm bore closes inside a 60 µm outer radius. The glass contracts
around the disappearing hole. Use sections for the topology change.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

tube = Fiber(name="tube", layers=(("glass", 60e-6, 0),))
bundle = FiberBundle.circular(fiber=tube, count=1, bores=((0, 0, 40e-6),))
device = bundle.taper(length=10e-3, waist_ratio=1.0, collapse=1.0)

# %%
# At full closure the inner boundary disappears. A 3D surface requires
# the same number of holes in all slices.

device.plot_cross_sections(count=4)

# %%
# Compare the measured outer radius with the circular area balance.
# The final radius is about 44.72 µm.

z = np.linspace(0, device.length, 31)
outer = np.array([device.at(z=position).geometry[0].bounds[2] for position in z]) * 1e6
inner = 40 * (1 - z / device.length)
np.testing.assert_allclose(outer**2 - inner**2, 60**2 - 40**2, rtol=2e-5)
figure = go.Figure()
figure.add_scatter(x=z * 1e3, y=outer, name="Outside")
figure.add_scatter(x=z * 1e3, y=inner, name="Bore", line_dash="dash")
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Radius (µm)")
figure.show()
