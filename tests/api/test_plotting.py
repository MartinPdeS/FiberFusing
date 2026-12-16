"""Numerical and display contracts for the Plotly views."""
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import pytest
from plotly.subplots import make_subplots
from FiberFusing import Fiber, FiberBundle, Geometry, Point
from FiberFusing.coordinate_system import CoordinateSystem
from FiberFusing.profile import Profile


@pytest.fixture
def bundle():
    """Return a pair of distinguishable asymmetric step-index fibers."""
    return FiberBundle(fibers=(Fiber.from_catalog(name="SMF28"), Fiber.from_catalog(name="HI1060")),
                       positions=((-60e-6, -5e-6), (60e-6, 5e-6)), fusion_degree=0.4)


def test_composition_and_html(tmp_path):
    """Reuse a requested panel, preserve trace coordinates, and export without opening a browser."""
    figure = make_subplots(cols=2)
    point = Point(position=(2e-6, -3e-6))
    with patch.object(go.Figure, "show") as display:
        result = point.plot(figure=figure, row=1, col=2, show=False, save_as=tmp_path / "plot.html")
        display.assert_not_called()
    assert result is figure
    assert result.data[0].xaxis == "x2"
    assert result.layout.yaxis2.scaleanchor == "x2"
    assert result.data[0].x[0] == pytest.approx(2)
    assert result.data[0].y[0] == pytest.approx(-3)
    assert "Plotly.newPlot" in (tmp_path / "plot.html").read_text()
    with pytest.raises(TypeError, match="figure="):
        point.plot(axes=object(), show=False)
    with pytest.raises(ValueError):
        point.plot(figure=figure, row=1, show=False)


def test_theme_and_layers(bundle):
    """Layer names and holes survive conversion without changing default templates."""
    before = pio.templates.default
    figure = bundle.plot(show=False, theme="dark")
    assert len(figure.data) == 3 and "HI1060" in figure.data[-1].name
    assert figure.layout.paper_bgcolor != bundle.plot(show=False, theme="light").layout.paper_bgcolor
    assert pio.templates.default == before
    tube = Fiber(name="glass", layers=(("glass", 60e-6, 0),))
    shell = FiberBundle.circular(fiber=tube, count=1, bores=((0, 0, 20e-6),))
    assert shell.plot(show=False).data[0].x.count(None) == 2


def test_mesh_orientation_and_hover(bundle):
    """A nonsquare crop distinguishes x and y and identifies the displaced core."""
    grid = CoordinateSystem(nx=81, ny=45, x_min=-150e-6, x_max=150e-6, y_min=-70e-6, y_max=70e-6)
    section = bundle.rasterize(wavelength=1.55e-6, grid=grid, method="conservative")
    trace = section.plot(show=False, gamma=3).data[0]
    np.testing.assert_array_equal(trace.z, section.refractive_index)
    np.testing.assert_allclose(trace.x, grid.x_vector * 1e6)
    np.testing.assert_allclose(trace.y, grid.y_vector * 1e6)
    np.testing.assert_allclose(trace.customdata, section.material_fractions.max(axis=0))
    assert "0:core" in np.asarray(trace.text)
    coverage = section.plot(show=False, region="0:core").data[0]
    np.testing.assert_allclose(coverage.z, section.material_fractions[2])
    np.testing.assert_array_equal(coverage.customdata, section.mesh)
    with pytest.raises(ValueError):
        section.plot(show=False, gamma=-1)


def test_geometry_panels():
    """Patch and raster occupy separate equal-aspect domains."""
    profile = Profile().add_single_fiber(62.5e-6)
    profile.refractive_index = 1.4444
    geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=61)
    figure = geometry.plot(show=False)
    assert figure.layout.yaxis2.scaleanchor == "x2"
    assert figure.data[-1].xaxis == "x2"
    np.testing.assert_array_equal(figure.data[-1].z, geometry.mesh)


def test_slider_and_taper(bundle):
    """Check discrete frames and 3D centers against the rotated, scaled waist."""
    slider = bundle.plot_fusion(degrees=[0.1, 0.6], show=False)
    assert len(slider.frames) == len(slider.layout.sliders[0].steps) == 2
    assert slider.frames[0].data[1].x != slider.frames[1].data[1].x
    device = bundle.taper(length=0.02, waist_ratio=0.5, twist=np.pi/2)
    figure = device.plot_3d(show=False, count=5, samples=32)
    assert figure.data[0].type == "surface"
    np.testing.assert_allclose(figure.data[0].y[:, 0], figure.data[0].y[:, -1])
    for number, line in enumerate(figure.data[1:]):
        x, y = bundle.geometry[1][number]
        assert line.x[-1] == pytest.approx(20)
        np.testing.assert_allclose([line.y[-1], line.z[-1]], [-y * 5e5, x * 5e5])
    with pytest.raises(ValueError):
        device.plot_3d(count=1, show=False)


def test_plot_without_previous_backend():
    """Import and render in a fresh process with legacy libraries blocked."""
    code = """
import sys
sys.modules["matplotlib"] = None
sys.modules["MPSPlots"] = None
from FiberFusing import Point
assert Point(position=(0., 0.)).plot(show=False).data[0].type == "scatter"
"""
    subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[2], check=True)
