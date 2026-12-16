"""Cross-section regressions in SI units."""
from dataclasses import replace
import plotly.graph_objects as go
from scipy import sparse
from FiberFusing import Fiber, FiberBundle
from FiberFusing.coordinate_system import CoordinateSystem
import numpy as np
import pytest
from FiberFusing import Geometry
from FiberFusing.profile import Profile


def test_scrambling_reproducibility():
    """A fixed seed produces the same perturbation on independent geometries."""
    profile = Profile().add_single_fiber(62.5e-6)
    profile.refractive_index = 1.444
    results = []
    for _ in range(2):
        geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=120)
        original = geometry.mesh.copy()
        geometry.randomize_fiber_structures_index(0.001, seed=2)
        assert np.any(original != geometry.mesh)
        results.append(geometry.mesh)
    np.testing.assert_array_equal(*results)


def test_legacy_sampling():
    """Layer ordering and output axes agree with the original geometry."""
    profile = Profile().add_single_fiber(62.5e-6)
    profile.refractive_index = 1.444
    geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=120)
    np.testing.assert_array_equal(geometry.rasterize().mesh, geometry.mesh)
    assert geometry.rasterize(resolution=41, method="conservative").mesh.shape == (41, 41)


@pytest.mark.parametrize("method", ["binary", "supersampling", "conservative"])
def test_wavelength_sweep(method):
    """Fractions stay constant and nested material boundaries remain disjoint."""
    fiber = Fiber.from_catalog(name="SMF28")
    bundle = FiberBundle.circular(fiber=fiber, count=1)
    first = bundle.rasterize(wavelength=1.55e-6, resolution=101, method=method)
    second = bundle.rasterize(wavelength=1.31e-6, resolution=101, method=method)
    assert first.material_fractions is second.material_fractions
    assert first.mesh[50, 50] < second.mesh[50, 50]
    np.testing.assert_allclose(first.material_fractions.sum(axis=0), 1, atol=1e-14)
    assert first.material_ids[50, 50] == 2
    if method == "conservative":
        area = first.material_fractions[2].sum() * first.coordinate_system.dx**2
        assert area == pytest.approx(np.pi * (4.1e-6)**2, rel=1e-5, abs=0)


def test_taper_and_layout():
    """Unequal cores follow the scale and rotation of a hexagonal array."""
    bundle = FiberBundle.hexagonal(center=Fiber.from_catalog(name="SMF28"), surrounding=Fiber.from_catalog(name="HI1060"),
                                    rings=1, fusion_degree=0.4)
    device = bundle.taper(length=0.03, waist_ratio=0.1, twist=np.pi/2, diffusion=1e-7)
    waist = device.at(z=0.03)
    assert len(waist.regions) == 8
    np.testing.assert_allclose(waist.geometry[1][:, 0], -bundle.geometry[1][:, 1] / 10, atol=1e-19)
    assert waist.geometry[0].area == pytest.approx(bundle.geometry[0].area / 100, rel=1e-12, abs=0)
    mesh = waist.rasterize(wavelength=1.55e-6, resolution=150)
    np.testing.assert_allclose(mesh.material_fractions.sum(axis=0), 1)
    for figure in (mesh.plot(show=False), device.plot_cross_sections(count=2, show=False), device.plot_longitudinal(show=False)):
        assert isinstance(figure, go.Figure) and figure.data
    with pytest.raises(ValueError):
        device.at(z=-0.1)


@pytest.mark.parametrize("model", ["viscous", "surface_energy"])
def test_relaxation(model):
    """A two-lobed interface loses perimeter without losing glass."""
    fiber = Fiber.from_catalog(name="SMF28")
    bundle = FiberBundle(fibers=(fiber, fiber), positions=((-60e-6, 0), (60e-6, 0)), fusion_degree=0.4)
    initial = bundle.geometry[0]
    final = replace(bundle, model=model).geometry[0]
    assert final.is_valid and final.length < initial.length
    assert final.area == pytest.approx(initial.area, rel=1e-12, abs=0)


def test_translation_and_symmetry():
    """Subpixel shifts preserve core area on an asymmetric grid."""
    fiber = Fiber.from_catalog(name="SMF28")
    grid = CoordinateSystem(nx=85, ny=111, x_min=-80e-6, x_max=80e-6, y_min=-90e-6, y_max=90e-6)
    for shift in (0, 0.3e-6, 2.9e-6):
        bundle = FiberBundle(fibers=(fiber,), positions=((shift, 0),))
        mesh = bundle.rasterize(wavelength=1.55e-6, grid=grid, method="conservative")
        core = mesh.material_fractions[-1]
        assert core.shape == (111, 85)
        np.testing.assert_allclose(core, core[::-1], atol=1e-12)
        assert core.sum() * grid.dx * grid.dy == pytest.approx(np.pi * (4.1e-6)**2, rel=1e-5, abs=0)


def test_radial_reference():
    """Check scalar LP01 convergence independently with a Cartesian finite difference operator."""
    pytest.importorskip("PyFiberModes")
    from PyFiberModes.mode import LP01
    from TypedUnit import ureg

    fiber = Fiber.from_catalog(name="SMF28")
    wavelength = 1.55e-6
    reference = fiber.to_pyfibermodes(wavelength=1550 * ureg.nanometer).analysis.effective_index(mode=LP01).magnitude
    bundle = FiberBundle.circular(fiber=fiber, count=1)
    errors = []
    for resolution in (41, 101):
        grid = CoordinateSystem(nx=resolution, ny=resolution, x_min=-20e-6, x_max=20e-6, y_min=-20e-6, y_max=20e-6)
        mesh = bundle.rasterize(wavelength=wavelength, grid=grid, method="conservative")
        laplacian = sparse.diags([1., -2., 1.], [-1, 0, 1], shape=(resolution, resolution)) / grid.dx**2
        operator = sparse.kronsum(laplacian, laplacian) * (wavelength / (2 * np.pi))**2 + sparse.diags(mesh.permittivity.ravel())
        eigenvalue = sparse.linalg.eigsh(operator, k=1, sigma=mesh.indices[-1]**2, return_eigenvectors=False, v0=np.ones(resolution**2))[0]
        errors.append(abs(np.sqrt(eigenvalue) - reference))
    assert errors[1] < errors[0] and errors[1] < 2e-5


def test_units_and_catalog_validation():
    """Equivalent wavelengths and lengths produce matching meshes."""
    units = pytest.importorskip("TypedUnit").ureg
    fiber = Fiber.from_catalog(name="SMF28")
    bundle = FiberBundle.circular(fiber=fiber, count=1)
    first = bundle.rasterize(wavelength=1550 * units.nanometer, padding=10 * units.micrometer)
    second = bundle.rasterize(wavelength=1.55 * units.micrometer, padding=1e-5)
    np.testing.assert_allclose(first.mesh, second.mesh)
    with pytest.raises(ValueError):
        Fiber(name="bad", layers=(("clad", 1., 0.), ("core", 2., 0.1)))


def test_fusion_continuity():
    """Small changes of imposed pitch give small changes of glass area and position."""
    fiber = Fiber.from_catalog(name="SMF28")
    bundle = FiberBundle.hexagonal(center=fiber, surrounding=fiber, rings=1, fusion_degree=0.5)
    shifted = replace(bundle, fusion_degree=0.50001)
    original = bundle.geometry[0]
    assert original.symmetric_difference(shifted.geometry[0]).area / original.area < 1e-4
    assert original.area == pytest.approx(7 * np.pi * (62.5e-6)**2, rel=1e-12, abs=0)


def test_capillary_collapse():
    """The bore closes while conserving glass independently of the taper ratio."""
    capillary = Fiber(name="tube", layers=(("glass", 60e-6, 0),))
    bundle = FiberBundle.circular(fiber=capillary, count=1, bores=((0, 0, 40e-6),))
    device = bundle.taper(length=0.01, waist_ratio=1, collapse=1)
    for position in (0., 0.005, 0.01):
        section = device.at(z=position)
        shape = section.geometry[0]
        assert len(shape.interiors) == int(position < 0.01)
        assert shape.area == pytest.approx(bundle.geometry[0].area, rel=1e-12, abs=0)
        mesh = section.rasterize(wavelength=1.55e-6, method="conservative", resolution=81)
        assert mesh.material_fractions[1].sum() * mesh.coordinate_system.dx**2 == pytest.approx(shape.area, rel=1e-11, abs=0)


def test_pyoptik_dispersion(tmp_path):
    """Pass unit-aware vacuum wavelengths to the optional PyOptik interface."""
    material_type = pytest.importorskip("PyOptik.material.sellmeier_class").SellmeierMaterial
    path = tmp_path / "example.yml"
    path.write_text("DATA:\n  - type: formula 2\n    coefficients: 1.0 0.01 0.5 0.1\n    wavelength_range: 0.2 2.0\n")
    material = material_type(filename="example", file_path=path)
    fiber = Fiber.from_catalog(name="SMF28", cladding=material)
    assert fiber.indices(wavelength=800e-9)[0] == pytest.approx(np.sqrt(2 + 0.01 * 0.8**2 / (0.8**2 - 0.5)))


def test_lightwave_axes():
    """LightWave2D uses x first and absolute permittivity in its experiment."""
    grid_type = pytest.importorskip("LightWave2D.grid").Grid
    from LightWave2D.experiment import Experiment
    from LightWave2D.physics import Physics
    from TypedUnit import ureg

    grid = grid_type(resolution=2 * ureg.micrometer, size_x=160 * ureg.micrometer, size_y=180 * ureg.micrometer)
    experiment = Experiment(grid=grid)
    bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
    component = bundle.to_lightwave2d(grid=grid, wavelength=1.55e-6)
    experiment.components.append(component)
    assert component.epsilon.shape == grid.shape
    np.testing.assert_allclose((experiment.get_epsilon() / Physics.epsilon_0).m_as("dimensionless"), component.epsilon)
