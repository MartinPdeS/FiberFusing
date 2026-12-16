"""Shared Sphinx configuration for FiberFusing."""

from pathlib import Path
import sys
from martinpdes_docs import configure
from plotly.offline import get_plotlyjs


docs_source = Path(__file__).resolve().parent

sys.path.insert(0, str(docs_source))

featured = {
    "gallery/three_d/plot_twisted_pair": {"title": "Rotate a twisted taper in 3D"},
    "gallery/elongation/plot_laws": {"title": "Compare elongation laws"},
    "gallery/elongation/plot_waist": {"title": "Build a waist and return"},
    "gallery/transitions/plot_bore_closure": {"title": "Follow a closing bore"},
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
        favicon="_static/favicon.png",
        docs_root=docs_source,
        profile="scientific-gallery",
        prefer_installed_package=True,
        homepage={
            "eyebrow": "Python documentation",
            "description": "Build fused fiber bundles, follow their cores through a taper and sample refractive index on a transverse grid.",
            "links": {"Get started": "getting_started", "Explore examples": "examples"},
            "install": "pip install FiberFusing",
            "image": "_images/sphx_glr_plot_twisted_pair_001.png",
            "image_alt": "Two core paths winding through a contracting glass cladding.",
            "featured": list(featured),
        },
        gallery={"index": "examples", "card_width": 238, "examples": featured},
        gallery_sections=["three_d", "elongation", "transitions", "validation", "geometry", "extra"],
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
        (output / "_static" / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
        (output / "gallery" / "index.html").write_text(
            '<meta http-equiv="refresh" content="0;url=../examples.html"><a href="../examples.html">Examples</a>',
            encoding="utf-8",
        )


def setup(app):
    """Load Plotly before the inline figures on example pages."""
    app.add_js_file("plotly.min.js")
    app.connect("build-finished", finish_gallery)
