Working with the mesh
=====================

Locate a cut through a core
---------------------------

A small core can disappear from a line cut simply because the cut passes beside
it. Starting with the three-fiber ``profile`` and ``geometry`` from
:doc:`getting_started`, select the upper core and find the nearest sampled row.

.. code-block:: python

    import numpy as np

    core = max(profile.cores, key=lambda point: point.y)
    grid = geometry.coordinate_system
    row = np.argmin(np.abs(grid.y_vector - core.y))
    x_um = grid.x_vector * 1e6
    index_along_x = geometry.mesh[row, :]
    print(f"Cut at y = {grid.y_vector[row] * 1e6:.2f} µm")
    print(np.unique(index_along_x))

Each value in ``index_along_x`` belongs to the corresponding position in
``x_um``. Holding the column fixed instead gives a vertical cut. Use the
coordinate vectors even on a square array because x and y can cover different
physical distances.

.. figure:: /gallery/extra/images/sphx_glr_plot_index_cross_section_001.png
   :alt: A horizontal index plateau centered at x equals 8 micrometers on a cut at y equals minus 6 micrometers.

   In this single-fiber example the core is deliberately displaced to
   (8, −6) µm. The plateau marks the 8.2 µm core diameter. Both ends of the
   cut lie inside the cladding, so air never appears on the trace.
   :ref:`Run the offset-core example <sphx_glr_gallery_extra_plot_index_cross_section.py>`.

Choose a resolution for the quantity you need
---------------------------------------------

At fusion degree 0.4, the SMF28 core diameter spans about 2.7 sample intervals
along y on a 101 × 101 grid covering the ring. Counting core pixels there gives
a worst-case core-area error of 16.44% across the three cores. On a 501 × 501
grid over the same domain, the diameter spans about 13.4 y intervals and the
worst area error falls to 0.86%.

.. figure:: /gallery/geometry/images/sphx_glr_plot_fusion_sweep_002.png
   :alt: Three pixel masks of the same upper core at increasing resolution with its circular outline overlaid.

   Blue cells have the core index. The outline shows the catalog radius
   of 4.1 µm around the modeled center. All panels show the same 14 µm window
   cut from the full mesh.

To repeat this check, multiply the number of samples in a core by
``grid.dx * grid.dy`` and compare with its circular area. For core position,
compare the mean x and y of those samples with the modeled center. Refine the
grid until the error for your observable is small enough. Individual steps can
move boundary samples into or out of the core. The
:ref:`fusion sweep <sphx_glr_gallery_geometry_plot_fusion_sweep.py>` computes both errors.

Compare different layer designs
-------------------------------

Keep the cladding index, bounds, and resolution fixed when comparing catalog
fibers. SMF28 has one core layer. F2028M21 adds an inner cladding of radius
8.8 µm around a 1.4 µm core. Its smaller core needs finer sampling to recover
the width of the central plateau.

.. figure:: /gallery/extra/images/sphx_glr_plot_catalog_comparison_001.png
   :alt: SMF28 shows one radial index step and F2028M21 shows two on a common distance axis.

   Moving outward from the center, each step marks a material boundary.
   Both fibers reach the same supplied outer cladding index of 1.4444.
   :ref:`Run the catalog comparison <sphx_glr_gallery_extra_plot_catalog_comparison.py>`.

.. toctree::
   :maxdepth: 1

   theory
   plotting
