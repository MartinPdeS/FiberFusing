"""
Check glass area along the draw
================================

For a fixed shape, homogeneous scaling changes area as the square of
the radius ratio. Compare actual polygon areas with this prediction.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.linear(fiber=Fiber.from_catalog(name="SMF28"), count=2, fusion_degree=0.4)
taper = bundle.taper(length=25e-3, waist_ratio=0.2)
z = np.linspace(0, taper.length, 17)
area = np.array([taper.at(z=position).geometry[0].area for position in z])
prediction = taper.waist_ratio ** (2 * z / taper.length)
np.testing.assert_allclose(area / area[0], prediction, rtol=1e-10)
print(f"Remaining glass area at waist = {100 * area[-1] / area[0]:.1f}%")

# %%
# At the waist the area is 4% of its initial value. The reciprocal is
# a local material stretch only under a volume-preserving draw assumption.

figure = go.Figure()
figure.add_scatter(x=z * 1e3, y=prediction, name="Squared scale", mode="lines")
figure.add_scatter(x=z * 1e3, y=area / area[0], name="Glass polygon", mode="markers")
figure.update_layout(template="plotly_white", xaxis_title="Distance (mm)", yaxis_title="Area / input area")
figure.show()
