Interactive plots and export
============================

Plot methods return a Plotly ``Figure``. Drag to zoom on a transverse
section, double-click to reset the view, and click a legend item to hide
or restore a layer. In a notebook, use ``show=False`` and display the
returned figure once.

Inspect a boundary
------------------

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle

   bundle = FiberBundle.hexagonal(
       center=Fiber.from_catalog(name="SMF28"),
       surrounding=Fiber.from_catalog(name="HI1060"),
       rings=1,
       fusion_degree=0.4,
   )
   section = bundle.rasterize(
       wavelength=1.55e-6, resolution=350, padding=20e-6, method="conservative",
   )
   figure = section.plot(region="0:core", xlim=(-8, 8), ylim=(-8, 8), show=False)
   figure.show()

Hover over a boundary cell to read its refractive index and the fraction
occupied by the selected core. With no ``region``, the heatmap shows the
index and reports the dominant region and its coverage. ``gamma`` changes
the color scale only. All transverse Plotly axes use micrometers. The
arrays in ``section.coordinate_system`` still use meters.

Use a slider or rotate a device
-------------------------------

.. code-block:: python

   import numpy as np

   bundle.plot_fusion(degrees=[0.1, 0.3, 0.5, 0.7])
   device = bundle.taper(length=30e-3, waist_ratio=0.25, twist=np.pi)
   figure = device.plot_3d(count=31, theme="dark", show=False)
   figure.write_html("device.html")

The slider displays precomputed geometries. It leaves the original bundle
unchanged. For expensive layouts, start with a short list of fusion degrees.
The 3D surface uses sampled boundaries and lines through core centers.
Its axial coordinate is in millimeters and its transverse dimensions are
exaggerated. Use enough sections to resolve the twist. For disconnected
glass or changing hole counts use ``device.plot_cross_sections(count=3)``.
See :doc:`three_d` for sampling and camera controls.
:ref:`Try both interactive views <sphx_glr_gallery_geometry_plot_interactive.py>`.

Combine views
-------------

.. code-block:: python

   from plotly.subplots import make_subplots

   comparison = make_subplots(cols=2, subplot_titles=["Layout", "Index"])
   bundle.plot(figure=comparison, row=1, col=1, show=False)
   section.plot(figure=comparison, row=1, col=2, show=False)
   comparison.update_layout(height=480, showlegend=False)
   comparison.show()

Single transverse views can share a Plotly figure. For a profile and
index side by side, ``geometry.plot()`` already creates both panels.
Use ``theme="light"`` or ``theme="dark"`` for a standalone figure. A
``style`` dictionary accepts Plotly layout properties.

Save and share
--------------

Standalone HTML includes Plotly.js and works offline. Use
``save_as="bundle.html"`` to save directly from a plot call. To export a
slider without advancing the frames on load, use
``figure.write_html("fusion.html", auto_play=False)``.

For PNG, PDF, or SVG output, install the optional export dependencies
and make Chrome or Chromium available to Kaleido.

.. code-block:: console

   $ python -m pip install "FiberFusing[export]"

.. code-block:: python

   figure = bundle.plot(show=False)
   figure.write_image("bundle.svg")
   figure.write_image("bundle.png", width=1200, height=800, scale=2)

Migrating existing scripts
--------------------------

.. list-table::
   :header-rows: 1

   * - Previous code
     - Plotly equivalent
   * - ``axes=ax``
     - ``figure=fig, row=1, col=1`` with ``make_subplots``
   * - ``fig.savefig("mesh.png")``
     - ``fig.write_image("mesh.png")``
   * - ``ax.set_xlim(-5e-6, 5e-6)`` for meter coordinates
     - ``fig.update_xaxes(range=[-5, 5])`` in micrometers
   * - ``fig.tight_layout()``
     - ``fig.update_layout(margin=dict(l=60, r=40, t=80, b=60))``

``show=False`` still suppresses display. ``figure_size=(9, 4)`` maps to
900 × 400 pixels. Prefer ``style={"width": 900, "height": 400}`` for
explicit pixel sizes.
