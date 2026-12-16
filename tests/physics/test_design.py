"""Analytical, geometry, metrology and interchange checks."""

from dataclasses import replace
from xml.etree import ElementTree
import numpy as np
import pytest
import shapely
from scipy.io import loadmat
from FiberFusing import (
    Fiber,
    FiberBundle,
    Pull,
    Taper,
    Viscosity,
    measurements,
    tolerance_study,
    export_geometry,
    export_mesh,
    compare_image,
)
from FiberFusing.coordinate_system import CoordinateSystem

fiber = Fiber.from_catalog(name="SMF28")
pair = FiberBundle(fibers=(fiber, fiber), positions=((-62.5e-6, 0), (62.5e-6, 0)), fusion_degree=0.4)


@pytest.mark.parametrize("profile", ["linear", "exponential", "cubic", "quintic", "gaussian", "alpha"])
def test_profile_derivative(profile):
    """Check derivatives against central differences and scalar positions against array evaluation."""
    device = pair.taper(length=0.03, waist_ratio=0.18, profile=profile, alpha=0.3 if profile == "alpha" else 0)
    z = np.linspace(0.001, 0.029, 30).reshape(5, 6)[:, ::2]
    h = 1e-7
    numeric = (device.ratio(z=z + h) - device.ratio(z=z - h)) / (2 * h)
    np.testing.assert_allclose(device.gradient(z=z), numeric, rtol=3e-7, atol=1e-7)
    np.testing.assert_allclose(
        device.ratio(z=z), np.array([device.at(z=value).scale for value in z.flat]).reshape(z.shape)
    )
    np.testing.assert_allclose(device.ratio(z=[0, device.length]), [1.0, 0.18])
    assert device.ratio(z=[]).shape == (0,)
    with pytest.raises(ValueError):
        device.gradient(z=np.nan)


@pytest.mark.parametrize("alpha", [-0.1, 0, 1e-10, 0.3])
def test_volume_and_inverse(alpha):
    """Glass volume of a symmetric draw equals initial hot-zone area times its length."""
    draw = Pull.for_waist(heating_length=5e-3, waist_ratio=0.25, alpha=alpha)
    device = pair.pull(heating_length=draw.heating_length, stretching_length=draw.stretching_length, alpha=alpha)
    assert device.material_length == pytest.approx(draw.heating_length, rel=1e-11)
    assert device.length == pytest.approx(draw.heating_length + draw.stretching_length)
    np.testing.assert_allclose(device.ratio(z=device.breaks), [1, 0.25, 0.25, 1])
    path = draw.trajectory(speed=1e-3, frequency=3, left_fraction=0.2)
    np.testing.assert_allclose(path["right"] - path["left"], path["time"] * 1e-3)
    assert abs(path["ratio"][-1] - 0.25) < 1e-13
    assert len(draw.plot_pull(speed=1e-3, initial_radius=62e-6, count=3, show=False).frames) == 3


def test_compound_and_views():
    """Mirrored segments retrace both scale and twist."""
    device = Taper(bundle=pair)
    device.add_exponential(length=1e-3, waist_ratio=0.7, twist=np.pi / 2)
    device.add_transition(length=3e-3, waist_ratio=0.6, profile="cubic")
    device.add_waist(length=0.5e-3).add_mirrored_transition()
    z = np.linspace(0, device.length, 31)
    np.testing.assert_allclose(device.ratio(z=z), device.ratio(z=z[::-1]))
    np.testing.assert_allclose(device.at(z=device.length).geometry[1], pair.geometry[1], atol=1e-17)
    assert not device.self_similar
    view = device.plot_dashboard(wavelength=1.55e-6, resolution=31, count=5, show=False)
    assert len(view.frames) >= 5
    assert all(len(frame.data) == len(frame.traces) for frame in view.frames)
    assert device.plot_3d(volumetric=True, wavelength=1.55e-6, show=False).data[-1].type == "surface"
    assert device.plot_evolution(count=4, show=False).frames
    assert device.compare(other=device, count=5, show=False).data


def test_units():
    """Convert physical quantities at model boundaries and reject incompatible inputs."""
    ureg = pytest.importorskip("TypedUnit").ureg
    draw = Pull(heating_length=5 * ureg.mm, stretching_length=1 * ureg.cm)
    assert draw.waist_ratio == pytest.approx(np.exp(-1))
    device = pair.taper(length=20 * ureg.mm, waist_ratio=0.2, twist=180 * ureg.degree)
    assert device.twist == pytest.approx(np.pi)
    np.testing.assert_allclose(device.ratio(z=np.array([0, 10, 20]) * ureg.mm), [1, np.sqrt(0.2), 0.2])
    model = Viscosity(
        reference_viscosity=2 * ureg.Pa * ureg.s,
        reference_temperature=1200 * ureg.K,
        activation_energy=50 * ureg.kJ / ureg.mol,
    )
    assert model.at(temperature=1200 * ureg.K) == pytest.approx(2)
    with pytest.raises((TypeError, ValueError)):
        pair.taper(length=1 * ureg.second, waist_ratio=0.3)


def test_microstructure():
    """Compare lattice hole counts, rod coverage and bore topology."""
    pcf = FiberBundle.photonic_crystal(radius=50e-6, pitch=12e-6, hole_radius=3e-6, rings=2, core_radius=5e-6)
    assert len(pcf.geometry[0].interiors) == 19
    nested = FiberBundle.antiresonant(radius=60e-6, jacket=8e-6, tube_radius=12e-6, wall=1e-6, nested_radius=5e-6)
    assert len(nested.geometry[0].interiors) == 13
    panda = FiberBundle.panda(fiber=fiber, rod_radius=8e-6, offset=22e-6, rod_index=1.47)
    assert panda.rasterize(wavelength=1.55e-6, resolution=101).mesh.max() == pytest.approx(1.47)
    with pytest.raises(ValueError):
        FiberBundle.polished(fiber=fiber, depth=61e-6)
    with pytest.raises(ValueError):
        FiberBundle.from_polygon(polygon=shapely.Polygon())


@pytest.mark.parametrize("method", ["binary", "conservative", "supersampling"])
def test_tiles(method):
    """Compare parallel stripes against independent full-grid rasterization on an asymmetric mesh."""
    grid = CoordinateSystem(nx=71, ny=49, x_min=-150e-6, x_max=135e-6, y_min=-85e-6, y_max=78e-6)
    full = pair.rasterize(wavelength=1.55e-6, grid=grid, method=method)
    tiles = list(pair.iter_tiles(grid=grid, wavelength=1.55e-6, method=method, rows=12, workers=2))
    np.testing.assert_allclose(np.concatenate([t.mesh for _, t in tiles]), full.mesh, atol=1e-12)


def test_inverse():
    """Recover known parameters and distinguish unattainable targets."""
    target = measurements(bundle=replace(pair, scale=0.6, pitch_scale=0.5, core_scale=0.7))
    keys = ["outer_diameter", "core_spacing", "core_diameter"]
    result = pair.optimize(
        targets={key: target[key] for key in keys},
        variables=["waist_ratio", "pitch_ratio", "core_ratio"],
        uncertainty={key: 1e-7 for key in keys},
    )
    assert result.success and result.rank == 3 and result.standard_errors
    np.testing.assert_allclose(list(result.parameters.values()), [0.6, 0.5, 0.7], atol=1e-8)
    assert not pair.optimize(targets={"core_diameter": 30e-6}, variables=["core_ratio"]).success
    values = tolerance_study(bundle=pair, deviations={"core_ratio": 0.01}, count=30, seed=2)
    assert values["valid"].all() and np.std(values["core_diameter"]) > 0


def test_metrology():
    """Recover two synthetic cores in physical coordinates including the camera y flip."""
    y, x = np.mgrid[-80:81, -80:81]
    pixels = (x * x + y * y <= 60**2).astype(float)
    for a, b in [(-20, 5), (21, -6)]:
        pixels[(x - a) ** 2 + (y + b) ** 2 <= 16] = 2
    bundle = FiberBundle.multicore(fiber=fiber, radius=60e-6, centers=[(-20e-6, 5e-6), (21e-6, -6e-6)])
    result = compare_image(bundle=bundle, image=pixels, pixel_size=1e-6, glass_threshold=0.5, core_threshold=1.5)
    assert result["rms"] < 1e-15 and abs(result["diameter_error"]) < 0.01


def test_exchange(tmp_path):
    """Recover axis orientation and region identifiers from exported datasets."""
    grid = CoordinateSystem(nx=65, ny=35, x_min=-135e-6, x_max=127e-6, y_min=-70e-6, y_max=90e-6)
    mesh = pair.rasterize(wavelength=1.55e-6, grid=grid)
    for ext in ("svg", "dxf"):
        file = export_geometry(bundle=pair, path=tmp_path / f"pair.{ext}")
        assert file.stat().st_size
    assert len(ElementTree.parse(tmp_path / "pair.svg").getroot()) == 3
    for ext in ("npz", "mat", "vtk", "txt"):
        export_mesh(section=mesh, path=tmp_path / f"pair.{ext}")
    np.testing.assert_allclose(loadmat(tmp_path / "pair.mat")["n"].T, mesh.mesh)
    np.testing.assert_allclose(np.loadtxt(tmp_path / "pair.txt", comments="%")[:, 2], mesh.mesh.ravel())
    np.testing.assert_array_equal(np.load(tmp_path / "pair.npz")["material_id"], mesh.material_ids)
    h5py = pytest.importorskip("h5py")
    with h5py.File(export_mesh(section=mesh, path=tmp_path / "pair.h5")) as file:
        np.testing.assert_array_equal(file["n"][:], mesh.mesh)
