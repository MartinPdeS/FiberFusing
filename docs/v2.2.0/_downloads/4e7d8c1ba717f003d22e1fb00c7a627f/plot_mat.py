"""
Prepare an x-first optical index dataset
========================================

Check coordinates and transpose convention before importing the MATLAB arrays into an optical solver.
"""

from scipy.io import loadmat
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_mesh(section=mesh, path=Path(folder)/"index.mat")
    arrays = loadmat(file)
print("x and y column shapes", arrays["x"].shape, arrays["y"].shape)
np.testing.assert_allclose(arrays["n"].T, mesh.mesh)

# %%
mesh.plot()
