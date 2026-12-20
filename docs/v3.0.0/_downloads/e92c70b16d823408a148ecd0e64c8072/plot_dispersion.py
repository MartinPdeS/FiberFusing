"""
Reuse material coverage across wavelengths
==========================================

A fixed geometry permits one cached set of area fractions. Only wavelength-dependent indices change.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
waves = np.linspace(1.25e-6, 1.65e-6, 41)
meshes = [pair.rasterize(wavelength=w, resolution=121) for w in waves]
assert all(mesh.material_fractions is meshes[0].material_fractions for mesh in meshes)

# %%
figure = go.Figure()
for index in (1,2):
    figure.add_scatter(x=waves*1e9, y=[mesh.indices[index] for mesh in meshes], name=meshes[0].names[index])
figure.update_layout(template="plotly_white", xaxis_title="Vacuum wavelength (nm)", yaxis_title="Index")
figure.show()
