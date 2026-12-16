"""Adapter for SuPyMode's typed cross-section interface."""
from SuPyMode.cross_section import CrossSection


class BundleSection(CrossSection):
    """Provide a fixed lossless bundle to SuPyMode's mesh builder."""

    def __init__(self, *, bundle, wave, margin, method):
        """Store a bundle and vacuum wavelength and padding in metres."""
        super().__init__()
        self.bundle = bundle
        self.wave = wave
        self.margin = margin
        self.method = method

    def build_mesh(self, *, resolution):
        """Return a square index grid with the requested number of points per axis."""
        return self.bundle.rasterize(wavelength=self.wave, resolution=resolution, padding=self.margin, method=self.method)
