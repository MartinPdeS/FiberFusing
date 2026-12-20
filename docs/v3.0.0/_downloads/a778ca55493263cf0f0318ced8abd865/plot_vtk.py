"""
Check a rectilinear VTK grid
============================

The planar export uses one z plane at zero and stores both refractive index and dominant material ID.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_mesh(section=mesh, path=Path(folder)/"plane.vtk")
    lines = file.read_text().splitlines()
print(lines[:5])
assert "SCALARS material_id double 1" in lines

# %%
mesh.plot(region="background")
