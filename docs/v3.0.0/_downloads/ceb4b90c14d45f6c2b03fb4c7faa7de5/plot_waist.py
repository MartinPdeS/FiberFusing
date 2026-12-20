"""
Join a contraction, straight waist and return
=============================================

Build a symmetric device from two transitions and a constant section.
Each transition uses a local distance starting at zero.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
bundle = FiberBundle.circular(fiber=fiber, count=1)
down = bundle.taper(length=15e-3, waist_ratio=0.25)
waist = down.at(z=down.length)
hold = waist.taper(length=5e-3, waist_ratio=1.0)
up = waist.taper(length=down.length, waist_ratio=1 / down.waist_ratio)

# %%
# A ratio is relative to that segment's input. Multiplying by four on
# the return restores the original radius. Skip duplicate join positions.

distance = []
radius = []
offset = 0.0
for segment in (down, hold, up):
    local = np.linspace(0, segment.length, 101)
    for z in local[1:] if distance else local:
        distance.append(offset + z)
        radius.append(segment.at(z=z).scale * fiber.layers[0][1])
    offset += segment.length
np.testing.assert_allclose(radius[0], radius[-1])
assert np.all(np.diff(distance) > 0)

# %%
# The radius is continuous. Its slope jumps at each end of the waist.
# This figure assembles samples for inspection, not a single solver taper.

figure = go.Figure()
for sign in (1, -1):
    figure.add_scatter(x=np.array(distance) * 1e3, y=sign * np.array(radius) * 1e6,
                       line_color="#147ba1", fill="tonexty" if sign == -1 else None)
figure.add_vrect(x0=15, x1=20, fillcolor="#ed9e40", opacity=0.2, line_width=0, annotation_text="5 mm waist")
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Glass boundary (µm)", showlegend=False)
figure.show()
