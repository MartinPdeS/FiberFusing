"""Planar sampling on uniformly spaced cell centres in metres."""
from dataclasses import dataclass
import numpy as np
import shapely
from FiberFusing.plottings import plotting, index_map
from FiberFusing.coordinate_system import CoordinateSystem


def mask(*, shape, x, y, ellipse=None):
    """Return a boolean (ny, nx) interior mask for a polygon or (cx, cy, rx, ry) in metres."""
    result = np.zeros((y.size, x.size), dtype=bool)
    if shape.is_empty:
        return result
    left, bottom, right, top = shape.bounds
    columns = slice(*np.searchsorted(x, [left, right]))
    rows = slice(*np.searchsorted(y, [bottom, top]))
    horizontal = x[None, columns]
    vertical = y[rows, None]
    if ellipse is None:
        shapely.prepare(shape)
        result[rows, columns] = shapely.contains_xy(shape, horizontal, vertical)
    else:
        cx, cy, rx, ry = ellipse
        result[rows, columns] = ((horizontal - cx) / rx)**2 + ((vertical - cy) / ry)**2 < 1
    return result


@dataclass(frozen=True, kw_only=True)
class CrossSection:
    """Scalar dielectric mesh with coordinates in metres and region fractions (regions, ny, nx).

    Region zero is the background. Mixed cells use arithmetic averaging of
    relative permittivity. Vector interface conditions require a solver-specific rule.
    """

    coordinate_system: CoordinateSystem
    material_fractions: np.ndarray
    indices: np.ndarray
    names: tuple[str, ...]

    @property
    def material_ids(self):
        """Return dominant region indices of shape (ny, nx), resolving ties by first occurrence."""
        return self.material_fractions.argmax(axis=0)

    @property
    def permittivity(self):
        """Return dimensionless relative permittivity of shape (ny, nx)."""
        return np.einsum("i,ijk->jk", self.indices**2, self.material_fractions)

    @property
    def refractive_index(self):
        """Return the scalar refractive index of shape (ny, nx)."""
        return np.sqrt(self.permittivity)

    @property
    def mesh(self):
        """Expose the index grid for SuPyMode."""
        return self.refractive_index

    @plotting()
    def plot(self, *, region=None, gamma=1):
        """Return a heatmap with physical coordinates, index and coverage on hover.

        Parameters
        ----------
        region : str or int, optional
            Select coverage by region name or index. By default display the index
            and report the dominant region and its coverage.
        gamma : float
            Positive color exponent. Values and hover text remain unscaled.
        """
        return index_map(grid=self.coordinate_system, values=self.mesh, gamma=gamma, region=region,
                         fractions=self.material_fractions, names=self.names)

def sample(*, regions, grid, method, samples):
    """Sample ordered polygons in metres and return fractions (background + regions, ny, nx).

    Later regions replace earlier ones. Conservative integration clips boundary
    cells against the actual polygon, including holes and disconnected parts.
    """
    if method not in ("binary", "supersampling", "conservative"):
        raise ValueError("Unknown sampling method")
    if type(samples) is not int or samples < 1:
        raise ValueError("samples must be a positive integer")
    x, y = grid.x_vector, grid.y_vector
    fractions = np.zeros((len(regions) + 1, y.size, x.size))
    remaining = np.ones(grid.shape)
    covered = shapely.Polygon()
    count = samples if method == "supersampling" else 1
    offsets = (np.arange(count) + 0.5) / count - 0.5
    active = range(len(regions), 0, -1)
    if len(regions) > 16:
        tree = shapely.STRtree([shape for shape, _ in regions])
        bounds = shapely.box(x[0]-grid.dx, y[0]-grid.dy, x[-1]+grid.dx, y[-1]+grid.dy)
        active = sorted(tree.query(bounds)+1, reverse=True)
    for vertical in offsets:
        for horizontal in offsets:
            remaining.fill(1)
            for index in active:
                shape, ellipse = regions[index - 1]
                if method == "conservative":
                    visible = shape.difference(covered)
                    covered = covered.union(shape)
                    values = mask(shape=visible, x=x, y=y).astype(float)
                    if not visible.is_empty:
                        # Only cells within a half diagonal of an edge can be mixed.
                        border = visible.boundary.buffer(np.hypot(grid.dx, grid.dy) * 0.51)
                        rows, columns = np.nonzero(mask(shape=border, x=x, y=y))
                        cells = shapely.box(x[columns] - grid.dx/2, y[rows] - grid.dy/2,
                                            x[columns] + grid.dx/2, y[rows] + grid.dy/2)
                        values[rows, columns] = shapely.area(shapely.intersection(cells, visible)) / (grid.dx * grid.dy)
                else:
                    values = mask(shape=shape, x=x + horizontal * grid.dx, y=y + vertical * grid.dy, ellipse=ellipse)
                assigned = np.minimum(values, remaining)
                fractions[index] += assigned / count**2
                remaining -= assigned
            fractions[0] += remaining / count**2
    fractions.setflags(write=False)
    return fractions
