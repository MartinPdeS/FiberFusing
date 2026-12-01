Working with the mesh
=====================

* :ref:`sphx_glr_gallery_extra_plot_index_cross_section.py` shows how to
  convert a physical position into a row of the mesh. The array uses
  ``mesh[y_index, x_index]``. The coordinate vectors give sample locations
  in meters and the array entries are dimensionless.
* :ref:`sphx_glr_gallery_extra_plot_catalog_comparison.py` compares two
  fibers with identical domain bounds, grid spacing, and cladding index.
* :ref:`sphx_glr_gallery_geometry_plot_fusion_sweep.py` measures core
  spacing and checks how core-area and centroid errors change with refinement.
  See :doc:`theory` for the fusion model and its area diagnostic.

.. toctree::
   :maxdepth: 1

   theory
   plotting
