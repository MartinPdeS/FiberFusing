"""
Recover cores from a transverse image
=====================================

The synthetic grayscale frame has a 1 µm pixel pitch. Threshold the jacket and bright cores separately and check the vertical axis sign.
"""

import plotly.graph_objects as go
import numpy as np
from FiberFusing import segment_image, compare_image, Fiber, FiberBundle

y, x = np.mgrid[-75:76, -75:76]
image = (x**2+y**2 <= 60**2).astype(float)
for column, row in ((-19, 3), (22, -4)):
    image[(x-column)**2+(y-row)**2 <= 4**2] = 2.
observed = segment_image(image=image, pixel_size=1e-6, glass_threshold=0.5, core_threshold=1.5)
centers = observed["centers"]*1e6
print("Core centers (µm)", centers)

# %%
figure = go.Figure(go.Heatmap(x=x[0], y=-y[:,0], z=image, showscale=False))
figure.add_scatter(x=centers[:,0], y=centers[:,1], mode="markers", marker=dict(symbol="x",color="red"))
figure.update_layout(template="plotly_white", xaxis_title="x (µm)", yaxis_title="y (µm)", yaxis_scaleanchor="x")
figure.show()
