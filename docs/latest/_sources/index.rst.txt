FiberFusing
===========

.. image:: _static/logo.png
   :alt: FiberFusing
   :width: 65%

Build fused-fiber cross-sections and sample their refractive index on a
two-dimensional Cartesian grid. A :class:`~FiberFusing.profile.Profile`
defines the cladding boundary and core positions. A
:class:`~FiberFusing.geometry.Geometry` combines that profile with catalog
layers and the surrounding medium.

Getting started
---------------

Install FiberFusing with Python 3.10 or later::

    python -m pip install FiberFusing

Open the `Colab notebook <https://colab.research.google.com/github/MartinPdeS/FiberFusing/blob/master/notebook.ipynb>`_
to explore in a browser.

Run :ref:`sphx_glr_gallery_geometry_plot_ring_3.py` to build a three-fiber
SMF28 ring and plot its mesh. Lengths in catalog examples are in meters.
Use :doc:`plotting` to save a figure or supply your own Matplotlib axes.

Working with the mesh
---------------------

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

   gallery/index
   theory
   plotting
   code
   references
