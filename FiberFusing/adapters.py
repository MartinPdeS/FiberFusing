"""Optional solver bridges. Imported only when the corresponding adapter is requested."""
from dataclasses import dataclass
import numpy as np


@dataclass(kw_only=True)
class Dielectric:
    """Lossless LightWave2D component with axes in metres and relative permittivity (nx, ny)."""

    x: np.ndarray
    y: np.ndarray
    epsilon: np.ndarray

    def add_to_epsilon_r_mesh(self, mesh):
        """Write the full relative-permittivity grid before any additional overlays."""
        mesh[:] = self.epsilon

    def add_to_sigma_mesh(self, mesh):
        """Leave conductivity unchanged for a lossless material."""

    def add_to_ax(self, ax):
        """Return a contour artist on LightWave2D axes in metres."""
        return ax.contourf(self.x, self.y, self.epsilon.T)
