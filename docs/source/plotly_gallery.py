"""Sphinx-Gallery callbacks for local, interactive Plotly figures and PNG previews."""
from html import escape
import os
from pathlib import Path
import plotly.io as pio
from plotly.io._base_renderers import ExternalRenderer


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
    """Return local iframe embeds and write numbered static previews for Sphinx."""
    source = Path(gallery_conf["src_dir"]).resolve()
    script = Path(block_vars["target_file"]).resolve()
    directory = source / "_static" / "interactive" / script.parent.relative_to(source)
    markup = []
    pending = pio.renderers["fiber_gallery"].figures
    for specification in pending:
        directory.mkdir(parents=True, exist_ok=True)
        preview = Path(next(block_vars["image_path_iterator"]))
        page = directory / (preview.stem + ".html")
        layout = specification["layout"]
        width = layout.pop("width", None) or 900
        height = layout.get("height", 500)
        title = escape(layout.get("title", {}).get("text", script.stem.replace("_", " ")))
        pio.write_html(specification, page, include_plotlyjs="directory", auto_play=False,
                       config={"responsive": True, "displaylogo": False})
        pio.write_image(specification, preview, width=width, height=height)
        link = escape(Path(os.path.relpath(page, script.parent)).as_posix())
        markup.append(f'\n.. raw:: html\n\n   <iframe src="{link}" title="{title}" width="100%" '
                      f'height="{height + 24}" loading="lazy" style="border:0" allowfullscreen></iframe>\n\n')
    pending.clear()
    return "".join(markup)
