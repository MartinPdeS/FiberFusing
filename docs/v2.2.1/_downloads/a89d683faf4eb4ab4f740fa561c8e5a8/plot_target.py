"""
Solve for a prescribed waist diameter
=====================================

Use the inverse draw formula for a 25 µm waist starting from a 125 µm fiber. Verify the resulting ratio.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Pull

alpha = np.linspace(-0.15,0.4,61)
draws = [Pull.for_waist(heating_length=4e-3, waist_ratio=25/125, alpha=value) for value in alpha]
np.testing.assert_allclose([draw.waist_ratio for draw in draws], 0.2)

# %%
figure = go.Figure(go.Scatter(x=alpha, y=[draw.stretching_length*1e3 for draw in draws]))
figure.update_layout(template="plotly_white", xaxis_title="Hot-zone growth α", yaxis_title="Total pull (mm)")
figure.show()
