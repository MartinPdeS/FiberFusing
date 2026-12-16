"""
Reconstruct a published diameter change
=======================================

Figure 9 of the experimental study linked below shows a reduction from 125 to 58 µm. Use the 2 mm effective hot zone from Figure 10 as a separate illustrative input. This reconstructs the endpoints and does not independently validate the pull distance.

`Read the measurements <https://doi.org/10.1140/epjti/s40485-020-00062-3>`_.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Pull

draw = Pull.for_waist(heating_length=2e-3, waist_ratio=58/125)
path = draw.trajectory(speed=20e-6, frequency=0.1)
print(f"Predicted extension {draw.stretching_length*1e3:.3f} mm")

# %%
figure = go.Figure(go.Scatter(x=path["time"], y=125*path["ratio"], name="Constant zone"))
figure.add_scatter(x=[0,path["time"][-1]], y=[125,58], mode="markers", name="Specified diameters")
figure.update_layout(template="plotly_white", xaxis_title="Model time (s)", yaxis_title="Diameter (µm)")
figure.show()
