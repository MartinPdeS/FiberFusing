Inspect a taper in 3D
=====================

.. figure:: /gallery/three_d/images/sphx_glr_plot_twisted_pair_001.png
   :alt: Orange and green core paths exchange positions inside a transparent two-lobed glass surface.

   :doc:`Open the interactive 3D view <gallery/three_d/plot_twisted_pair>`.
   Drag to rotate, scroll to zoom and double-click a legend entry to
   isolate a core. The first core starts on the negative x side.

Reproduce the view
------------------

.. literalinclude:: ../examples/three_d/plot_twisted_pair.py
   :language: python
   :start-at: import numpy
   :end-at: device.plot_3d

The horizontal axis follows the device in millimeters. The transverse
coordinates are in micrometers. The surface joins sampled cladding
boundaries. Each colored line follows a center, so its width carries
no information about core size or optical power. The display exaggerates
the transverse dimensions. Read coordinates from hover labels before
estimating an angle or distance.

Check what the camera hides
---------------------------

.. figure:: /gallery/three_d/images/sphx_glr_plot_twisted_pair_002.png
   :alt: Input, midpoint and output sections show a core pair rotating from horizontal through vertical and back.

   The middle section is rotated by 90 degrees. Both end sections look
   horizontal, even though the fibers have exchanged sides.

.. list-table::
   :header-rows: 1
   :widths: 28 72

   * - Control
     - What to check
   * - ``count``
     - Axial sections, including both ends. Double the interval count
       if winding center lines look angular. Try 33 and 65 for a full turn.
   * - ``samples``
     - Boundary points per ring in each section. Increase this to resolve
       a narrow neck or a curved bore.
   * - ``opacity``
     - Glass transparency between zero and one. Reduce it to reveal
       an internal path. It has no effect on the calculated geometry.

Try :doc:`a full turn with seven cores <gallery/three_d/plot_seven_cores>`
or :doc:`an offset hollow capillary <gallery/three_d/plot_capillary>`.
For disconnected glass or a hole that disappears, use
``device.plot_cross_sections(count=5)``. The 3D surface requires one
connected glass polygon with unchanged hole count throughout the transition.

Save an interactive file
-------------------------

.. code-block:: python

   figure = device.plot_3d(count=41, samples=128, show=False)
   figure.write_html("twisted-pair.html", include_plotlyjs=True)

This HTML file includes Plotly and can be opened offline. If your browser
disables WebGL, use the transverse sections or the static previews here.
For publication figures see :doc:`plotting`.
