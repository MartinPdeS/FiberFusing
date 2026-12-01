"""Public material queries and spatial sampling conventions."""

import numpy as np
import pytest
from FiberFusing import BackGround, Geometry, GradedIndex
from FiberFusing.fiber import GenericFiber
from FiberFusing.profile import Profile


@pytest.mark.parametrize("background", [1.0, 1.6])
def test_catalog_material_indices(background):
    """The maximum includes the medium while the minimum describes the fiber."""
    profile = Profile().add_single_fiber(fiber_radius=62.5e-6)
    profile.refractive_index = 1.4444
    geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", background_index=background)
    core_index = np.hypot(1.4444, 0.14)
    np.testing.assert_allclose(geometry.get_index_range(), [background, 1.4444, core_index])
    assert geometry.refractive_index_minimum == 1.4444
    assert geometry.refractive_index_maximum == pytest.approx(max(background, core_index))


@pytest.mark.parametrize("inside,outside", [(1.48, 1.44), (1.42, 1.46)])
def test_graded_endpoints_before_rasterization(inside, outside):
    """Both endpoint orders and repeated material indices survive collection."""
    fiber = GenericFiber()
    fiber.create_and_add_new_structure(name="cladding", radius=50e-6, refractive_index=1.44)
    fiber.create_and_add_new_structure(name="core", radius=5e-6, refractive_index=GradedIndex(inside, outside))
    geometry = Geometry()
    geometry.add_structure(BackGround(refractive_index=1.44), fiber)
    assert geometry.get_index_range() == [1.44, 1.44, inside, outside]
    assert geometry.refractive_index_minimum == min(1.44, inside, outside)
    assert geometry.refractive_index_maximum == max(1.44, inside, outside)


def test_offset_core_on_asymmetric_domain():
    """A horizontal cut through an offset core distinguishes rows from columns."""
    profile = Profile().add_single_fiber(fiber_radius=62.5e-6, position=(8e-6, -6e-6))
    profile.refractive_index = 1.4444
    geometry = Geometry.from_profile(
        profile=profile, fiber_name="SMF28", resolution=41,
        x_bounds=(-40e-6, 40e-6), y_bounds=(-20e-6, 20e-6),
    )
    grid = geometry.coordinate_system
    np.testing.assert_allclose([grid.x_vector[24], grid.y_vector[14]], [8e-6, -6e-6], atol=1e-18)
    expected = np.full(41, 1.4444)
    expected[22:27] = np.hypot(1.4444, 0.14)
    np.testing.assert_allclose(geometry.mesh[14, :], expected)
    assert geometry.mesh[24, 14] == 1.4444


def test_mesh_requires_coordinate_system():
    """An uninitialized geometry identifies the public initialization method."""
    with pytest.raises(AttributeError, match="Call initialize"):
        Geometry().generate_mesh()
