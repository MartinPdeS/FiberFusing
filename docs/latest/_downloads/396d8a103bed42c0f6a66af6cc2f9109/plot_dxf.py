"""
Check DXF layer separation
==========================

Closed polylines preserve cladding and core outlines on numbered layers. The DXF insertion unit is millimeters.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_geometry(bundle=pair, path=Path(folder)/"layout.dxf")
    records = file.read_text().splitlines()
    print("Closed contours", records.count("POLYLINE"))
    assert records.count("POLYLINE") == 3
    assert "region_3" in records

# %%
pair.plot()
