"""
Inspect SVG paths and physical units
====================================

Export a drawing with one compound path per material. The view box accounts for the opposite vertical direction used by SVG.
"""

from xml.etree import ElementTree
from pathlib import Path
from tempfile import TemporaryDirectory
from FiberFusing import export_mesh, export_geometry
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)
mesh = pair.rasterize(wavelength=1.55e-6, resolution=129, method="conservative")
with TemporaryDirectory() as folder:
    file = export_geometry(bundle=pair, path=Path(folder)/"pair.svg")
    drawing = ElementTree.parse(file).getroot()
    print("Physical width", drawing.get("width"))
    print("Region IDs", [path.get("id") for path in drawing])

# %%
pair.plot()
