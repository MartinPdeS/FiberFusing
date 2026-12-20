"""Continuous fused layouts and wavelength-independent geometry sampling."""
from dataclasses import dataclass, replace
from functools import cached_property, lru_cache
from concurrent.futures import ThreadPoolExecutor
from math import cos, sin, pi
import numpy as np
import shapely
import plotly.graph_objects as go
from shapely import affinity
from scipy.ndimage import gaussian_filter
from FiberFusing.coordinate_system import CoordinateSystem
from FiberFusing.materials import Fiber, Material, metres, index_at, scalar
from FiberFusing.plottings import plotting, plot_polygon, GLASS, CORE
from FiberFusing.profile import Profile, StructureType
from FiberFusing.relaxation import relax
from FiberFusing.designs import Designs
from FiberFusing.sampling import CrossSection, sample


@dataclass(frozen=True, kw_only=True)
class MaterialRegion:
    """One lossless material in the ordered cross section.

    Parameters
    ----------
    name : str
        Region identifier.
    index : float
        Dimensionless refractive index at the requested wavelength.
    polygon : shapely.Geometry or None
        Boundary and interior in metres. None denotes the unbounded background.
    ellipse : tuple or None
        Analytical centre and semiaxes (x, y, rx, ry) in metres when available.
    """

    name: str
    index: float
    polygon: shapely.Geometry | None
    ellipse: tuple | None


@dataclass(frozen=True, kw_only=True)
class FiberBundle(Designs):
    """An assembly of concentric fibers in a common cladding.

    Parameters
    ----------
    fibers : tuple of Fiber
        Fibers in position order with the same outer material.
    positions : tuple of pairs, optional
        Custom unfused centers in metres. Custom and hexagonal layouts
        contract the pitch by up to 25% and restore area by isotropic dilation.
    fusion_degree : float
        Dimensionless value in [0, 1].
    bores : tuple of triples, optional
        Circular holes (x, y, radius) in metres before scaling and twist.
    collapse : float
        Prescribed fractional reduction of bore radius, from zero to one.
        Outer boundary and hole centers contract to conserve glass area.
    model : str
        Geometric, surface_energy or viscous. Relaxation keeps core centers fixed.
    steps, tension, viscosity, duration : scalar
        Relaxation steps, surface tension (N/m), viscosity (Pa s) and time (s).
        Defaults illustrate numerical behavior only.
    """

    fibers: tuple[Fiber, ...]
    positions: tuple = ()
    layout: str = "custom"
    fusion_degree: float = 0.0
    background: object = Material.air
    model: str = "geometric"
    steps: int = 20
    tension: float = 0.3
    viscosity: float = 1e6
    duration: float = 1.0
    scale: float = 1.0
    pitch_scale: float = 1.0
    core_scale: float = 1.0
    angle: float = 0.0
    ellipticity: float = 1.0
    diffusion: float = 0.0
    bores: tuple = ()
    boundary: object = None
    inserts: tuple = ()
    collapse: float = 0.0

    def __post_init__(self):
        """Freeze geometry inputs and check the material and domain contracts."""
        for key, unit in (("tension", "newton / meter"), ("viscosity", "pascal * second"), ("duration", "second"),
                          ("angle", "radian"), ("diffusion", "meter"), ("fusion_degree", "dimensionless"),
                          ("scale", "dimensionless"), ("pitch_scale", "dimensionless"), ("core_scale", "dimensionless"),
                          ("collapse", "dimensionless"), ("ellipticity", "dimensionless")):
            object.__setattr__(self, key, scalar(getattr(self, key), unit=unit))
        object.__setattr__(self, "fibers", tuple(self.fibers))
        object.__setattr__(self, "positions", tuple((metres(x), metres(y)) for x, y in self.positions))
        object.__setattr__(self, "bores", tuple((metres(x), metres(y), metres(radius)) for x, y, radius in self.bores))
        if not 0 <= self.collapse <= 1 or any(radius <= 0 for _, _, radius in self.bores):
            raise ValueError("Use positive bore radii and collapse in [0, 1]")
        object.__setattr__(self, "inserts", tuple(self.inserts))
        if self.boundary is not None and (self.fusion_degree or self.layout != "custom"):
            raise ValueError("Explicit cladding requires fixed positions and zero fusion.")
        if not self.fibers or not 0 <= self.fusion_degree <= 1:
            raise ValueError("Provide fibers and a fusion degree in [0, 1]")
        if self.layout not in ("custom", "circular", "linear") or self.model not in ("geometric", "surface_energy", "viscous"):
            raise ValueError("Unknown layout or fusion model")
        if self.layout == "custom" and len(self.positions) != len(self.fibers):
            raise ValueError("Supply one position per fiber")
        if any(fiber.cladding != self.fibers[0].cladding for fiber in self.fibers):
            raise ValueError("Fused cladding must have one common material")
        if not all(np.isfinite(value) and value > 0 for value in (self.scale, self.pitch_scale, self.core_scale, self.ellipticity)):
            raise ValueError("Scale factors must be positive and finite")
        if not np.isfinite(self.angle) or not np.isfinite(self.diffusion) or self.diffusion < 0:
            raise ValueError("Invalid rotation or diffusion")

    @classmethod
    def circular(cls, *, fiber, count, **options):
        """Return a regular ring of count identical fibers."""
        return cls(fibers=(fiber,) * count, layout="circular", **options)

    @classmethod
    def linear(cls, *, fiber, count, **options):
        """Return a linear array of count identical fibers."""
        return cls(fibers=(fiber,) * count, layout="linear", **options)

    @classmethod
    def hexagonal(cls, *, center, surrounding, rings, **options):
        """Return a hexagonal array with complete shells and a central fiber."""
        if type(rings) is not int or rings < 0:
            raise ValueError("rings must be a nonnegative integer")
        pitch = max(2 * surrounding.layers[0][1], center.layers[0][1] + surrounding.layers[0][1])
        positions = [(0., 0.)]
        for row in range(-rings, rings + 1):
            for column in range(-rings, rings + 1):
                if 0 < max(abs(row), abs(column), abs(row + column)) <= rings:
                    positions.append((pitch * (column + row / 2), pitch * row * np.sqrt(3) / 2))
        return cls(fibers=(center,) + (surrounding,) * (len(positions) - 1), positions=positions, **options)

    @cached_property
    def geometry(self):
        """Return the cladding polygon and ordered core centers in metres."""
        shape, centers = _base_layout(fibers=tuple(f.layers[0][1] for f in self.fibers), positions=self.positions,
                                      layout=self.layout, fusion_degree=self.fusion_degree, boundary=self.boundary)
        if self.bores:
            holes = [shapely.Point(x, y).buffer(radius, quad_segs=256) for x, y, radius in self.bores]
            for number, hole in enumerate(holes):
                if not shapely.contains_properly(shape, hole) or any(hole.intersects(other) for other in holes[:number]):
                    raise ValueError("Bores must be disjoint and inside the initial glass")
            factor = np.sqrt(1 - sum(hole.area for hole in holes) * (1 - (1 - self.collapse)**2) / shape.area)
            origin = np.array(shape.centroid.coords[0])
            shape = affinity.scale(shape, xfact=factor, yfact=factor, origin=tuple(origin))
            centers = origin + (centers - origin) * factor
            if self.collapse < 1:
                for (x, y, radius) in self.bores:
                    center = origin + (np.array([x, y]) - origin) * factor
                    shape = shape.difference(shapely.Point(center).buffer(radius * (1 - self.collapse), quad_segs=256))
        if self.model != "geometric":
            shape = relax(shape=shape, model=self.model, steps=self.steps, tension=self.tension,
                          viscosity=self.viscosity, duration=self.duration)
        shape = affinity.scale(shape, xfact=self.scale, yfact=self.scale, origin=(0, 0))
        shape = affinity.rotate(shape, self.angle, origin=(0, 0), use_radians=True)
        rotation = np.array([[cos(self.angle), sin(self.angle)], [-sin(self.angle), cos(self.angle)]])
        centers = centers @ rotation * self.pitch_scale
        centers.setflags(write=False)
        return shape, centers

    @cached_property
    def regions(self):
        """Return immutable ordered cladding and layer polygons, with optional analytical axes."""
        shape, centers = self.geometry
        regions = [(shape, None)]
        occupied = shapely.Polygon()
        for fiber, (x, y) in zip(self.fibers, centers):
            for number, (_, radius, _) in enumerate(fiber.layers[1:]):
                horizontal = radius * self.core_scale / np.sqrt(self.ellipticity)
                vertical = horizontal * self.ellipticity
                disk = shapely.Point(x, y).buffer(horizontal, quad_segs=256)
                disk = affinity.scale(disk, xfact=1, yfact=self.ellipticity, origin=(x, y))
                if number == 0:
                    if not shape.covers(disk) or occupied.intersection(disk).area > 0:
                        raise ValueError("Inner layers overlap or extend outside the glass")
                    occupied = occupied.union(disk)
                regions.append((disk, (x, y, horizontal, vertical)))
        for name, polygon, material in self.inserts:
            inclusion = affinity.rotate(affinity.scale(polygon, xfact=self.scale, yfact=self.scale, origin=(0, 0)),
                                        self.angle, origin=(0, 0), use_radians=True)
            if not shape.covers(inclusion) or occupied.intersection(inclusion).area > 0:
                raise ValueError("Inclusions must fit inside glass without overlap.")
            regions.append((inclusion, None))
            occupied = occupied.union(inclusion)
        return tuple(regions)

    def iter_tiles(self, *, grid, wavelength, rows=128, workers=1, method="binary", samples=4):
        """Yield row slices and sampled cross-sections with bounded working memory.

        Parameters
        ----------
        grid : CoordinateSystem
            Uniform physical grid in metres.
        wavelength : float or quantity
            Vacuum wavelength in metres.
        rows, workers : int
            Target rows per tile and number of concurrent tiles. A final single row joins the preceding tile.
        method, samples : str, int
            Sampling algorithm and subcells per axis.

        Yields
        ------
        tuple
            Row slice and CrossSection in increasing y order. Diffusion requires a full grid.
        """
        if self.diffusion or type(rows) is not int or rows < 2 or type(workers) is not int or workers < 1:
            raise ValueError("Use at least two rows, positive workers and no diffusion.")
        _ = self.regions
        y = grid.y_vector
        ranges = [slice(start, min(start+rows, grid.ny)) for start in range(0, grid.ny, rows)]
        if ranges[-1].stop-ranges[-1].start == 1:
            ranges[-2:] = [slice(ranges[-2].start, grid.ny)]

        def compute(interval):
            """Sample one tile with the exact input cell centers."""
            tile = CoordinateSystem(nx=grid.nx, ny=interval.stop-interval.start, x_min=grid.x_min, x_max=grid.x_max,
                                    y_min=float(y[interval.start]), y_max=float(y[interval.stop-1]+(0 if grid.endpoint else grid.dy)),
                                    endpoint=grid.endpoint)
            return interval, self.rasterize(wavelength=wavelength, grid=tile, method=method, samples=samples)

        with ThreadPoolExecutor(max_workers=workers) as pool:
            for start in range(0, len(ranges), workers):
                yield from pool.map(compute, ranges[start:start+workers])

    def rasterize(self, *, wavelength, resolution=350, padding=0., method="binary", samples=4, grid=None):
        """Return a lossless CrossSection sampled at a vacuum wavelength.

        Parameters
        ----------
        wavelength, padding : float or quantity
            Vacuum wavelength and extra margin per side, in metres.
        resolution : int
            Number of cells per axis.
        method : str
            Binary, supersampling or conservative (lowercase).
        samples : int
            Subcells per axis for supersampling.
        grid : CoordinateSystem, optional
            Explicit cell centers in metres overriding resolution and padding.
        """
        wave = metres(wavelength)
        margin = metres(padding)
        if margin < 0 or wave <= 0 or type(resolution) is not int or resolution < 2:
            raise ValueError("Invalid wavelength, padding or resolution")
        if grid is None:
            left, bottom, right, top = self.geometry[0].bounds
            half = max(right - left, top - bottom) / 2 + margin
            cx, cy = (left + right) / 2, (bottom + top) / 2
            grid = CoordinateSystem(nx=resolution, ny=resolution, x_min=cx-half, x_max=cx+half,
                                    y_min=cy-half, y_max=cy+half)
        key = (grid.nx, grid.ny, grid.x_min, grid.x_max, grid.y_min, grid.y_max, grid.endpoint, method, samples)
        cache = getattr(self, "_last_sample", None)
        if cache is None or cache[0] != key:
            fractions = sample(regions=self.regions, grid=grid, method=method, samples=samples)
            if self.diffusion:
                # Diffuse dopant only inside the glass with normalized Gaussian weighting.
                glass = 1 - fractions[0]
                sigma = (self.diffusion / grid.dy, self.diffusion / grid.dx)
                weight = gaussian_filter(glass, sigma=sigma, mode="constant")
                layers = gaussian_filter(fractions[1:], sigma=(0, *sigma), mode="constant")
                layers *= np.divide(glass, weight, out=np.zeros_like(glass), where=weight > 0)
                fractions = np.concatenate((fractions[:1], layers))
                fractions.setflags(write=False)
            object.__setattr__(self, "_last_sample", (key, fractions))
        else:
            fractions = cache[1]
        materials = self.material_regions(wavelength=wave)
        return CrossSection(coordinate_system=grid, indices=np.array([region.index for region in materials]),
                            names=tuple(region.name for region in materials), material_fractions=fractions)

    def material_regions(self, *, wavelength):
        """Evaluate the undiffused material stack without sampling a grid.

        Parameters
        ----------
        wavelength : float or quantity
            Vacuum wavelength in metres.

        Returns
        -------
        tuple of MaterialRegion
            Background first, then cladding, fiber layers and inserts.
            Later regions override earlier ones. Diffusion is applied only
            during rasterization.
        """
        wave = metres(wavelength)
        if wave <= 0:
            raise ValueError("Wavelength must be positive.")
        indices = [index_at(material=self.background, wavelength=wave)]
        names = ["background", "cladding"]
        for number, fiber in enumerate(self.fibers):
            values = fiber.indices(wavelength=wave)
            indices.extend(values if number == 0 else values[1:])
            names.extend(f"{number}:{name}" for name, _, _ in fiber.layers[1:])
        for name, polygon, material in self.inserts:
            names.append(name)
            indices.append(index_at(material=material, wavelength=wave))
        return tuple(MaterialRegion(name=name, index=index, polygon=polygon, ellipse=ellipse)
                     for name, index, (polygon, ellipse) in zip(names, indices, ((None, None), *self.regions), strict=True))


    @plotting()
    def plot(self):
        """Return the cladding and each optical layer as individually selectable traces."""
        figure = go.Figure()
        labels = ["Cladding"]
        for number, fiber in enumerate(self.fibers):
            labels.extend(f"{number} · {fiber.name} · {name}" for name, _, _ in fiber.layers[1:])
        labels.extend(name for name, _, _ in self.inserts)
        for index, ((shape, _), label) in enumerate(zip(self.regions, labels)):
            plot_polygon(figure=figure, polygon=shape, label=label, facecolor=GLASS if index == 0 else CORE,
                         alpha=0.65 if index == 0 else 1)
        return figure

    @plotting()
    def plot_fusion(self, *, degrees=None):
        """Return an interactive slider through independently computed cross-sections.

        Parameters
        ----------
        degrees : iterable of float, optional
            Fusion samples in [0, 1]. Defaults to six samples including both endpoints.
            Each step solves a new layout. No interpolation is applied.
        """
        values = list(np.linspace(0, 1, 6) if degrees is None else degrees)
        if not values:
            raise ValueError("Provide at least one fusion degree")
        frames = []
        steps = []
        bounds = []
        for number, degree in enumerate(values):
            section = replace(self, fusion_degree=degree)
            traces = section.plot(show=False).data
            bounds.append(section.geometry[0].bounds)
            frames.append(go.Frame(name=str(number), data=traces))
            steps.append(dict(method="animate", label=f"{degree:.4g}", args=[[str(number)], dict(
                mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))]))
        figure = go.Figure(data=frames[0].data, frames=frames)
        left, bottom, right, top = np.asarray(bounds).T * 1e6
        margin = max(right.max()-left.min(), top.max()-bottom.min()) * 0.06
        figure.update_layout(xaxis_range=[left.min()-margin, right.max()+margin],
                             yaxis_range=[bottom.min()-margin, top.max()+margin],
                             sliders=[dict(active=0, steps=steps, currentvalue=dict(prefix="Fusion degree  "))])
        return figure

    def optimize(self, *, targets, variables, **options):
        """Fit bounded geometry parameters to target measurements in SI units."""
        from FiberFusing.inverse import optimize
        return optimize(bundle=self, targets=targets, variables=variables, **options)

    def pull(self, *, heating_length, stretching_length, alpha=0.0, symmetric=True):
        """Create a hot-zone draw using lengths in metres or compatible quantities."""
        from FiberFusing.taper import TaperSequence
        return TaperSequence(bundle=self).add_pull(heating_length=heating_length, stretching_length=stretching_length,
                                                   alpha=alpha, symmetric=symmetric)

    def taper(self, *, length, waist_ratio, **options):
        """Create a longitudinal device of given length in metres and final radius ratio."""
        from FiberFusing.taper import Taper
        return Taper(bundle=self, length=metres(length), waist_ratio=waist_ratio, **options)

    def to_lightwave2d(self, *, grid, wavelength, method="conservative"):
        """Return a full-domain LightWave2D component centered on the supplied grid.

        Append first to experiment.components. The index is frozen at the
        supplied vacuum wavelength in metres. The field plane is transverse.
        """
        from FiberFusing.adapters import Dielectric

        x = grid.x_stamp.m_as("meter")
        y = grid.y_stamp.m_as("meter")
        coordinates = CoordinateSystem(nx=len(x), ny=len(y), x_min=-x[-1]/2, x_max=x[-1]/2,
                                       y_min=-y[-1]/2, y_max=y[-1]/2)
        section = self.rasterize(wavelength=wavelength, grid=coordinates, method=method)
        return Dielectric(x=x, y=y, epsilon=section.permittivity.T.copy())


@lru_cache(maxsize=32)
def _base_layout(*, fibers, positions, layout, fusion_degree, boundary):
    """Reuse the unscaled domain across axial slices and wavelengths."""
    radii = np.array(fibers)
    if boundary is not None:
        shape, centers = boundary, np.asarray(positions)
    elif layout != "custom" and len(radii) > 1:
        if not np.all(radii == radii[0]):
            raise ValueError("Use custom positions for unequal outer radii")
        profile = Profile().add_structure(structure_type=StructureType(layout), number_of_fibers=len(radii),
                                          fiber_radius=radii[0], fusion_degree=fusion_degree or None)
        shape = profile.clad_structure._shapely_object
        centers = np.array([(point.x, point.y) for point in profile.cores])
    else:
        centers = np.array(positions or [(0., 0.)])
        origin = np.average(centers, axis=0, weights=radii**2)
        centers = origin + (centers - origin) * (1 - 0.25 * fusion_degree)
        shape = shapely.union_all([shapely.Point(point).buffer(radius, quad_segs=256)
                                   for point, radius in zip(centers, radii)])
        factor = np.sqrt(np.sum(pi * radii**2) / shape.area)
        shape = affinity.scale(shape, xfact=factor, yfact=factor, origin=tuple(origin))
        centers = origin + (centers - origin) * factor
    centers.setflags(write=False)
    return shape, centers
