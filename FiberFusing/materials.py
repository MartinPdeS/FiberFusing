"""Lossless step-index fiber definitions shared by transverse and radial solvers."""
from dataclasses import dataclass
import numpy as np


def scalar(value, *, unit):
    """Convert a real scalar quantity to the requested SI unit or accept an SI magnitude."""
    value = value.m_as(unit) if hasattr(value, "m_as") else value
    if np.asarray(value).dtype.kind not in "iuf" or np.ndim(value) or not np.isfinite(value):
        raise ValueError(f"Expected a finite real scalar in {unit}")
    return float(value)


def metres(value):
    """Convert a scalar SI length or compatible quantity to finite metres."""
    return scalar(value, unit="meter")


class Material:
    """Common lossless index models accepting vacuum wavelengths in metres."""

    air = 1.0

    @staticmethod
    def fused_silica(wavelength):
        """Return the Malitson silica index using the same coefficients as PyFiberModes."""
        wave = metres(wavelength) * 1e6
        if not 0.21 <= wave <= 3.71:
            raise ValueError("Silica model requires a vacuum wavelength of 0.21–3.71 µm")
        poles = np.array([0.0684043, 0.1162414, 9.896161])
        strengths = np.array([0.6961663, 0.4079426, 0.8974794])
        return np.sqrt(1 + np.sum(strengths * wave**2 / (wave**2 - poles**2)))


def index_at(*, material, wavelength):
    """Evaluate a positive scalar, SI callable or PyOptik material at a vacuum wavelength in metres."""
    if hasattr(material, "compute_refractive_index"):
        from TypedUnit import ureg
        value = material.compute_refractive_index(wavelength * ureg.meter)
    else:
        value = material(wavelength) if callable(material) else material
    if np.ndim(value) or not np.isfinite(value) or np.imag(value) or np.real(value) <= 0:
        raise ValueError("Only positive, lossless scalar indices are supported")
    return float(np.real(value))


@dataclass(frozen=True, kw_only=True)
class Fiber:
    """Concentric layers ordered outside in, with radii in metres and successive numerical apertures.

    Parameters
    ----------
    name : str
        Fiber identifier.
    layers : tuple
        Tuples of layer name, radius and NA relative to the preceding layer.
        The outermost NA must be zero.
    cladding : float or callable or PyOptik material
        Outer index or dispersion model.
    """

    name: str
    layers: tuple
    cladding: object = Material.fused_silica

    def __post_init__(self):
        """Validate nesting and normalize radii once."""
        layers = tuple((name, metres(radius), scalar(aperture, unit="dimensionless")) for name, radius, aperture in self.layers)
        if not layers or layers[0][2] or any(radius <= 0 or aperture < 0 or not np.isfinite(aperture)
                                              for _, radius, aperture in layers):
            raise ValueError("Require positive radii, finite nonnegative NA and zero outer NA")
        if any(outer[1] <= inner[1] for outer, inner in zip(layers, layers[1:])):
            raise ValueError(f"{self.name} requires strictly decreasing radii from cladding to core")
        object.__setattr__(self, "layers", layers)

    @classmethod
    def step_index(cls, *, core_radius, cladding_radius, numerical_aperture, name="step index", cladding=Material.fused_silica):
        """Build a two-layer fiber from radii in metres and a dimensionless NA."""
        aperture = scalar(numerical_aperture, unit="dimensionless")
        return cls(name=name, cladding=cladding, layers=(("cladding", cladding_radius, 0), ("core", core_radius, aperture)))

    @classmethod
    def from_catalog(cls, *, name, cladding=Material.fused_silica):
        """Load a step-index fiber by catalog name, optionally overriding the outer material."""
        from FiberFusing.fiber.loader import FiberLoader
        loader = FiberLoader()
        data = loader.load_yaml_configuration(loader.get_fiber_file_path(name))
        layers = tuple((layer["name"], float(layer["radius"]), layer["NA"] if index else 0)
                       for index, layer in enumerate(data["layers"].values()))
        return cls(name=name, layers=layers, cladding=cladding)

    def indices(self, *, wavelength):
        """Return outside-in dimensionless indices at a positive vacuum wavelength in metres."""
        wave = metres(wavelength)
        if wave <= 0:
            raise ValueError("Wavelength must be positive")
        outer = index_at(material=self.cladding, wavelength=wave)
        return np.sqrt(outer**2 + np.cumsum([layer[2]**2 for layer in self.layers]))

    def to_pyfibermodes(self, *, wavelength, air=False):
        """Return an isolated radial PyFiberModes fiber with infinite cladding or an outer air layer."""
        from PyFiberModes.fiber import Fiber as RadialFiber
        from PyFiberModes.units import ureg

        wave = metres(wavelength)
        fiber = RadialFiber(wavelength=wave * ureg.meter)
        for (name, radius, _), index in reversed(list(zip(self.layers, self.indices(wavelength=wave)))):
            fiber.add_layer(name=name, radius=radius * ureg.meter, index=float(index) * ureg.dimensionless)
        if air:
            fiber.add_layer(name="air", radius=np.inf * ureg.meter, index=1.0 * ureg.dimensionless)
        fiber.initialize_layers()
        return fiber
