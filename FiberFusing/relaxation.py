"""Experimental planar interface evolution. All input lengths are in metres."""
import numpy as np
import shapely
from shapely import affinity


def relax(*, shape, model, steps, tension, viscosity, duration):
    """Evolve a connected polygon under surface tension at constant glass area.

    Parameters
    ----------
    shape : shapely.Polygon
        Initial glass domain with optional cavities. Topology stays fixed.
    model : str
        Surface perimeter descent or equal-viscosity planar Stokes flow.
    steps : int
        Maximum steps for descent or fixed time steps for flow.
    tension, viscosity, duration : float
        Surface tension (N/m), dynamic viscosity (Pa s), elapsed time (s).

    Returns
    -------
    shapely.Polygon
        Area-corrected boundary. No axial flow, thermal gradients or gas pressure.
    """
    if shape.geom_type != "Polygon" or not shape.is_valid:
        raise ValueError("Relaxation requires one connected valid cladding")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be positive")
    if model not in ("surface_energy", "viscous"):
        raise ValueError("Unknown relaxation model")
    if not all(np.isfinite(value) and value > 0 for value in (tension, viscosity, duration)):
        raise ValueError("Use positive finite tension, viscosity and duration")
    scale = np.sqrt(shape.area / np.pi)
    rings = [shape.exterior, *shape.interiors]
    if len(rings) > 24:
        raise ValueError("Dense interface solver supports at most 24 boundary rings")
    points = [shapely.get_coordinates(shapely.line_interpolate_point(
        ring, np.linspace(0, 1, 256 if i == 0 else 48, endpoint=False), normalized=True))
        for i, ring in enumerate(rings)]
    # Compare energies on the same panel grid to exclude remeshing error.
    current = shapely.Polygon(points[0], points[1:])
    if not current.is_valid:
        raise ValueError("Panel discretization cannot resolve this interface")
    normalization = np.sqrt(shape.area / current.area)
    current = affinity.scale(current, xfact=normalization, yfact=normalization, origin="centroid")
    points = [np.asarray(ring.coords)[:-1] for ring in [current.exterior, *current.interiors]]
    for _ in range(steps):
        forces = []
        for ring in points:
            edges = np.roll(ring, -1, axis=0) - ring
            tangent = edges / np.linalg.norm(edges, axis=1)[:, None]
            forces.append(tangent - np.roll(tangent, 1, axis=0))
        if model == "viscous":
            # 2D Stokes single layer with equal inner and outer viscosity.
            # Integrate the logarithmic self term over one local panel.
            nodes = np.vstack(points)
            force = np.vstack(forces)
            delta = nodes[:, None, :] - nodes[None, :, :]
            distance = np.linalg.norm(delta, axis=2)
            panels = np.vstack([np.roll(ring, -1, axis=0) - ring for ring in points])
            np.fill_diagonal(distance, np.linalg.norm(panels, axis=1) / (2 * np.e))
            direction = delta / distance[:, :, None]
            diagonal = np.arange(len(nodes))
            direction[diagonal, diagonal] = panels / np.linalg.norm(panels, axis=1)[:, None]
            velocity = -np.log(distance / scale) @ force
            velocity += np.einsum("ijk,ijl,jl->ik", direction, direction, force)
            shifts = np.split(velocity * tension * duration / (4 * np.pi * viscosity * steps),
                              np.cumsum([len(ring) for ring in points[:-1]]))
        else:
            shifts = [force * 0.2 * ring.length / len(force) for ring, force in zip(rings, forces)]
        updated = [ring + shift for ring, shift in zip(points, shifts)]
        candidate = shapely.Polygon(updated[0], updated[1:])
        if not candidate.is_valid or candidate.area <= 0:
            raise ValueError("Invalid interface. Reduce duration or increase time resolution")
        factor = np.sqrt(shape.area / candidate.area)
        candidate = affinity.scale(candidate, xfact=factor, yfact=factor, origin="centroid")
        if candidate.length > current.length * (1 + 1e-10):
            if model == "viscous":
                raise ValueError("Perimeter increased. Increase steps or reduce duration")
            break
        current = candidate
        points = [np.asarray(ring.coords)[:-1] for ring in [current.exterior, *current.interiors]]
    return current
