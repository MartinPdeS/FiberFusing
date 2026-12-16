#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import annotations
from typing import Union, Optional, List, Dict, Tuple
import plotly.graph_objects as go
import numpy as np
import logging
import copy
from numbers import Real
from enum import Enum
from FiberFusing.plottings import plotting, plot_polygon, POSITION

from FiberFusing.coordinate_system import CoordinateSystem
from FiberFusing.shapes.circle import Circle
from FiberFusing.structures import FiberLine, FiberRing
from FiberFusing.utils import union_geometries, NameSpace
from FiberFusing.helper import OverlayStructureBaseClass


class StructureType(Enum):
    CIRCULAR = "circular"
    LINEAR = "linear"

class Profile(OverlayStructureBaseClass):
    """
    Base class for managing the fusion of optical fiber structures, allowing customization of fiber properties
    and spatial configuration. This class facilitates the dynamic assembly of fiber optics structures and automates
    the overlay of these structures on a given mesh.

    Parameters
    ----------
    tolerance_factor : float, optional
        Optimizer position tolerance as a fraction of core spacing. None uses the
        structure default (1e-10).
    scale_down_position : float, optional
        Scaling factor to adjust the overall size of the assembly. Default is 1.
    """

    def __init__(self, tolerance_factor: Optional[float] = None, scale_down_position: Optional[float] = 1):
        """
        Initialize the fiber and core lists and other structures immediately after the dataclass fields
        have been populated.
        """
        self.tolerance_factor = tolerance_factor

        self.scale_down_position = scale_down_position

        self._initialize_parameters()

    def _initialize_parameters(self) -> None:
        self.fiber_list = []
        self.core_list = []
        self._clad_structure = None
        self.structure_list = []
        self.removed_section_list = []
        self.added_section_list = []
        self._assemblies = []

    def randomize_core_positions(self, random_factor: float = 0, *, seed: int | None = None, rng: np.random.Generator | None = None) -> "Profile":
        """Perturb nominal cores without modifying them.

        Parameters
        ----------
        random_factor : float
            Maximum absolute displacement per coordinate, in the geometry units.
        seed : int, optional
            Seed for a new NumPy generator. Mutually exclusive with ``rng``.
        rng : numpy.random.Generator, optional
            Generator to use for independent uniform shifts in [-factor, factor].

        Returns
        -------
        Profile
            This profile. A zero factor leaves existing shifted cores unchanged.
        """
        if not isinstance(random_factor, Real) or not np.isfinite(random_factor) or random_factor < 0:
            raise ValueError("random_factor must be finite and nonnegative.")
        if seed is not None and rng is not None:
            raise ValueError("Pass either seed or rng, not both.")
        if rng is not None and not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be a NumPy Generator.")
        generator = np.random.default_rng(seed) if rng is None else rng
        if random_factor == 0:
            return self
        for fiber in self.fiber_list:
            fiber.shifted_core = fiber.core.translate(generator.uniform(-random_factor, random_factor, 2))
        return self

    @property
    def fusion_degree(self) -> float:
        return self._fusion_degree

    @fusion_degree.setter
    def fusion_degree(self, value: float | str) -> None:
        if isinstance(value, str) and value.lower() == 'auto':
            value = 0.8
        if not isinstance(value, Real) or not np.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("fusion_degree must be finite and within [0, 1], or 'auto'.")
        fusion_range = getattr(self, 'fusion_range', (0, 1))
        parametrized = None if fusion_range is None else fusion_range[0] * (1 - value) + value * fusion_range[-1]
        self._fusion_degree = value
        self.parametrized_fusion_degree = parametrized

        self._initialize_parameters()

    @property
    def clad_structure(self):
        """
        Get the clad structure, computing it if necessary.

        Returns
        -------
        Polygon
            The union of all structures in the assembly.
        """
        if self._clad_structure is None:
            self._clad_structure = union_geometries(*self.structure_list)
        return self._clad_structure

    @property
    def refractive_index_list(self) -> list[float]:
        """Return the dimensionless index of the fused cladding as a one-item list."""
        return [self.refractive_index]

    @property
    def structure_dictionary(self) -> Dict[str, Dict[str, object]]:
        """
        Get a dictionary representation of the structure.

        Returns
        -------
        dict
            A dictionary with the structure's name, refractive_index, and polygon.
        """
        return {'name': {'refractive_index': self.refractive_index, 'polygon': self.clad_structure}}

    def overlay_structures_on_mesh(self, mesh: np.ndarray, coordinate_system: CoordinateSystem) -> np.ndarray:
        """
        Apply the current fiber structure configuration onto a provided mesh.

        Parameters
        ----------
        mesh : np.ndarray
            The mesh on which to overlay the structure.
        coordinate_system : CoordinateSystem
            The coordinate system to use for the overlay.

        Returns
        -------
        np.ndarray
            The mesh with fiber structures overlaid.
        """
        structure_list = [NameSpace(refractive_index=self.refractive_index, polygon=self.clad_structure)]
        return self._overlay_structure_on_mesh_(
            structure_list=structure_list, mesh=mesh, coordinate_system=coordinate_system
        )

    def get_structure_max_min_boundaries(self) -> Tuple[float, float, float, float]:
        """
        Get the maximum and minimum boundaries of the clad structure.

        Returns
        -------
        tuple
            The bounding box of the clad structure.
        """
        return self.clad_structure.bounds

    def add_single_fiber(self, fiber_radius: float, position: Tuple[float, float] = (0, 0)) -> "Profile":
        """
        Add a single fiber to the structure at the specified position.

        Parameters
        ----------
        fiber_radius : float
            The radius of the fiber.
        position : tuple, optional
            The x, y coordinates for the fiber. Defaults to (0, 0).

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        fiber = Circle(radius=fiber_radius, position=position)
        fiber.shifted_core = fiber.center

        self.structure_list.append(fiber)
        self.fiber_list.append(fiber)
        self._clad_structure = None

        return self

    def add_center_fiber(self, fiber_radius: float) -> "Profile":
        """
        Add a single fiber at the center of the structure.

        Parameters
        ----------
        fiber_radius : float
            The radius of the fiber.

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        return self.add_single_fiber(fiber_radius=fiber_radius, position=(0, 0))

    def add_center_structure(self, fiber_radius: float) -> "Profile":
        """
        Add a single structure of a given radius at the center of the structure.

        Parameters
        ----------
        fiber_radius : float
            The fiber radius.

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        return self.add_single_fiber(fiber_radius=fiber_radius, position=(0, 0))

    def _add_structure_to_instance_(
        self,
        structure: Union[FiberRing, FiberLine],
        fusion_degree: float | None = None,
        scale_position: float = 1.0,
        position_shift: List[float] = [0, 0]
    ) -> "Profile":
        """
        Internal method to add a fiber structure to the instance.

        Parameters
        ----------
        structure : Union[FiberRing, FiberLine]
            The fiber structure to add.
        fusion_degree : float | None, optional
            The degree of fusion. Default is None which means no fusion is applied.
        scale_position : float, optional
            Factor to scale the position. Default is 1.0.
        position_shift : list of float, optional
            Shift vector for the position. Default is [0, 0].

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        if fusion_degree is not None:
            structure.set_fusion_degree(fusion_degree=fusion_degree)

        structure.scale_position(factor=scale_position)
        structure.shift_position(shift=position_shift)
        structure.initialize_cores()

        if fusion_degree is not None:
            structure.init_connected_fibers()
            structure.compute_optimal_structure()
            self.removed_section_list.append(structure.removed_section)
            self.added_section_list.append(structure.added_section)
            self.structure_list.append(structure.fused_structure)
        else:
            self.structure_list.append(structure.unfused_structure)

        self.fiber_list.extend(structure.fiber_list)
        self._assemblies.append((len(self.structure_list) - 1, structure, fusion_degree is not None))
        self._clad_structure = None
        return self

    def add_structure(
        self,
        structure_type: StructureType,
        number_of_fibers: int,
        fiber_radius: float,
        fusion_degree: float = 0.0,
        scale_position: float = 1.0,
        position_shift: List[float] = [0, 0],
        angle_shift: float = 0.0
    ) -> "Profile":
        """
        Add a predefined structure of fibers, such as a ring or line, with customizable properties and spatial configuration.

        Parameters
        ----------
        structure_type : StructureType
            Use StructureType.CIRCULAR for a ring or StructureType.LINEAR for a line.
        number_of_fibers : int
            Number of fibers in the structure.
        fiber_radius : float
            Radius of each fiber in the structure.
        fusion_degree : float, optional
            The degree of fusion for this structure. Default is 0.0.
        scale_position : float, optional
            Factor to scale the position of each fiber. Default is 1.0.
        position_shift : list of float, optional
            A 2D vector [x, y] to shift the entire structure. Default is [0, 0].
        angle_shift : float, optional
            Counterclockwise rotation of the arrangement in degrees. Default is 0.0.

        Returns
        -------
        Profile
            The updated Profile instance.
        """

        if not isinstance(number_of_fibers, int) or isinstance(number_of_fibers, bool) or number_of_fibers < 1:
            raise ValueError("number_of_fibers must be a positive integer.")
        if not np.isfinite(fiber_radius) or fiber_radius <= 0:
            raise ValueError("fiber_radius must be finite and positive.")
        if fusion_degree is not None and (not isinstance(fusion_degree, Real) or not np.isfinite(fusion_degree) or not 0 <= fusion_degree <= 1):
            raise ValueError("fusion_degree must be finite and within [0, 1].")
        if not np.isfinite(scale_position) or scale_position <= 0:
            raise ValueError("scale_position must be finite and positive.")
        if np.shape(position_shift) != (2,) or not np.all(np.isfinite(position_shift)) or not np.isfinite(angle_shift):
            raise ValueError("Positions and angles must be finite.")
        options = {} if self.tolerance_factor is None else {"tolerance_factor": self.tolerance_factor}
        match structure_type:
            case StructureType.CIRCULAR:
                structure = FiberRing(number_of_fibers, fiber_radius, angle_shift=angle_shift, **options)
            case StructureType.LINEAR:
                structure = FiberLine(number_of_fibers, fiber_radius, rotation_angle=angle_shift, **options)
            case _:
                raise ValueError(f"Unsupported structure type: {structure_type}. Use 'circular' or 'linear'.")

        return self._add_structure_to_instance_(
            structure=structure,
            fusion_degree=fusion_degree,
            scale_position=scale_position,
            position_shift=position_shift
        )

    def add_custom_fiber(self, *fibers) -> None:
        """
        Add custom-defined fibers to the structure.

        Parameters
        ----------
        fibers : variable
            Custom fiber objects to be added.
        """
        if any(not isinstance(fiber, Circle) for fiber in fibers):
            raise TypeError("Custom fibers must be Circle instances.")
        for fiber in fibers:
            if not hasattr(fiber, 'shifted_core'):
                fiber.shifted_core = fiber.core.copy()
        self.fiber_list.extend(fibers)
        self.structure_list.extend(fibers)
        self._clad_structure = None

    @property
    def cores(self) -> List:
        """Return the shifted core points in fiber assembly order."""
        return [fiber.shifted_core for fiber in self.fiber_list]

    def get_core_positions(self) -> List[Tuple[float, float]]:
        """
        Get a list of core positions for all fibers in the structure.

        Returns
        -------
        list of tuple
            A list of core positions.
        """
        return [fiber.core for fiber in self.fiber_list]

    def get_rasterized_mesh(self, coordinate_system: CoordinateSystem) -> np.ndarray:
        """
        Generate a rasterized mesh of the structure.

        Parameters
        ----------
        coordinate_system : CoordinateSystem
            The coordinate system to use.

        Returns
        -------
        numpy.ndarray
            The rasterized mesh.
        """
        return self.clad_structure.get_rasterized_mesh(coordinate_system=coordinate_system)

    def rotate(self, angle: float) -> "Profile":
        """
        Rotate the entire structure, including fiber cores.

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        if not np.isfinite(angle):
            raise ValueError("angle must be finite.")
        return self._transform('rotate', angle)

    def _transform(self, method, value):
        objects = self.fiber_list + self.structure_list + self.removed_section_list + self.added_section_list
        objects += [point for fiber in self.fiber_list for point in (fiber.core, fiber.shifted_core)]
        seen = set()
        for element in objects:
            if id(element) not in seen:
                getattr(element, method)(value, in_place=True)
                seen.add(id(element))
        self._clad_structure = None
        return self

    def translate(self, shift: Tuple[float, float]) -> "Profile":
        """Translate the geometry and cores by a finite two-coordinate shift."""
        if np.shape(shift) != (2,) or not np.all(np.isfinite(shift)):
            raise ValueError("shift must contain two finite coordinates.")
        return self._transform('translate', shift)

    def scale_position(self, factor: float) -> "Profile":
        """
        Scale fiber positions while keeping radii fixed and recomputing fusion.

        Fused cores are reoptimized, resetting randomized offsets. The profile
        remains unchanged if recomputation fails.

        Parameters
        ----------
        factor : float
            Scaling factor for the positions.

        Returns
        -------
        Profile
            The updated Profile instance.
        """
        if not np.isfinite(factor) or factor <= 0:
            raise ValueError("factor must be finite and positive.")
        candidate = copy.deepcopy(self)
        for fiber in candidate.fiber_list:
            shift = ((factor - 1) * fiber.center.x, (factor - 1) * fiber.center.y)
            fiber.scale_position(factor=factor)
            fiber.shifted_core.translate(shift, in_place=True)
        candidate.removed_section_list = []
        candidate.added_section_list = []
        for index, structure, fused in candidate._assemblies:
            if fused:
                structure.initialize_cores()
                structure.init_connected_fibers()
                structure.compute_optimal_structure()
                candidate.structure_list[index] = structure.fused_structure
                candidate.removed_section_list.append(structure.removed_section)
                candidate.added_section_list.append(structure.added_section)
            else:
                candidate.structure_list[index] = structure.unfused_structure
        candidate._clad_structure = None
        self.__dict__.update(candidate.__dict__)
        return self

    @property
    def fusion_diagnostics(self) -> tuple[dict[str, float], ...]:
        """Return per-fused-assembly absolute and relative polygon-area residuals.

        Absolute residuals use squared geometry units; relative residuals divide
        by the sum of the original fiber polygon areas. Values describe the last
        successful optimization, not analytical-circle discretization error.
        """
        return tuple(
            {'area_residual': structure.area_residual,
             'relative_area_residual': structure.relative_area_residual}
            for _, structure, fused in self._assemblies if fused
        )

    @property
    def removed_section(self) -> object:
        return union_geometries(*self.removed_section_list)

    @property
    def added_section(self) -> object:
        return union_geometries(*self.added_section_list)

    @plotting()
    def plot(self, show_structure=True, show_centers=False, show_cores=True, show_added=True,
             show_fibers=False, show_removed=True):
        """Return a Plotly view of the profile in micrometers.

        Parameters
        ----------
        show_structure, show_fibers : bool
            Display the fused cladding and original fiber outlines.
        show_cores, show_centers : bool
            Mark shifted core positions and disk centers.
        show_added, show_removed : bool
            Show the sections added and removed during fusion.
        """
        figure = go.Figure()
        if show_structure:
            plot_polygon(figure=figure, polygon=self.clad_structure._shapely_object, label="Cladding")
        if show_fibers:
            for number, fiber in enumerate(self.fiber_list):
                plot_polygon(figure=figure, polygon=fiber._shapely_object, label="Input fibers",
                             facecolor="rgba(0,0,0,0)", legendgroup="inputs", showlegend=number == 0)
        if show_added and self.added_section_list:
            plot_polygon(figure=figure, polygon=self.added_section._shapely_object, label="Added", facecolor="#0eac85")
        if show_removed and self.removed_section_list:
            plot_polygon(figure=figure, polygon=self.removed_section._shapely_object, label="Removed", facecolor="#d64155")
        for enabled, points, name, symbol, color in (
            (show_cores, self.cores, "Core", "x", "#e6751f"),
            (show_centers, [fiber.center for fiber in self.fiber_list], "Center", "circle-open", "#136089"),
        ):
            if enabled:
                figure.add_scatter(x=[point.x * 1e6 for point in points], y=[point.y * 1e6 for point in points],
                                   mode="markers", marker=dict(symbol=symbol, size=10, color=color), name=name,
                                   hovertemplate=name + " %{pointNumber}<br>" + POSITION + "<extra></extra>")
        return figure
