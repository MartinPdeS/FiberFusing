"""Shared Plotly rendering and export for FiberFusing."""
from functools import wraps
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from plotly.subplots import make_subplots
from shapely.geometry.polygon import orient

GLASS = "#68bddb"
CORE = "#eb842c"
PALETTE = ("#117da9", "#e77b25", "#0caa94", "#9972d8", "#db5169", "#579845")
POSITION = "x = %{x:.4g} µm<br>y = %{y:.4g} µm"


def plotting(*, spatial=True):
    """Apply display, layout and export options to a method returning a Plotly figure.

    Parameters
    ----------
    spatial : bool
        Lock the transverse axes to equal scales in micrometers.
    """
    def decorate(function):
        """Wrap one figure builder without changing global Plotly settings."""
        @wraps(function)
        def wrapped(*args, show=True, figure=None, row=None, col=None, theme=None,
                    save_as=None, figure_size=None, style=None, xlim=None, ylim=None,
                    xscale=None, yscale=None, **kwargs):
            """Build, optionally compose, export and display a figure."""
            if "axes" in kwargs:
                raise TypeError("Use figure= with a Plotly Figure and optional row= and col=.")
            if (row is None) != (col is None) or (row is not None and figure is None):
                raise ValueError("Supply figure, row and col together for subplot placement.")
            if theme not in (None, "light", "dark"):
                raise ValueError("theme must be 'light' or 'dark'")
            result = function(*args, **kwargs)
            if spatial:
                result.update_xaxes(title_text="x (µm)", constrain="domain")
                result.update_yaxes(title_text="y (µm)", scaleanchor="x", scaleratio=1, constrain="domain")
            if figure is not None:
                if not isinstance(figure, go.Figure):
                    raise TypeError("figure must be a Plotly Figure")
                if not spatial or result.frames:
                    raise ValueError("Only single transverse views can be added to an existing figure")
                for trace in result.data:
                    figure.add_trace(trace, row=row, col=col)
                anchor = (figure.data[-1].xaxis or "x") if result.data else "x"
                figure.update_xaxes(title_text="x (µm)", constrain="domain", row=row, col=col)
                figure.update_yaxes(title_text="y (µm)", scaleanchor=anchor, constrain="domain", row=row, col=col)
                result = figure
            if figure is None or theme is not None:
                dark = theme == "dark"
                result.update_layout(template="plotly_dark" if dark else "plotly_white",
                                     paper_bgcolor="#101d32" if dark else "#ffffff",
                                     plot_bgcolor="#162940" if dark else "#f5f9fc",
                                     font=dict(family="Arial, sans-serif", color="#e1efff" if dark else "#163859"),
                                     colorway=PALETTE, hoverlabel=dict(namelength=-1))
            if figure is None:
                result.update_layout(legend=dict(orientation="h", y=1.13, x=0, yanchor="bottom"),
                                     margin=dict(l=65, r=45, b=65, t=80))
            for update, scale, limits in ((result.update_xaxes, xscale, xlim), (result.update_yaxes, yscale, ylim)):
                if scale is not None:
                    update(type=scale, row=row, col=col)
                if limits is not None:
                    update(range=np.log10(limits) if scale == "log" else limits, row=row, col=col)
            if figure_size is not None:
                result.update_layout(width=round(figure_size[0] * 100), height=round(figure_size[1] * 100))
            if style is not None:
                result.update_layout(style)
            if save_as is not None:
                if Path(save_as).suffix.lower() in (".html", ".htm"):
                    result.write_html(save_as, auto_play=False)
                else:
                    result.write_image(save_as)
            if show:
                result.show()
            return result
        return wrapped
    return decorate


def plot_polygon(*, figure, polygon, label="Glass", facecolor=GLASS, alpha=0.65, **kwargs):
    """Append one selectable trace for a polygon in meters, including holes and disconnected pieces."""
    if polygon.is_empty:
        return
    horizontal, vertical = [], []
    for part in getattr(polygon, "geoms", (polygon,)):
        # Plotly fills compound paths using winding. Holes need opposite orientation.
        part = orient(part, sign=1)
        for ring in (part.exterior, *part.interiors):
            x, y = ring.xy
            horizontal.extend(np.asarray(x) * 1e6)
            vertical.extend(np.asarray(y) * 1e6)
            horizontal.append(None)
            vertical.append(None)
    figure.add_scatter(x=horizontal, y=vertical, mode="lines", name=label, fill="toself",
                       fillcolor=facecolor, opacity=alpha, line=dict(color="#21789b", width=1.3, simplify=False),
                       hovertemplate=POSITION + "<extra>%{fullData.name}</extra>", **kwargs)


def index_map(*, grid, values, gamma=1, region=None, fractions=None, names=None):
    """Return a heatmap of (ny, nx) scalar indices or coverage with raw index hover values."""
    if not np.isfinite(gamma) or gamma <= 0:
        raise ValueError("gamma must be positive and finite")
    stops = np.linspace(0, 1, 101)
    colors = list(zip(stops, sample_colorscale("Viridis", stops**gamma)))
    options = dict(x=grid.x_vector * 1e6, y=grid.y_vector * 1e6, z=values, zsmooth=False,
                   colorscale=colors, colorbar=dict(title="Index"), name="Refractive index")
    hover = POSITION + "<br>n = %{z:.7f}"
    if fractions is not None:
        if region is None:
            dominant = fractions.argmax(axis=0)
            options.update(text=np.asarray(names)[dominant], customdata=fractions.max(axis=0))
            hover += "<br>Dominant: %{text}<br>Coverage: %{customdata:.2%}"
        else:
            index = names.index(region) if isinstance(region, str) else region
            options.update(z=fractions[index], zmin=0, zmax=1, customdata=values,
                           name=names[index], colorbar=dict(title="Fraction"))
            hover = POSITION + "<br>n = %{customdata:.7f}<br>%{fullData.name}: %{z:.2%}"
    return go.Figure(go.Heatmap(**options, hovertemplate=hover + "<extra></extra>"))


def panels(*, figures, titles):
    """Combine transverse plots in one row using common physical bounds in micrometers."""
    count = len(figures)
    result = make_subplots(rows=1, cols=count, subplot_titles=titles, horizontal_spacing=0.1 / count)
    bounds = []
    for column, figure in enumerate(figures, 1):
        for trace in figure.data:
            result.add_trace(trace, row=1, col=column)
            placed = result.data[-1]
            placed.showlegend = False
            if trace.type == "heatmap":
                bounds.append((trace.x[0], trace.x[-1], trace.y[0], trace.y[-1]))
            else:
                x = np.asarray(trace.x, dtype=float)
                y = np.asarray(trace.y, dtype=float)
                bounds.append((np.nanmin(x), np.nanmax(x), np.nanmin(y), np.nanmax(y)))
        result.update_yaxes(scaleanchor="x" if column == 1 else f"x{column}", row=1, col=column)
    if bounds:
        left, right, bottom, top = np.asarray(bounds).T
        for update, label, low, high in ((result.update_xaxes, "x", left.min(), right.max()),
                                         (result.update_yaxes, "y", bottom.min(), top.max())):
            margin = (high - low) * 0.045
            update(range=[low-margin, high+margin], title_text=f"{label} (µm)", constrain="domain", nticks=5)
    for column in range(2, count + 1):
        result.update_yaxes(title_text=None, showticklabels=False, row=1, col=column)
    result.update_layout(height=430, width=max(660, count * 315))
    return result
