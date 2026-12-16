"""
Change the hot-zone growth rate
===============================

Compare the radius at equal total pull. A growing heated region distributes deformation over more glass.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Pull

growth = np.linspace(-0.2,0.6,81)
ratios = [Pull(heating_length=4e-3, stretching_length=12e-3, alpha=a).waist_ratio for a in growth]

# %%
figure = go.Figure(go.Scatter(x=growth, y=ratios))
figure.update_layout(xaxis_title="Hot-zone growth α", yaxis_title="Waist / input radius", template="plotly_white")
figure.show()
