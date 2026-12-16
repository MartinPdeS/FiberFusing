"""
Round the ends of a transition
===============================

A smooth start and finish are useful when joining a straight section.
Sample a linear taper at a remapped coordinate to prescribe a cubic law.
The physical distance remains the horizontal axis.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
reference = bundle.taper(length=20e-3, waist_ratio=0.25, profile="linear")
distance = np.linspace(0, reference.length, 101)
fraction = distance / reference.length
progress = fraction**2 * (3 - 2 * fraction)
sections = [reference.at(z=reference.length * value) for value in progress]
scale = np.array([section.scale for section in sections])
np.testing.assert_allclose(scale[[0, 50, -1]], [1, 0.625, 0.25])

# %%
# The remapped curve has zero slope at both ends and is steeper in the
# middle. Only the sampled sequence has this shape. Passing the original
# reference to a solver would still request a linear transition.

figure = go.Figure()
figure.add_scatter(x=distance * 1e3, y=scale, name="Cubic")
figure.add_scatter(x=distance * 1e3, y=[reference.at(z=z).scale for z in distance], name="Linear", line_dash="dash")
figure.update_layout(template="plotly_white", xaxis_title="Physical distance (mm)", yaxis_title="Radius / input radius", hovermode="x unified")
figure.show()
