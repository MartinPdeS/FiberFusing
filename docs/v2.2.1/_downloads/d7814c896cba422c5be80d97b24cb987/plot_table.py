"""
Write a COMSOL interpolation table
==================================

Each row contains two coordinates in meters followed by dimensionless index. Check three consecutive rows for the fast coordinate.
"""

import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_mesh(section=mesh, path=Path(folder)/"coordinates.txt")
    values = np.loadtxt(file, comments="%")
print(values[:3])
np.testing.assert_allclose(values[:,2].reshape(mesh.mesh.shape), mesh.mesh)

# %%
mesh.plot(region="cladding")
