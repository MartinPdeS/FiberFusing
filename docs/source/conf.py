"""Shared Sphinx configuration for FiberFusing."""

from pathlib import Path
from shutil import copyfile
import sys
from martinpdes_docs import configure
from plotly.offline import get_plotlyjs


docs_source = Path(__file__).resolve().parent

# Keep the examples and the pure Python implementation on the same revision.
checkout = docs_source.parents[1]
if (checkout / "FiberFusing" / "__init__.py").is_file():
    sys.path.insert(0, str(checkout))
sys.path.insert(0, str(docs_source))

featured = {
    "gallery/interactive/plot_dashboard": {"title": "Move a plane through a 3D taper"},
    "gallery/elongation/plot_laws": {"title": "Compare elongation laws"},
    "gallery/fabrication/plot_target": {"title": "Design a hot-zone pull"},
    "gallery/structures/plot_lantern": {"title": "Explore a photonic lantern"},
}

globals().update(
    configure(
        project="FiberFusing",
        package="FiberFusing",
        version="auto",
        repository="MartinPdeS/FiberFusing",
        logo="../images/logo-light.svg",
        html_theme_options={"logo": {"image_dark": "../images/logo-dark.svg"}},
        logo_text="",
        logo_alt_text="FiberFusing",
        favicon="_static/favicon-seven.png",
        docs_root=docs_source,
        profile="scientific-gallery",
        prefer_installed_package=not (checkout / "FiberFusing" / "__init__.py").is_file(),
        homepage={
            "eyebrow": "Python documentation",
            "description": "Build fused fiber bundles, follow their cores through a taper and sample refractive index on a transverse grid.",
            "links": {"Get started": "getting_started", "Explore examples": "examples"},
            "install": "pip install FiberFusing",
            "image": "_static/glass-taper-light.webp",
            "image_alt": "Turquoise and amber strands crossing inside a tapered glass fiber.",
            "featured": list(featured),
        },
        gallery={"index": "examples", "card_width": 238, "examples": featured},
        gallery_sections=["interactive", "fabrication", "structures", "inverse", "exchange", "three_d", "elongation", "transitions", "validation", "geometry", "extra"],
        gallery_default_thumb=str(docs_source / "_static" / "icon.png"),
        gallery_options={
            "abort_on_example_error": True,
            "capture_repr": (),
            "reset_modules": ("plotly_gallery.capture",),
            "reset_modules_order": "before",
            "image_scrapers": ("plotly_gallery.scrape",),
        },
    )
)


# Older builds generated a second catalog here before sectioned galleries.
globals()["exclude_patterns"].extend(["gallery/index.rst", "gallery/sg_execution_times.rst"])


def finish_gallery(app, exception):
    """Share one offline Plotly library and preserve the original gallery URL."""
    if exception is None and app.builder.format == "html":
        output = Path(app.outdir)
        # The dark logo is a theme option, outside Sphinx’s standard logo copy step.
        copyfile(docs_source.parent / "images" / "logo-dark.svg", output / "_static" / "logo-dark.svg")
        (output / "_static" / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
        (output / "gallery" / "index.html").write_text(
            '<meta http-equiv="refresh" content="0;url=../examples.html"><a href="../examples.html">Examples</a>',
            encoding="utf-8",
        )


def setup(app):
    """Register the home-screen icon, Plotly and gallery build hook."""
    app.add_css_file("icon.png", rel="apple-touch-icon", type="image/png", sizes="512x512")
    app.add_js_file("plotly.min.js")
    app.connect("build-finished", finish_gallery)
