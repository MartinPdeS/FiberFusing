"""
Estimate the original length of glass
=====================================

Assume a uniform starting fiber, no material loss and constant density.
Equate the final glass volume with a cylinder of the starting area.
The difference between final and starting lengths estimates elongation.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
length = 30e-3
ratio = 0.2
distance = np.linspace(0, length, 301)
original = {}
for law in ("linear", "exponential"):
    taper = bundle.taper(length=length, waist_ratio=ratio, profile=law)
    relative_area = np.array([taper.at(z=z).scale**2 for z in distance])
    intervals = np.diff(distance) * (relative_area[1:] + relative_area[:-1]) / 2
    original[law] = np.r_[0, np.cumsum(intervals)]
    print(f"{law} input {original[law][-1] * 1e3:.2f} mm, extension {(length - original[law][-1]) * 1e3:.2f} mm")

# %%
# Compare the trapezoidal sums with the exact integrals of the squared
# scale. The displayed extension refers to this transition alone.

np.testing.assert_allclose(original["linear"][-1], length * (1 + ratio + ratio**2) / 3, rtol=2e-5)
np.testing.assert_allclose(original["exponential"][-1], length * (ratio**2 - 1) / (2 * np.log(ratio)), rtol=2e-5)

# %%
# The dashed reference has no change in cross-section. The vertical gap
# from it is the accumulated extension at that axial position.

figure = go.Figure()
figure.add_scatter(x=distance * 1e3, y=distance * 1e3, name="Unchanged", line=dict(dash="dash", color="gray"))
for law, values in original.items():
    figure.add_scatter(x=distance * 1e3, y=values * 1e3, name=law)
figure.update_layout(template="plotly_white", xaxis_title="Final distance (mm)", yaxis_title="Original material length (mm)", hovermode="x unified")
figure.show()
