"""Prescribed longitudinal changes in fused fiber cross-sections."""

from dataclasses import dataclass, replace
import numpy as np
import plotly.graph_objects as go
import shapely
from shapely.geometry.polygon import orient
from FiberFusing.materials import metres, scalar
from FiberFusing.dashboard import linked_view, animate
from plotly.subplots import make_subplots
from FiberFusing.draw import AxialProfile, Pull, position_array, scale_law
from FiberFusing.plottings import plotting, panels, PALETTE


class TaperViews(AxialProfile):
    """Views of the axial sections shared by transitions and assembled devices."""

    @plotting(spatial=False)
    def plot_dashboard(self, *, wavelength, count=15, resolution=101):
        """Link an axial slider to a 3D plane, outlines, ratio and index at the given wavelength in metres."""
        return linked_view(device=self, wavelength=wavelength, count=count, resolution=resolution)

    @plotting(spatial=False)
    def plot_evolution(self, *, count=15):
        """Animate transverse sections along distance, including changes in bore count."""
        if type(count) is not int or count < 2:
            raise ValueError("Use at least two samples.")
        positions = np.unique(np.r_[np.linspace(0, self.length, count), self.breaks])
        frames = []
        bounds = []
        for i, z in enumerate(positions):
            section = self.at(z=z)
            frames.append(go.Frame(data=section.plot(show=False).data, name=str(i)))
            bounds.extend(section.geometry[0].bounds)
        extent = 1.05e6 * max(abs(np.asarray(bounds)))
        figure = go.Figure(data=frames[0].data)
        figure.update_xaxes(title="x (µm)", range=[-extent, extent])
        figure.update_yaxes(title="y (µm)", range=[-extent, extent], scaleanchor="x")
        figure.update_layout(height=650)
        return animate(figure=figure, frames=frames, labels=[f"{z * 1e3:.2f}" for z in positions], prefix="z (mm) ")

    @plotting(spatial=False)
    def compare(self, *, other, count=31):
        """Display two rotatable taper surfaces side by side with shared coordinate limits."""
        figure = make_subplots(rows=1, cols=2, specs=[[{"type": "scene"}, {"type": "scene"}]])
        limit = 0.0
        for column, device in enumerate((self, other), 1):
            scene = device.plot_3d(count=count, show=False)
            limit = max(limit, scene.layout.scene.yaxis.range[1])
            for trace in scene.data:
                figure.add_trace(trace, row=1, col=column)
        figure.update_scenes(
            xaxis=dict(title="z (mm)", range=[0, max(self.length, other.length) * 1e3]),
            yaxis=dict(title="x (µm)", range=[-limit, limit]),
            zaxis=dict(title="y (µm)", range=[-limit, limit]),
            aspectmode="manual",
            aspectratio=dict(x=2, y=1, z=1),
        )
        figure.update_layout(height=540, showlegend=False)
        return figure

    @plotting(spatial=False)
    def plot_longitudinal(self, *, count=51):
        """Return dimensionless scales sampled at count axial positions in millimeters."""
        if type(count) is not int or count < 2:
            raise ValueError("Use at least two samples")
        distances = np.unique(np.r_[np.linspace(0, self.length, count), self.breaks])
        sections = [self.at(z=z) for z in distances]
        figure = go.Figure()
        for name, dash in zip(
            ("scale", "core_scale", "pitch_scale", "fusion_degree"), ("solid", "dash", "dot", "dashdot")
        ):
            figure.add_scatter(
                x=distances * 1e3,
                y=[getattr(section, name) for section in sections],
                name=name.replace("_", " ").capitalize(),
                mode="lines",
                line=dict(dash=dash),
            )
        figure.update_layout(xaxis_title="z (mm)", yaxis_title="Scale or fusion degree", hovermode="x unified")
        return figure

    @plotting(spatial=False)
    def plot_cross_sections(self, *, count=5):
        """Return count evenly spaced transverse sections at a common physical scale."""
        if type(count) is not int or count < 1:
            raise ValueError("count must be a positive integer")
        distances = np.linspace(0, self.length, count)
        return panels(
            figures=[self.at(z=z).plot(show=False) for z in distances], titles=[f"{z * 1e3:g} mm" for z in distances]
        )

    @plotting(spatial=False)
    def plot_3d(self, *, count=21, samples=160, opacity=0.24, volumetric=False, wavelength=None):
        """Return an interactive surface with core trajectories and a stretched transverse scale.

        Parameters
        ----------
        count : int
            Axial sections including the endpoints. Use enough to resolve twist.
        samples : int
            Arc-length samples per closed boundary at each section.
        opacity : float
            Cladding opacity from zero to one.
        volumetric : bool
            Draw innermost core surfaces instead of paths.
        wavelength : float or quantity, optional
            Color core surfaces by bulk index at this wavelength in metres.

        Notes
        -----
        Requires a connected cladding with constant hole count. Lines represent
        core centers only. Coordinates are physical, with axial distance in mm
        and transverse positions in µm. Display proportions are schematic.
        """
        if type(count) is not int or count < 2 or type(samples) is not int or samples < 8:
            raise ValueError("Use at least two sections and eight boundary samples")
        if not 0 <= opacity <= 1:
            raise ValueError("opacity must lie in [0, 1]")
        distances = np.unique(np.r_[np.linspace(0, self.length, count), self.breaks])
        count = len(distances)
        centers = []
        angles = []
        scales = []
        surfaces = []
        reference = None
        for position in distances:
            section = self.at(z=position)
            angles.append(section.angle)
            scales.append(section.scale)
            # Undo axial scaling and rotation to register corresponding rings.
            if reference is None or (section.fusion_degree, section.collapse) != (
                reference.fusion_degree,
                reference.collapse,
            ):
                reference = replace(section, scale=1, pitch_scale=1, angle=0)
            glass, points = reference.geometry
            if glass.geom_type != "Polygon":
                raise ValueError("3D requires connected glass. Use plot_cross_sections for separate components.")
            glass = orient(glass, sign=1)
            rings = [glass.exterior, *glass.interiors]
            if surfaces and len(rings) != len(surfaces):
                raise ValueError("Hole count changes along this taper. Use plot_cross_sections instead.")
            cosine, sine = np.cos(section.angle), np.sin(section.angle)
            rotation = np.array([[cosine, sine], [-sine, cosine]])
            centers.append(points @ rotation * section.pitch_scale * 1e6)
            if not surfaces:
                surfaces = [[] for _ in rings]
            available = list(rings[1:])
            for index, surface in enumerate(surfaces):
                ring = rings[0]
                if index:
                    if surface:
                        previous_center = surface[-1].mean(axis=0)
                        choice = min(
                            range(len(available)),
                            key=lambda i: np.linalg.norm(np.asarray(available[i].centroid.coords[0]) - previous_center),
                        )
                    else:
                        choice = 0
                    ring = available.pop(choice)
                coordinates = shapely.get_coordinates(
                    shapely.line_interpolate_point(ring, np.arange(samples) / samples, normalized=True)
                )
                if surface:
                    # Align cyclic vertex order before applying the prescribed twist.
                    costs = sum(
                        np.fft.ifft(np.fft.fft(current) * np.fft.fft(previous).conj()).real
                        for current, previous in zip(coordinates.T, surface[-1].T)
                    )
                    coordinates = np.roll(coordinates, -int(costs.argmax()), axis=0)
                surface.append(coordinates)
        figure = go.Figure()
        angles = np.asarray(angles)
        scales = np.asarray(scales)[:, None]
        hover = "z = %{x:.4g} mm<br>x = %{y:.4g} µm<br>y = %{z:.4g} µm<extra>%{fullData.name}</extra>"
        extent = 0.0
        for number, surface in enumerate(surfaces):
            rings = np.asarray(surface)
            closed = np.concatenate((rings, rings[:, :1]), axis=1)
            xy = (closed[:, :, 0] + 1j * closed[:, :, 1]) * np.exp(1j * angles[:, None]) * scales * 1e6
            extent = max(extent, float(np.abs(xy).max()))
            figure.add_surface(
                x=np.broadcast_to(distances[:, None] * 1e3, xy.shape),
                y=xy.real,
                z=xy.imag,
                name="Cladding" if number == 0 else f"Cavity {number}",
                opacity=opacity,
                colorscale=[[0, "#288ebc"], [1, "#81d6ed"]],
                showscale=False,
                showlegend=True,
                hovertemplate=hover,
            )
        if volumetric:
            slices = [self.at(z=z) for z in distances]
            phase = np.linspace(0, 2 * np.pi, 33)
            indices = (
                [fiber.indices(wavelength=wavelength)[-1] for fiber in self.bundle.fibers]
                if wavelength is not None
                else []
            )
        for number, fiber in enumerate(self.bundle.fibers):
            if len(fiber.layers) < 2:
                continue
            path = np.asarray(centers)[:, number]
            if volumetric:
                radius = fiber.layers[-1][1] * 1e6 * np.array([section.core_scale for section in slices])[:, None]
                aspect = np.sqrt([section.ellipticity for section in slices])[:, None]
                color = PALETTE[(number + 1) % len(PALETTE)]
                colors = dict(colorscale=[[0, color], [1, color]], showscale=False)
                if indices:
                    colors = dict(
                        colorscale="Viridis",
                        cmin=min(indices) - 1e-8,
                        cmax=max(indices) + 1e-8,
                        showscale=not any(len(f.layers) > 1 for f in self.bundle.fibers[:number]),
                        colorbar=dict(title="Core n"),
                    )
                figure.add_surface(
                    x=np.broadcast_to(distances[:, None] * 1e3, (count, len(phase))),
                    y=path[:, 0, None] + radius / aspect * np.cos(phase),
                    z=path[:, 1, None] + radius * aspect * np.sin(phase),
                    surfacecolor=np.full((count, len(phase)), indices[number] if indices else 0.0),
                    name=f"{number} · {fiber.name}",
                    showlegend=True,
                    **colors,
                )
                continue
            figure.add_scatter3d(
                x=distances * 1e3,
                y=path[:, 0],
                z=path[:, 1],
                mode="lines",
                name=f"{number} · {fiber.name}",
                hovertemplate=hover,
                line=dict(width=5, color=PALETTE[(number + 1) % len(PALETTE)]),
            )
        figure.update_layout(
            height=580,
            scene=dict(
                xaxis=dict(title="z (mm)", nticks=6),
                yaxis=dict(title="x (µm)", range=[-extent, extent], nticks=4),
                zaxis=dict(title="y (µm)", range=[-extent, extent], nticks=4),
                aspectmode="manual",
                aspectratio=dict(x=2.5, y=1, z=1),
                camera=dict(eye=dict(x=1.2, y=-2.7, z=1.3), projection=dict(type="orthographic")),
            ),
            annotations=[
                dict(
                    text="Transverse dimensions exaggerated",
                    x=0.5,
                    y=-0.08,
                    xref="paper",
                    yref="paper",
                    showarrow=False,
                )
            ],
        )
        return figure


@dataclass(frozen=True, kw_only=True)
class Taper(TaperViews):
    """One taper transition with independent endpoint controls.

    Parameters
    ----------
    bundle : FiberBundle
        Input section.
    length : float
        Transition length in metres.
    waist_ratio : float
        Final cladding radius divided by input radius.
    profile : str
        Linear, exponential, cubic, quintic, Gaussian or alpha law.
    alpha : float
        Hot-zone growth per unit extension for the alpha law.
    core_ratio, pitch_ratio : float, optional
        Final relative core and pitch scales. Default to waist_ratio.
    fusion_degree : pair of float, optional
        Initial and final fusion degrees.
    twist : float
        Total counterclockwise rotation in radians.
    ellipticity : float, optional
        Final vertical to horizontal core axis ratio, fixed laboratory axes.
    collapse : float, optional
        Final fractional reduction of the input bore radii.
    diffusion : float, optional
        Final Gaussian dopant smoothing width in metres.
    """

    bundle: object
    length: float
    waist_ratio: float
    profile: str = "exponential"
    core_ratio: float | None = None
    pitch_ratio: float | None = None
    fusion_degree: tuple | None = None
    twist: float = 0.0
    ellipticity: float | None = None
    diffusion: float | None = None
    collapse: float | None = None
    alpha: float = 0.0

    def __post_init__(self):
        """Check endpoints before generating any sections."""
        object.__setattr__(self, "length", metres(self.length))
        object.__setattr__(self, "twist", scalar(self.twist, unit="radian"))
        for name in ("alpha", "waist_ratio", "core_ratio", "pitch_ratio", "ellipticity", "collapse"):
            if getattr(self, name) is not None:
                object.__setattr__(self, name, scalar(getattr(self, name), unit="dimensionless"))
        if self.length <= 0 or self.profile not in ("linear", "exponential", "cubic", "quintic", "gaussian", "alpha"):
            raise ValueError("Use a positive length and a supported profile")
        if self.alpha >= 1 or (self.alpha and self.profile != "alpha"):
            raise ValueError("alpha must be below one and used with the alpha profile")
        for value in (self.waist_ratio, self.core_ratio, self.pitch_ratio, self.ellipticity):
            if value is not None and not (np.isfinite(value) and value > 0):
                raise ValueError("Scale ratios must be finite and positive")
        if self.fusion_degree is not None:
            object.__setattr__(
                self, "fusion_degree", tuple(scalar(value, unit="dimensionless") for value in self.fusion_degree)
            )
        if self.fusion_degree is not None and (
            len(self.fusion_degree) != 2 or not all(0 <= v <= 1 for v in self.fusion_degree)
        ):
            raise ValueError("Supply two fusion degrees in [0, 1]")
        if self.collapse is not None and not 0 <= self.collapse <= 1:
            raise ValueError("collapse must lie in [0, 1]")
        if not np.isfinite(self.twist) or (self.diffusion is not None and metres(self.diffusion) < 0):
            raise ValueError("Invalid twist or diffusion")

    @property
    def breaks(self):
        """Endpoints in metres."""
        return np.array([0.0, self.length])

    @property
    def self_similar(self):
        """Whether one common radius scale describes the entire cross-section."""
        return (
            not self.twist
            and not self.diffusion
            and not self.bundle.diffusion
            and self.core_ratio in (None, self.waist_ratio)
            and self.pitch_ratio in (None, self.waist_ratio)
            and self.collapse in (None, self.bundle.collapse)
            and self.ellipticity in (None, self.bundle.ellipticity)
            and (self.fusion_degree is None or all(v == self.bundle.fusion_degree for v in self.fusion_degree))
        )

    def evaluate(self, *, z, derivative):
        """Evaluate dimensionless scale or its spatial derivative on positions in metres."""
        fraction = position_array(z=z, length=self.length) / self.length
        values = scale_law(
            fraction=fraction, ratio=self.waist_ratio, profile=self.profile, alpha=self.alpha, derivative=derivative
        )
        if derivative:
            return values / self.length
        return np.where(fraction == 1, self.waist_ratio, values)

    def at(self, *, z):
        """Return the interpolated bundle at axial position z in metres."""
        fraction = metres(z) / self.length
        if not 0 <= fraction <= 1:
            raise ValueError("z lies outside the taper")
        ratios = np.array([self.waist_ratio, self.core_ratio or self.waist_ratio, self.pitch_ratio or self.waist_ratio])
        scales = (
            ratios
            if fraction == 1
            else scale_law(fraction=fraction, ratio=ratios, profile=self.profile, alpha=self.alpha)
        )
        bundle = self.bundle
        fusion = self.fusion_degree or (bundle.fusion_degree, bundle.fusion_degree)
        diffusion = bundle.diffusion if self.diffusion is None else metres(self.diffusion)
        collapse = bundle.collapse if self.collapse is None else self.collapse
        return replace(
            bundle,
            collapse=bundle.collapse + fraction * (collapse - bundle.collapse),
            scale=bundle.scale * scales[0],
            core_scale=bundle.core_scale * scales[1],
            pitch_scale=bundle.pitch_scale * scales[2],
            angle=bundle.angle + fraction * self.twist,
            fusion_degree=np.interp(fraction, [0, 1], fusion),
            ellipticity=bundle.ellipticity + fraction * ((self.ellipticity or bundle.ellipticity) - bundle.ellipticity),
            diffusion=bundle.diffusion + fraction * (diffusion - bundle.diffusion),
        )


class TaperSequence(TaperViews):
    """Assemble contiguous transitions using distances relative to each segment.

    Parameters
    ----------
    bundle : FiberBundle
        Input geometry. Appending a segment preserves previous sections.
    """

    def __init__(self, *, bundle):
        """Start an empty sequence."""
        self.bundle = bundle
        self._segments = []

    @property
    def breaks(self):
        """Cumulative segment boundaries in metres."""
        return np.cumsum([0.0, *(part.length for part, reverse in self._segments)])

    @property
    def length(self):
        """Total axial length in metres."""
        return float(self.breaks[-1])

    @property
    def self_similar(self):
        """Return whether every segment preserves its transverse shape."""
        return bool(self._segments) and all(part.self_similar for part, reverse in self._segments)

    def add_transition(self, *, length, waist_ratio, profile="exponential", **options):
        """Append a transition with length in metres and ratios relative to its own input."""
        start = self.at(z=self.length) if self._segments else self.bundle
        if options.get("fusion_degree") is not None and options["fusion_degree"][0] != start.fusion_degree:
            raise ValueError("Initial fusion must match the preceding section.")
        part = start.taper(length=length, waist_ratio=waist_ratio, profile=profile, **options)
        self._segments.append((part, False))
        return self

    def add_linear(self, *, length, waist_ratio, **options):
        """Append a constant-slope transition with length in metres."""
        return self.add_transition(length=length, waist_ratio=waist_ratio, profile="linear", **options)

    def add_polynomial(self, *, length, waist_ratio, degree=3, **options):
        """Append a smoothstep shoulder of degree three or five with length in metres."""
        if degree not in (3, 5):
            raise ValueError("Choose degree 3 or 5.")
        return self.add_transition(
            length=length, waist_ratio=waist_ratio, profile={3: "cubic", 5: "quintic"}[degree], **options
        )

    def add_gaussian(self, *, length, waist_ratio, **options):
        """Append a normalized Gaussian transition with length in metres."""
        return self.add_transition(length=length, waist_ratio=waist_ratio, profile="gaussian", **options)

    def add_exponential(self, *, length, waist_ratio, **options):
        """Append an exponential transition, with length in metres."""
        return self.add_transition(length=length, waist_ratio=waist_ratio, **options)

    def add_waist(self, *, length):
        """Append a straight waist of the specified length in metres."""
        return self.add_transition(length=length, waist_ratio=1.0, profile="linear")

    def add_mirrored_transition(self):
        """Retrace all previous transitions, skipping a terminal straight waist."""
        parts = list(self._segments)
        if parts and parts[-1][0].at(z=parts[-1][0].length) == parts[-1][0].bundle:
            parts.pop()
        if not parts:
            raise ValueError("Add a transition before mirroring.")
        self._segments.extend((part, not reverse) for part, reverse in reversed(parts))
        return self

    def add_pull(self, *, heating_length, stretching_length, alpha=0.0, symmetric=True):
        """Append a hot-zone shoulder, optionally including the waist and return."""
        draw = Pull(heating_length=heating_length, stretching_length=stretching_length, alpha=alpha)
        self.add_transition(
            length=draw.transition_length, waist_ratio=draw.waist_ratio, profile="alpha", alpha=draw.alpha
        )
        if symmetric:
            shoulder = self._segments[-1][0]
            self.add_waist(length=draw.final_zone)
            self._segments.append((shoulder, True))
        return self

    def _locations(self, *, z):
        """Map physical positions to right-sided segment indices and local distances."""
        if not self._segments:
            raise ValueError("Add at least one transition.")
        edges = self.breaks
        positions = position_array(z=z, length=edges[-1])
        indices = np.searchsorted(edges[1:-1], positions, side="right")
        return indices, positions, edges

    def at(self, *, z):
        """Return the transverse bundle at one position in metres."""
        index, position, edges = self._locations(z=metres(z))
        part, reverse = self._segments[index]
        fraction = (position - edges[index]) / (edges[index + 1] - edges[index])
        return part.at(z=part.length * (1 - fraction if reverse else fraction))

    def evaluate(self, *, z, derivative):
        """Return relative scale or analytical slope in inverse metres, preserving array shape."""
        indices, positions, edges = self._locations(z=z)
        values = np.empty_like(positions)
        for index, (part, reverse) in enumerate(self._segments):
            selected = indices == index
            fraction = (positions[selected] - edges[index]) / (edges[index + 1] - edges[index])
            local = part.length * (1 - fraction if reverse else fraction)
            values[selected] = part.evaluate(z=local, derivative=derivative) * (part.bundle.scale / self.bundle.scale)
            if derivative and reverse:
                values[selected] *= -1
        return values
