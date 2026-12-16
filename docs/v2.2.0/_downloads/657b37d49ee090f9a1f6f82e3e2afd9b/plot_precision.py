"""
Propagate measurement uncertainty into ratios
=============================================

The weighted fit assumes independent diameter and pitch measurements. Read local standard errors only for identifiable interior fits.
"""

import plotly.graph_objects as go
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
fit = pair.optimize(targets={"core_spacing":55e-6,"outer_diameter":130e-6},
                    variables=["pitch_ratio","waist_ratio"], uncertainty={"core_spacing":0.4e-6,"outer_diameter":0.7e-6})
print("Jacobian rank", fit.rank)
assert fit.success and fit.rank == 2

# %%
figure = go.Figure(go.Bar(x=list(fit.standard_errors), y=list(fit.standard_errors.values())))
figure.update_layout(template="plotly_white", yaxis_title="Local standard error of ratio")
figure.show()
