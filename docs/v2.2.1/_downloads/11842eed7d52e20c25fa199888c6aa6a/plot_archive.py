"""
Reconstruct index from saved fractions
======================================

Verify the scalar permittivity convention after a compressed NumPy round trip. No pickled Python objects are needed.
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
    file = export_mesh(section=mesh, path=Path(folder)/"regions.npz")
    with np.load(file, allow_pickle=False) as data:
        reconstructed = np.sqrt(np.einsum("i,ijk->jk", data["indices"]**2, data["fractions"]))
        print(data["names"])
np.testing.assert_allclose(reconstructed, mesh.mesh)

# %%
mesh.plot(region="0:core")
