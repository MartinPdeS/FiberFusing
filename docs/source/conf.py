"""Shared Sphinx configuration for FiberFusing."""

from pathlib import Path
import sys
from martinpdes_docs import configure


docs_source = Path(__file__).resolve().parent

sys.path.insert(0, str(docs_source))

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
        gallery_default_thumb=str(docs_source / "_static" / "icon.png"),
        gallery_options={
            "examples_dirs": "../examples",
            "gallery_dirs": "gallery",
            "abort_on_example_error": True,
            "capture_repr": (),
            "reset_modules": ("plotly_gallery.capture",),
            "reset_modules_order": "before",
            "image_scrapers": ("plotly_gallery.scrape",),
        },
    )
)
