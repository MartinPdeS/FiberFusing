"""Sphinx-Gallery callbacks for local, interactive Plotly figures and PNG previews."""
from textwrap import indent
from pathlib import Path
import plotly.io as pio
from plotly.io.base_renderers import ExternalRenderer


class GalleryRenderer(ExternalRenderer):
    """Capture figures displayed during the current example block."""

    def __init__(self):
        """Share the capture queue with Plotly’s per-display renderer copies."""
        self.figures = []

    def render(self, fig_dict):
        """Keep the rendered Plotly specification until Sphinx requests images."""
        self.figures.append(fig_dict)


def capture(gallery_conf, file):
    """Redirect Plotly display inside a gallery example without launching a browser."""
    pio.renderers["fiber_gallery"] = GalleryRenderer()
    pio.renderers.default = "fiber_gallery"


def scrape(block, block_vars, gallery_conf):
    """Embed each figure after its code and keep a PNG for gallery cards and guides."""
    markup = []
    pending = pio.renderers["fiber_gallery"].figures
    for specification in pending:
        preview = Path(next(block_vars["image_path_iterator"]))
        layout = specification["layout"]
        width = layout.pop("width", None) or 900
        height = layout.get("height", 500)
        pio.write_image(specification, preview, width=width, height=height)
        content = pio.to_html(specification, full_html=False, include_plotlyjs=False, auto_play=False,
                              config={"responsive": True, "displaylogo": False})
        markup.append("\n.. raw:: html\n\n" + indent(content, "    ") + "\n\n")
    pending.clear()
    return "".join(markup)
