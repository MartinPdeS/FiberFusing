"""
Estimate yield for a pitch specification
========================================

Draw reproducible independent Gaussian errors. Invalid designs count against yield and stay visible in the report.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import tolerance_study
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
results = tolerance_study(bundle=pair, deviations={"pitch_ratio":0.02,"core_ratio":0.01}, count=200, seed=18)
spacing = results["core_spacing"]*1e6
print("Valid fraction", results["valid"].mean())
print("Yield", np.mean((spacing >= 110) & (spacing <= 117)))

# %%
figure = go.Figure(go.Histogram(x=spacing, nbinsx=20))
figure.add_vrect(x0=110, x1=117, opacity=0.15, fillcolor="green")
figure.update_layout(template="plotly_white", xaxis_title="Pitch (µm)", yaxis_title="Devices")
figure.show()
