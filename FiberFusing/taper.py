"""Prescribed longitudinal changes in fused fiber cross-sections."""
from dataclasses import dataclass, replace
import numpy as np
from matplotlib import pyplot as plt
from FiberFusing.materials import metres
from FiberFusing.plottings import plotting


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

    @plotting()
    def plot_longitudinal(self, *, axes, count=51):
        """Plot relative transverse scales versus axial distance and return the figure."""
        distances = np.linspace(0, self.length, count)
        sections = [self.at(z=z) for z in distances]
        for name in ("scale", "core_scale", "pitch_scale", "fusion_degree"):
            axes.plot(distances * 1e3, [getattr(section, name) for section in sections], label=name)
        axes.set(xlabel="z (mm)", ylabel="Scale or fusion degree")
        axes.legend()

    def plot_cross_sections(self, *, count=5, show=True):
        """Return a figure of count equally spaced cross-sections on shared axes."""
        figure, axes = plt.subplots(1, count, squeeze=False, sharex=True, sharey=True, figsize=(3 * count, 3))
        try:
            for axis, z in zip(axes.flat, np.linspace(0, self.length, count)):
                self.at(z=z).plot(axes=axis, show=False, tight_layout=False)
                axis.set_title(f"{z * 1e3:g} mm")
            figure.tight_layout()
            if show:
                plt.show()
            return figure
        except Exception:
            plt.close(figure)
            raise
