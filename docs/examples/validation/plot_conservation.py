"""
Track dopant coverage under smoothing
=====================================

Compare the integrated core coverage before and after a Gaussian blur far from the glass boundary. Normalization near a surface can change this result.
"""

from dataclasses import replace
import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
guide = FiberBundle.circular(fiber=fiber, count=1)
areas = []
for sigma in (0.,0.75e-6,1.5e-6):
    mesh = replace(guide, diffusion=sigma).rasterize(wavelength=1.55e-6, resolution=201, method="conservative")
    areas.append(mesh.material_fractions[2].sum()*mesh.coordinate_system.dx**2)
np.testing.assert_allclose(areas, areas[0], rtol=1e-8, atol=0)
print("Core areas (µm²)", np.array(areas)*1e12)

# %%
mesh.plot(region="0:core", xlim=(-12,12), ylim=(-12,12))
