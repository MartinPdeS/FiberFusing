"""
Split stage travel asymmetrically
=================================

Assign one quarter of the total travel to the left stage. The resulting midpoint drift is distinct from the waist ratio.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Pull

draw = Pull(heating_length=4e-3, stretching_length=10e-3, alpha=0.1)
path = draw.trajectory(speed=2e-4, frequency=0.2, left_fraction=0.25)
middle = (path["left"]+path["right"])/2
np.testing.assert_allclose(middle[-1], 2.5e-3)

# %%
figure = go.Figure()
for values, name in ((path["left"], "Left"), (middle, "Midpoint"), (path["right"], "Right")):
    figure.add_scatter(x=path["time"], y=values*1e3, name=name)
figure.update_layout(template="plotly_white", xaxis_title="Time (s)", yaxis_title="Displacement (mm)")
figure.show()
