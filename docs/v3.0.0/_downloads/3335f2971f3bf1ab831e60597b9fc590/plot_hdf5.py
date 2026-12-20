"""
Read a window of an HDF5 mesh
=============================

Read a small window without loading every region fraction. Rows correspond to increasing y.
"""

import h5py
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_mesh(section=mesh, path=Path(folder)/"index.h5")
    with h5py.File(file) as data:
        print("Axes", data.attrs["axes"], "units", data.attrs["units"])
        window = data["n"][50:80, 10:60]
np.testing.assert_allclose(window, mesh.mesh[50:80,10:60])

# %%
mesh.plot(xlim=(-90,-20), ylim=(-20,20))
