"""Linked Plotly views of longitudinal and transverse geometry."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def animate(*, figure, frames, labels, prefix):
    """Attach synchronized frame playback and a slider with physical labels."""
    figure.frames = frames
    steps = [
        dict(
            method="animate",
            label=label,
            args=[
                [frame.name],
                dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0)),
            ],
        )
        for frame, label in zip(frames, labels)
    ]
    figure.update_layout(
        sliders=[dict(currentvalue=dict(prefix=prefix), steps=steps, x=0.18, len=0.82, y=-0.08)],
        updatemenus=[
            dict(
                type="buttons",
                x=0,
                y=-0.08,
                xanchor="left",
                buttons=[
                    dict(
                        label="Play",
                        method="animate",
                        args=[
                            None,
                            dict(frame=dict(duration=180, redraw=True), fromcurrent=True, transition=dict(duration=0)),
                        ],
                    ),
                    dict(
                        label="Pause",
                        method="animate",
                        args=[[None], dict(mode="immediate", frame=dict(duration=0), transition=dict(duration=0))],
                    ),
                ],
            )
        ],
    )
    return figure


def linked_view(*, device, wavelength, count, resolution):
    """Return one linked scene, outline, radius graph and transverse index map."""
    figure = make_subplots(
        rows=2,
        cols=2,
        specs=[[{"type": "scene"}, {}], [{}, {}]],
        subplot_titles=["Glass and cutting plane", "Transverse geometry", "Radius ratio", "Refractive index"],
        horizontal_spacing=0.12,
        vertical_spacing=0.17,
    )
    surface = device.plot_3d(count=count, samples=96, show=False)
    for trace in surface.data:
        figure.add_trace(trace, row=1, col=1)
    extent = surface.layout.scene.yaxis.range[1]
    figure.update_scenes(
        xaxis_title="z (mm)",
        yaxis_title="x (µm)",
        zaxis_title="y (µm)",
        aspectmode="manual",
        aspectratio=dict(x=1.6, y=1, z=1),
        camera=dict(eye=dict(x=1.2, y=-2.3, z=1.2)),
        uirevision="fixed",
    )
    positions = np.unique(np.r_[np.linspace(0, device.length, count), device.breaks])
    dense = np.unique(np.r_[np.linspace(0, device.length, 301), device.breaks])
    figure.add_scatter(x=dense * 1e3, y=device.ratio(z=dense), mode="lines", name="Scale", row=2, col=1)
    frames = []
    start = len(figure.data)
    for index, z in enumerate(positions):
        bundle = device.at(z=z)
        mesh = bundle.rasterize(wavelength=wavelength, resolution=resolution, padding=extent * 1e-8)
        grid = mesh.coordinate_system
        traces = [
            go.Mesh3d(
                x=[z * 1e3] * 4,
                y=np.array([-1, 1, 1, -1]) * extent,
                z=np.array([-1, -1, 1, 1]) * extent,
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                color="#ec8542",
                opacity=0.35,
                name="Plane",
            ),
            go.Scatter(
                x=[z * 1e3],
                y=[float(device.ratio(z=z))],
                mode="markers",
                marker=dict(color="#ec8542", size=11),
                name="Position",
            ),
            go.Heatmap(
                x=grid.x_vector * 1e6,
                y=grid.y_vector * 1e6,
                z=mesh.mesh,
                zmin=mesh.indices.min(),
                zmax=mesh.indices.max(),
                colorscale="Viridis",
                colorbar=dict(len=0.42, y=0.2, title="n"),
            ),
            *bundle.plot(show=False).data,
        ]
        if not index:
            for trace, cell in zip(traces, [(1, 1), (2, 1), (2, 2)] + [(1, 2)] * (len(traces) - 3)):
                figure.add_trace(trace, row=cell[0], col=cell[1])
        frames.append(go.Frame(name=str(index), data=traces, traces=list(range(start, start + len(traces)))))
    figure.update_xaxes(title_text="z (mm)", row=2, col=1)
    figure.update_yaxes(title_text="Relative scale", row=2, col=1)
    for row, anchor in ((1, "x"), (2, "x3")):
        figure.update_xaxes(title_text="x (µm)", range=[-extent, extent], constrain="domain", row=row, col=2)
        figure.update_yaxes(title_text="y (µm)", range=[-extent, extent], scaleanchor=anchor, row=row, col=2)
    figure.update_layout(height=880, showlegend=False)
    return animate(figure=figure, frames=frames, labels=[f"{z * 1e3:.2f}" for z in positions], prefix="z (mm) ")
