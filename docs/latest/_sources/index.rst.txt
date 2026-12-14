.. title:: FiberFusing

.. image:: ../images/logo-light.svg
   :alt: FiberFusing — Optical fiber geometry
   :align: center
   :width: 520px
   :class: fiberfusing-home-logo only-light

.. image:: ../images/logo-dark.svg
   :alt: FiberFusing — Optical fiber geometry
   :align: center
   :width: 520px
   :class: fiberfusing-home-logo only-dark

Build fused-fiber cross-sections and sample their refractive index on a
two-dimensional Cartesian grid. A :class:`~FiberFusing.profile.Profile`
defines the cladding boundary and core positions. A
:class:`~FiberFusing.geometry.Geometry` combines that profile with catalog
layers and the surrounding medium.

.. figure:: /gallery/geometry/images/sphx_glr_plot_compare_fusion_001.png
   :alt: Three cross-sections on identical axes show the cores moving closer and the cladding becoming more compact as fusion increases.

   Three SMF28 fibers at the same physical scale. Core spacing is the shortest
   distance between modeled core centers. The colored regions identify materials.
   :ref:`Reproduce the comparison <sphx_glr_gallery_geometry_plot_compare_fusion.py>`.

.. grid:: 1 2 2 2
   :gutter: 3

   .. grid-item-card:: Get started
      :link: getting_started
      :link-type: doc

      Install the package and build a three-fiber ring.

   .. grid-item-card:: Follow the guide
      :link: guide
      :link-type: doc

      Read a mesh, check core resolution, and plot the results.

   .. grid-item-card:: Explore examples
      :link: gallery/index
      :link-type: doc

      Run scripts for rings, linear arrays, and catalog fibers.

   .. grid-item-card:: Look up the API
      :link: code
      :link-type: doc

      Find constructors, parameters, and return values.

.. toctree::
   :maxdepth: 2
   :hidden:

   Start <getting_started>
   Guide <guide>
   Examples <gallery/index>
   API <code>
   Resources <resources>
