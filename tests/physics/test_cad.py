"""Optional CAD interoperability tests using an independent reader for STL."""

import numpy as np
import pytest
from FiberFusing import Fiber, FiberBundle, export_geometry, export_taper


def test_cad_files(tmp_path):
    """Check mesh labels and compare the STL loft volume to a conical frustum in mm³."""
    gmsh = pytest.importorskip("gmsh")
    bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
    for extension in ("step", "msh", "stl"):
        file = export_geometry(bundle=bundle, path=tmp_path / f"section.{extension}", length=0.1e-3)
        assert file.stat().st_size
    assert "region_2" in (tmp_path / "section.msh").read_text()
    device = bundle.taper(length=1e-3, waist_ratio=0.5, profile="linear")
    for extension in ("step", "stl"):
        file = export_taper(device=device, path=tmp_path / f"loft.{extension}", count=3, samples=32)
        assert file.stat().st_size
    assert not gmsh.isInitialized()
    pv = pytest.importorskip("pyvista")
    mesh = pv.read(tmp_path / "loft.stl")
    assert mesh.n_open_edges == 0
    expected = np.pi * 0.0625**2 * (1 + 0.5 + 0.25) / 3
    assert mesh.volume == pytest.approx(expected, rel=0.01)
