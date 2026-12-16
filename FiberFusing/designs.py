"""Parameterized transverse designs using explicit SI polygons."""

from math import cos, sin, pi
import numpy as np
import shapely
from FiberFusing.materials import Fiber, Material, metres


def disk(*, radius, x=0.0, y=0.0):
    """Return a positive-radius circular domain in metres."""
    radius = metres(radius)
    if radius <= 0:
        raise ValueError("Radius must be positive.")
    return shapely.Point(metres(x), metres(y)).buffer(radius, quad_segs=128)


class Designs:
    """Construct explicit glass domains with optional cores and scalar inclusions."""

    @classmethod
    def from_polygon(cls, *, polygon, fiber=None, centers=(), cladding=Material.fused_silica, inserts=()):
        """Build from a valid Shapely polygon or multipolygon in metres.

        Parameters
        ----------
        polygon : Polygon or MultiPolygon
            Glass boundary including air holes.
        fiber : Fiber, optional
            Template for concentric inner layers at each center.
        centers : sequence of pairs
            Core centers in metres. Defaults to the origin.
        cladding : material
            Outer index when no template is supplied.
        inserts : sequence
            Triples of name, polygon in metres and scalar material.

        Returns
        -------
        FiberBundle
            Explicit boundary with fixed base positions.
        """
        if polygon.geom_type not in ("Polygon", "MultiPolygon") or not polygon.is_valid or polygon.is_empty:
            raise ValueError("A valid nonempty glass polygon is required.")
        positions = tuple(centers) or ((0.0, 0.0),)
        if fiber is None:
            fiber = Fiber(name="glass", layers=(("glass", np.sqrt(polygon.area / pi), 0),), cladding=cladding)
        bundle = cls(fibers=(fiber,) * len(positions), positions=positions, boundary=polygon, inserts=tuple(inserts))
        _ = bundle.regions
        return bundle

    @classmethod
    def multicore(cls, *, fiber, centers, radius):
        """Place independent cores inside a circular jacket of radius in metres."""
        return cls.from_polygon(polygon=disk(radius=radius), fiber=fiber, centers=centers)

    @classmethod
    def polished(cls, *, fiber, depth):
        """Remove a flat cap of depth in metres from the positive x edge."""
        radius = fiber.layers[0][1]
        depth = metres(depth)
        if not 0 < depth < 2 * radius:
            raise ValueError("Polishing depth must lie inside the fiber diameter.")
        shape = disk(radius=radius).intersection(shapely.box(-radius, -radius, radius - depth, radius))
        return cls.from_polygon(polygon=shape, fiber=fiber)

    @classmethod
    def panda(cls, *, fiber, rod_radius, offset, rod_index):
        """Place two stress rods at ±offset in metres, with scalar optical indices only."""
        rods = tuple(
            (f"rod {sign:+d}", disk(radius=rod_radius, x=sign * metres(offset)), rod_index) for sign in (-1, 1)
        )
        return cls.from_polygon(polygon=disk(radius=fiber.layers[0][1]), fiber=fiber, inserts=rods)

    @classmethod
    def photonic_crystal(cls, *, radius, pitch, hole_radius, rings, core_radius=0.0, fiber=None):
        """Cut a triangular lattice of holes around a solid or hollow central defect, in metres."""
        pitch, hole, core, radius = map(metres, (pitch, hole_radius, core_radius, radius))
        if (
            type(rings) is not int
            or rings < 1
            or not 0 < 2 * hole < pitch
            or rings * pitch + hole >= radius
            or core < 0
            or core + hole >= pitch
        ):
            raise ValueError("Lattice holes must fit inside the jacket and remain disjoint.")
        holes = [disk(radius=core)] if core else []
        for i in range(-rings, rings + 1):
            for j in range(-rings, rings + 1):
                if 0 < max(abs(i), abs(j), abs(i + j)) <= rings:
                    holes.append(disk(radius=hole, x=(i + j / 2) * pitch, y=j * pitch * np.sqrt(3) / 2))
        return cls.from_polygon(polygon=disk(radius=radius).difference(shapely.union_all(holes)), fiber=fiber)

    @classmethod
    def antiresonant(cls, *, radius, jacket, tube_radius, wall, count=6, nested_radius=None):
        """Arrange thin glass tubes inside a hollow jacket, optionally with nested capillaries.

        All radii and wall thicknesses are in metres. Walls overlap by one
        quarter of their thickness at the attachments. This is geometry only.
        """
        radius, jacket, tube, wall = map(metres, (radius, jacket, tube_radius, wall))
        orbit = radius - jacket - tube + wall / 4
        if (
            type(count) is not int
            or count < 3
            or not 0 < wall < tube
            or jacket <= wall / 4
            or orbit * sin(pi / count) <= tube
        ):
            raise ValueError("Check jacket and tube dimensions for overlapping tubes.")
        if nested_radius is not None and not wall < metres(nested_radius) < tube - wall:
            raise ValueError("Nested tube must fit inside its parent.")
        parts = [disk(radius=radius).difference(disk(radius=radius - jacket))]
        for angle in np.arange(count) * 2 * pi / count:
            for size, center in [(tube, orbit)] + (
                []
                if nested_radius is None
                else [(metres(nested_radius), orbit + tube - wall * 0.75 - metres(nested_radius))]
            ):
                x, y = center * cos(angle), center * sin(angle)
                parts.append(disk(radius=size, x=x, y=y).difference(disk(radius=size - wall, x=x, y=y)))
        return cls.from_polygon(polygon=shapely.union_all(parts))
