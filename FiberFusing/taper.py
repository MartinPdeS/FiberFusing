"""Prescribed longitudinal changes in fused fiber cross-sections."""
from dataclasses import dataclass, replace
import numpy as np
import plotly.graph_objects as go
import shapely
from shapely.geometry.polygon import orient
from FiberFusing.materials import metres
from FiberFusing.plottings import plotting, panels, PALETTE


@dataclass(frozen=True, kw_only=True)
class Taper:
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
        Exponential or linear interpolation of scale factors.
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
    twist: float = 0.
    ellipticity: float | None = None
    diffusion: float | None = None
    collapse: float | None = None

    def __post_init__(self):
        """Check endpoints before generating any sections."""
        if self.length <= 0 or self.profile not in ("linear", "exponential"):
            raise ValueError("Use a positive length and linear or exponential profile")
        for value in (self.waist_ratio, self.core_ratio, self.pitch_ratio, self.ellipticity):
            if value is not None and not (np.isfinite(value) and value > 0):
                raise ValueError("Scale ratios must be finite and positive")
        if self.fusion_degree is not None and (len(self.fusion_degree) != 2 or not all(0 <= v <= 1 for v in self.fusion_degree)):
            raise ValueError("Supply two fusion degrees in [0, 1]")
        if self.collapse is not None and not 0 <= self.collapse <= 1:
            raise ValueError("collapse must lie in [0, 1]")
        if not np.isfinite(self.twist) or (self.diffusion is not None and metres(self.diffusion) < 0):
            raise ValueError("Invalid twist or diffusion")

    def at(self, *, z):
        """Return the interpolated bundle at axial position z in metres."""
        fraction = metres(z) / self.length
        if not 0 <= fraction <= 1:
            raise ValueError("z lies outside the taper")
        ratios = np.array([self.waist_ratio, self.core_ratio or self.waist_ratio, self.pitch_ratio or self.waist_ratio])
        scales = ratios**fraction if self.profile == "exponential" else 1 + fraction * (ratios - 1)
        bundle = self.bundle
        fusion = self.fusion_degree or (bundle.fusion_degree, bundle.fusion_degree)
        diffusion = bundle.diffusion if self.diffusion is None else metres(self.diffusion)
        collapse = bundle.collapse if self.collapse is None else self.collapse
        return replace(bundle, collapse=bundle.collapse + fraction * (collapse - bundle.collapse), scale=bundle.scale * scales[0], core_scale=bundle.core_scale * scales[1],
                       pitch_scale=bundle.pitch_scale * scales[2], angle=bundle.angle + fraction * self.twist,
                       fusion_degree=np.interp(fraction, [0, 1], fusion),
                       ellipticity=bundle.ellipticity + fraction * ((self.ellipticity or bundle.ellipticity) - bundle.ellipticity),
                       diffusion=bundle.diffusion + fraction * (diffusion - bundle.diffusion))

    @plotting(spatial=False)
    def plot_longitudinal(self, *, count=51):
        """Return dimensionless scales sampled at count axial positions in millimeters."""
        if type(count) is not int or count < 2:
            raise ValueError("Use at least two samples")
        distances = np.linspace(0, self.length, count)
        sections = [self.at(z=z) for z in distances]
        figure = go.Figure()
        for name, dash in zip(("scale", "core_scale", "pitch_scale", "fusion_degree"), ("solid", "dash", "dot", "dashdot")):
            figure.add_scatter(x=distances * 1e3, y=[getattr(section, name) for section in sections],
                               name=name.replace("_", " ").capitalize(), mode="lines", line=dict(dash=dash))
        figure.update_layout(xaxis_title="z (mm)", yaxis_title="Scale or fusion degree", hovermode="x unified")
        return figure

    @plotting(spatial=False)
    def plot_cross_sections(self, *, count=5):
        """Return count evenly spaced transverse sections at a common physical scale."""
        if type(count) is not int or count < 1:
            raise ValueError("count must be a positive integer")
        distances = np.linspace(0, self.length, count)
        return panels(figures=[self.at(z=z).plot(show=False) for z in distances],
                      titles=[f"{z * 1e3:g} mm" for z in distances])

    @plotting(spatial=False)
    def plot_3d(self, *, count=21, samples=160, opacity=0.24):
        """Return an interactive surface with core trajectories and a stretched transverse scale.

        Parameters
        ----------
        count : int
            Axial sections including the endpoints. Use enough to resolve twist.
        samples : int
            Arc-length samples per closed boundary at each section.
        opacity : float
            Cladding opacity from zero to one.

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
        distances = np.linspace(0, self.length, count)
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
            if reference is None or (section.fusion_degree, section.collapse) != (reference.fusion_degree, reference.collapse):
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
                        choice = min(range(len(available)), key=lambda i: np.linalg.norm(
                            np.asarray(available[i].centroid.coords[0]) - previous_center))
                    else:
                        choice = 0
                    ring = available.pop(choice)
                coordinates = shapely.get_coordinates(shapely.line_interpolate_point(
                    ring, np.arange(samples) / samples, normalized=True))
                if surface:
                    # Align cyclic vertex order before applying the prescribed twist.
                    costs = sum(np.fft.ifft(np.fft.fft(current) * np.fft.fft(previous).conj()).real
                                for current, previous in zip(coordinates.T, surface[-1].T))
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
            figure.add_surface(x=np.broadcast_to(distances[:, None] * 1e3, xy.shape), y=xy.real, z=xy.imag,
                               name="Cladding" if number == 0 else f"Cavity {number}", opacity=opacity,
                               colorscale=[[0, "#288ebc"], [1, "#81d6ed"]], showscale=False,
                               showlegend=True, hovertemplate=hover)
        for number, fiber in enumerate(self.bundle.fibers):
            if len(fiber.layers) < 2:
                continue
            path = np.asarray(centers)[:, number]
            figure.add_scatter3d(x=distances * 1e3, y=path[:, 0], z=path[:, 1], mode="lines",
                                 name=f"{number} · {fiber.name}", hovertemplate=hover,
                                 line=dict(width=5, color=PALETTE[(number + 1) % len(PALETTE)]))
        figure.update_layout(height=580, scene=dict(
                             xaxis=dict(title="z (mm)", nticks=6),
                             yaxis=dict(title="x (µm)", range=[-extent, extent], nticks=4),
                             zaxis=dict(title="y (µm)", range=[-extent, extent], nticks=4),
                             aspectmode="manual", aspectratio=dict(x=2.5, y=1, z=1),
                             camera=dict(eye=dict(x=1.2, y=-2.7, z=1.3), projection=dict(type="orthographic"))),
                             annotations=[dict(text="Transverse dimensions exaggerated", x=0.5, y=-0.08,
                                               xref="paper", yref="paper", showarrow=False)])
        return figure
