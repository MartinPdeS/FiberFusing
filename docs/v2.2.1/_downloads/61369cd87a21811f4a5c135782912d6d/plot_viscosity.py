"""
Evaluate a calibrated Arrhenius relation
========================================

Here the coefficients are synthetic. Replace them with measured values for the same material and temperature range.
"""

import numpy as np
import plotly.graph_objects as go
from FiberFusing import Viscosity

model = Viscosity(reference_viscosity=2e6, reference_temperature=1700, activation_energy=3e5)
temperature = np.linspace(1600,1800,101)
eta = [model.at(temperature=t) for t in temperature]
np.testing.assert_allclose(eta[50], 2e6)

# %%
figure = go.Figure(go.Scatter(x=temperature, y=eta))
figure.update_layout(template="plotly_white", xaxis_title="Temperature (K)", yaxis_title="Viscosity (Pa s)", yaxis_type="log")
figure.show()
