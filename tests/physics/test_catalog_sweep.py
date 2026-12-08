"""Public assembly parameters and SMF28 mesh refinement."""

from unittest.mock import patch
import numpy as np
import pytest
from scipy.ndimage import center_of_mass, label
from scipy.optimize import minimize_scalar
from scipy.spatial.distance import cdist
from FiberFusing import Geometry
from FiberFusing.profile import Profile, StructureType


@pytest.mark.parametrize("arrangement", list(StructureType))
@pytest.mark.parametrize("tolerance", [None, 2e-6])
def test_profile_solver_tolerance(arrangement, tolerance):
    """Check the dimensionless tolerance at the scalar optimizer boundary."""
    profile = Profile(tolerance_factor=tolerance)
    with patch("FiberFusing.connection.connection_optimization.minimize_scalar", wraps=minimize_scalar) as solve:
        profile.add_structure(arrangement, 2, 1, 0.4)
    spacing = 2 * (1 - 0.4 * (2 - np.sqrt(2)))
    assert solve.call_args.kwargs["options"]["xatol"] == pytest.approx(
        spacing * (1e-10 if tolerance is None else tolerance), abs=1e-16
    )


def test_fused_line_orientation():
    """A quarter turn rotates shifted cores about the origin at constant area."""
    horizontal = Profile().add_structure(StructureType.LINEAR, 2, 62.5e-6, 0.4)
    vertical = Profile().add_structure(StructureType.LINEAR, 2, 62.5e-6, 0.4, angle_shift=90)
    np.testing.assert_allclose(
        [(core.x, core.y) for core in vertical.cores],
        [(-core.y, core.x) for core in horizontal.cores], atol=1e-12,
    )
    assert vertical.clad_structure.area == pytest.approx(horizontal.clad_structure.area, rel=1e-7, abs=0)


def test_smf28_ring_mesh_refinement():
    """Recover three distinct SMF28 core areas and centroids from the index mesh."""
    profile = Profile().add_structure(StructureType.CIRCULAR, 3, 62.5e-6, 0.4)
    profile.refractive_index = 1.4444
    expected_centers = [(core.x, core.y) for core in profile.cores]
    errors = []
    for resolution in (101, 501):
        geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=resolution)
        grid = geometry.coordinate_system
        mesh = geometry.mesh
        np.testing.assert_allclose(np.unique(mesh), [1, 1.4444, np.hypot(1.4444, 0.14)])
        np.testing.assert_array_equal(mesh > 1, profile.get_rasterized_mesh(grid))
        labels, count = label(mesh > profile.refractive_index)
        assert count == 3
        indices = np.arange(1, count + 1)
        areas = np.bincount(labels.ravel())[1:] * grid.dx * grid.dy
        rows, columns = np.array(center_of_mass(labels > 0, labels, indices)).T
        centers = np.column_stack((grid.x_vector[0] + columns * grid.dx, grid.y_vector[0] + rows * grid.dy))
        distances = cdist(centers, expected_centers)
        assert len(np.unique(distances.argmin(axis=1))) == count
        errors.append((max(abs(areas / (np.pi * (4.1e-6)**2) - 1)), distances.min(axis=1).max()))
    coarse, fine = np.array(errors)
    assert np.all(fine < coarse)
    assert fine[0] < 0.05
    assert fine[1] < 0.2e-6


def test_three_core_ring_retains_equilateral_spacing_at_strong_fusion():
    """Equal connections must preserve rotational symmetry even near polygon slivers."""
    profile = Profile().add_structure(StructureType.CIRCULAR, 3, 62.5e-6, 0.55)
    centers = np.array([(core.x, core.y) for core in profile.cores])
    spacing = np.linalg.norm(centers - np.roll(centers, 1, axis=0), axis=1)
    np.testing.assert_allclose(spacing, spacing.mean(), rtol=2e-5, atol=0)


@pytest.mark.parametrize(
    ("fiber_name", "indices"),
    [
        ("F2028M21", [1.33, 1.4444, np.hypot(1.4444, 0.19), np.sqrt(1.4444**2 + 0.19**2 + 0.11**2)]),
        ("fluorine_doped_1%_capillary", [1.33, 1.4444]),
    ],
)
def test_profile_constructor_preserves_inner_catalog_layers(fiber_name, indices):
    """Cover both multilayer and cladding-only records with a non-air background."""
    profile = Profile().add_single_fiber(62.5e-6)
    profile.refractive_index = 1.4444
    geometry = Geometry.from_profile(profile=profile, fiber_name=fiber_name, background_index=1.33, resolution=101)
    np.testing.assert_allclose(np.unique(geometry.mesh), indices)
