"""
Trace an idealized brushing trajectory
======================================

A triangular path scans between the ends of the evolving hot zone. The frequency is in cycles per second.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Pull

draw = Pull(heating_length=4e-3, stretching_length=10e-3, alpha=0.1)
path = draw.trajectory(speed=1e-3, frequency=0.5, count=501)
limit = path["hot_zone"]/2

# %%
figure = go.Figure()
for values, label in ((limit,"Right edge"),(-limit,"Left edge"),(path["brush"],"Brush")):
    figure.add_scatter(x=path["time"], y=values*1e3, name=label)
figure.update_layout(template="plotly_white", xaxis_title="Time (s)", yaxis_title="Position (mm)")
figure.show()
