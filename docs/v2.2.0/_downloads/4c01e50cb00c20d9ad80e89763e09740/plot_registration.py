"""
Measure residuals against a nominal design
==========================================

Compare a registered synthetic image to two nominal positions. Assignment minimizes total squared distance in the calibrated plane.
"""

import plotly.graph_objects as go
import numpy as np
from FiberFusing import segment_image, compare_image, Fiber, FiberBundle

y, x = np.mgrid[-75:76, -75:76]
image = (x**2+y**2 <= 60**2).astype(float)
for column, row in ((-19, 3), (22, -4)):
    image[(x-column)**2+(y-row)**2 <= 4**2] = 2.
guide = FiberBundle.multicore(fiber=Fiber.from_catalog(name="SMF28"), centers=((-20e-6,0),(20e-6,0)), radius=60e-6)
report = compare_image(bundle=guide, image=image, pixel_size=1e-6, glass_threshold=.5, core_threshold=1.5)
print(f"RMS center error {report['rms']*1e6:.2f} µm")
assert np.allclose(report["residuals"]*1e6, [[1,-3],[2,4]])

# %%
figure = go.Figure()
for axis, values in zip(("x","y"), report["residuals"].T):
    figure.add_bar(x=["Left","Right"], y=values*1e6, name=axis)
figure.update_layout(template="plotly_white", yaxis_title="Measured minus nominal (µm)")
figure.show()
