Build your first mesh
=====================

How much of a seven-fiber bundle belongs to its central core? Build the
cross-section, measure the core from the sampled grid, and check the result
against its catalog radius. This example needs only FiberFusing and its
standard dependencies.

Install and check the import
----------------------------

Use Python 3.10 or later. To install a published release, run

.. code-block:: console

   $ python -m pip install FiberFusing
   $ python -c "from FiberFusing import FiberBundle"

If the installed release predates ``FiberBundle``, run
``python -m pip install -e .`` from the checkout containing these examples.
For a release with the profile API, see :doc:`profiles`.

Build and measure
-----------------

The central SMF28 fiber has a 4.1 µm core radius. Six HI1060 fibers
surround it. They share the default fused-silica cladding. Specify lengths
in meters and use the vacuum wavelength, here 1550 nm.

.. literalinclude:: ../examples/geometry/plot_quickstart.py
   :language: python
   :start-at: from FiberFusing

.. code-block:: text

   (350, 350)
   Center core area = 52.810 µm²

The first dimension counts rows along y, the second columns along x.
``0:core`` identifies the center fiber's core. The outer six cores have
the same numerical aperture, so selecting pixels by refractive index alone
would count more than one core. The region name isolates the one we want.

As a check, :math:`\pi(4.1\,\mu\mathrm{m})^2` gives 52.810 µm² to three
decimal places. The conversion from square meters to square micrometers
requires a factor of :math:`10^{12}`.

Inspect the result
------------------

.. code-block:: python

   print(section.names)
   print(section.indices)
   section.plot(show=False).savefig("bundle.png", dpi=180)

.. figure:: /gallery/geometry/images/sphx_glr_plot_bundle_001.png
   :alt: Index map of seven fused fibers in air, with a central SMF28 fiber and six HI1060 neighbors.

   The left panel shows the whole bundle. The right panel zooms into
   the outlined window and narrows the color scale to show the core.
   :ref:`Reproduce both panels <sphx_glr_gallery_geometry_plot_bundle.py>`.

:ref:`Download the calculation <sphx_glr_gallery_geometry_plot_quickstart.py>`
or continue to :doc:`sampling` to see how grid alignment changes the estimate.
