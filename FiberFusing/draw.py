"""Axial laws and hot-zone kinematics in SI units."""

from dataclasses import dataclass
import numpy as np
import plotly.graph_objects as go
from FiberFusing.dashboard import animate
from FiberFusing.plottings import plotting
from scipy.integrate import quad
from FiberFusing.materials import metres, scalar


def position_array(*, z, length):
    """Validate scalar or array positions and return metres with unchanged shape."""
    values = np.asarray(z.m_as("meter") if hasattr(z, "m_as") else z)
    if values.dtype.kind not in "iuf" or not np.isfinite(values).all() or np.any((values < 0) | (values > length)):
        raise ValueError("Axial distance must be in the closed interval [0, length].")
    return values.astype(float, copy=False)


def scale_law(*, fraction, ratio, profile, alpha=0.0, derivative=False):
    """Evaluate the scale or its derivative with respect to normalized distance.

    Parameters
    ----------
    fraction : array_like
        Axial coordinate divided by transition length.
    ratio : float or ndarray
        Final dimensionless radius ratio.
    profile : str
        Linear, exponential, cubic, quintic, Gaussian or hot-zone law.
    alpha : float
        Change of hot-zone length per unit total pull.
    derivative : bool
        Return the slope in normalized coordinates.

    Returns
    -------
    ndarray
        Broadcast scale or derivative.
    """
    t = np.asarray(fraction)
    if profile == "exponential" or (profile == "alpha" and alpha == 0):
        result = ratio**t
        return result * np.log(ratio) if derivative else result
    if profile == "alpha":
        change = np.expm1(-2 * alpha * np.log(ratio))
        result = np.exp(-np.log1p(t * change) / (2 * alpha))
        return -result * change / (2 * alpha * (1 + t * change)) if derivative else result
    if profile == "linear":
        progress = np.ones_like(t) if derivative else t
    elif profile == "cubic":
        progress = 6 * t * (1 - t) if derivative else t**2 * (3 - 2 * t)
    elif profile == "quintic":
        progress = 30 * t**2 * (1 - t) ** 2 if derivative else t**3 * (10 - 15 * t + 6 * t**2)
    elif profile == "gaussian":
        progress = (8 * t * np.exp(-4 * t**2) if derivative else -np.expm1(-4 * t**2)) / -np.expm1(-4)
    else:
        raise ValueError("Unknown longitudinal profile")
    return (ratio - 1) * progress + (0 if derivative else 1)


@dataclass(frozen=True, kw_only=True)
class Pull:
    """Uniform hot zone growing linearly with total extension.

    Parameters
    ----------
    heating_length, stretching_length : float or quantity
        Initial hot zone and total stage separation increase, in metres.
    alpha : float
        Hot-zone length change divided by extension, less than one.
    """

    heating_length: float
    stretching_length: float
    alpha: float = 0.0

    def __post_init__(self):
        """Check that the entire hot zone stays positive."""
        object.__setattr__(self, "heating_length", metres(self.heating_length))
        object.__setattr__(self, "stretching_length", metres(self.stretching_length))
        object.__setattr__(self, "alpha", scalar(self.alpha, unit="dimensionless"))
        if min(self.heating_length, self.stretching_length, self.final_zone) <= 0 or self.alpha >= 1:
            raise ValueError("Use positive lengths, positive final hot zone and alpha < 1.")
        if self.waist_ratio <= 0:
            raise ValueError("Pull exceeds floating-point range.")

    @classmethod
    def for_waist(cls, *, heating_length, waist_ratio, alpha=0.0):
        """Invert the draw law for a target radius ratio in (0, 1)."""
        length = metres(heating_length)
        alpha = scalar(alpha, unit="dimensionless")
        ratio = scalar(waist_ratio, unit="dimensionless")
        if not 0 < ratio < 1:
            raise ValueError("A pull must contract the fiber.")
        exponent = -2 * np.log(ratio)
        extension = length * (np.expm1(alpha * exponent) / alpha if alpha else exponent)
        return cls(heating_length=length, stretching_length=extension, alpha=alpha)

    @property
    def final_zone(self):
        """Final hot-zone length in metres."""
        return self.heating_length + self.alpha * self.stretching_length

    @property
    def waist_ratio(self):
        """Radius ratio from integrated incompressible extension."""
        draw = self.stretching_length / self.heating_length
        return np.exp(-0.5 * (np.log1p(self.alpha * draw) / self.alpha if self.alpha else draw))

    @property
    def transition_length(self):
        """Length in metres of one shoulder of a symmetric draw."""
        return (1 - self.alpha) * self.stretching_length / 2

    @plotting(spatial=False)
    def plot_pull(self, *, speed, initial_radius, count=31):
        """Animate a symmetric hot-zone draw over time at constant separation speed in m/s."""
        speed = scalar(speed, unit="meter / second")
        radius = metres(initial_radius)
        if min(speed, radius) <= 0 or type(count) is not int or count < 2:
            raise ValueError("Use positive speed, radius and at least two samples.")
        frames = []
        extensions = np.linspace(0, self.stretching_length, count)
        for index, extension in enumerate(extensions):
            zone = self.heating_length + self.alpha * extension
            shoulder = (1 - self.alpha) * extension / 2
            progress = np.linspace(0, 1, 81)
            draw = extension / self.heating_length
            local = np.log1p(self.alpha * draw * progress) / self.alpha if self.alpha else draw * progress
            width = radius * np.exp(-0.5 * local) * 1e6
            left = -zone / 2 - shoulder * (1 - progress)
            x = np.r_[left, -left[::-1]] * 1e3
            y = np.r_[width, width[::-1]]
            outline = go.Scatter(x=np.r_[x, x[::-1]], y=np.r_[y, -y[::-1]], fill="toself", mode="lines", name="Glass")
            frames.append(go.Frame(name=str(index), data=[outline]))
        figure = go.Figure(data=frames[0].data)
        span = 0.53 * (self.heating_length + self.stretching_length) * 1e3
        figure.update_xaxes(title="Axial position (mm)", range=[-span, span])
        figure.update_yaxes(title="Signed radius (µm)", range=[-radius * 1.1e6, radius * 1.1e6])
        figure.update_layout(height=540)
        return animate(
            figure=figure, frames=frames, labels=[f"{x / speed:.3g}" for x in extensions], prefix="Time (s) "
        )

    def trajectory(self, *, speed, frequency, count=501, left_fraction=0.5):
        """Sample idealized stage and triangular brush positions.

        Parameters
        ----------
        speed : speed
            Total separation speed in m/s.
        frequency : frequency
            Brush cycles per second, in Hz.
        count : int
            Number of time samples.
        left_fraction : float
            Fraction of extension assigned to the left stage.

        Returns
        -------
        dict
            Time (s), left, right, hot zone and brush coordinates (m),
            and instantaneous dimensionless waist ratio. No thermal lag.
        """
        speed = scalar(speed, unit="meter / second")
        frequency = scalar(frequency, unit="hertz")
        if min(speed, frequency) <= 0 or type(count) is not int or count < 2 or not 0 <= left_fraction <= 1:
            raise ValueError("Check speed, frequency, sample count and stage split.")
        extension = np.linspace(0, self.stretching_length, count)
        time = extension / speed
        zone = self.heating_length + self.alpha * extension
        left = -extension * left_fraction
        right = extension * (1 - left_fraction)
        brush = (left + right) / 2 + zone * (0.5 - 2 * np.abs((frequency * time) % 1 - 0.5))
        draw = extension / self.heating_length
        ratio = np.exp(-0.5 * (np.log1p(self.alpha * draw) / self.alpha if self.alpha else draw))
        return dict(time=time, left=left, right=right, hot_zone=zone, brush=brush, ratio=ratio)


@dataclass(frozen=True, kw_only=True)
class Viscosity:
    """Arrhenius fit parameterized by measured viscosity (Pa s), temperature (K) and activation energy (J/mol)."""

    reference_viscosity: float
    reference_temperature: float
    activation_energy: float

    def at(self, *, temperature):
        """Return Pa s within the calibration range supplied by the user."""
        eta = scalar(self.reference_viscosity, unit="pascal * second")
        reference = scalar(self.reference_temperature, unit="kelvin")
        energy = scalar(self.activation_energy, unit="joule / mole")
        value = scalar(temperature, unit="kelvin")
        if min(eta, reference, energy, value) <= 0:
            raise ValueError("Positive viscosity, activation energy and absolute temperatures required.")
        return eta * np.exp(energy / 8.31446261815324 * (1 / value - 1 / reference))


class AxialProfile:
    """Common profile observables for single and compound transitions."""

    def ratio(self, *, z):
        """Return radius relative to the input at scalar or array distances in metres."""
        return self.evaluate(z=z, derivative=False)

    def gradient(self, *, z):
        """Return analytical d(radius ratio)/dz in inverse metres, right-sided at joins."""
        return self.evaluate(z=z, derivative=True)

    def contraction(self, *, z):
        """Return signed negative logarithmic slope in inverse metres."""
        return -self.gradient(z=z) / self.ratio(z=z)

    @property
    def material_length(self):
        """Equivalent uniform input length in metres for conserved glass volume."""
        return quad(lambda z: float(self.ratio(z=z)) ** 2, 0, self.length, points=self.breaks[1:-1], epsabs=1e-16)[0]
