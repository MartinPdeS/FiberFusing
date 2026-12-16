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

From fibers to a mesh
=====================

Start with a catalog fiber, arrange the cores, and calculate the refractive
index across the glass. Follow a single core from its physical radius to
the fraction of each grid cell it occupies.

.. figure:: /gallery/geometry/images/sphx_glr_plot_sampling_001.png
   :alt: Three estimates of the same circular core on a square grid. Fractional coverage captures the curved boundary.

   An 8.2 µm core spans fewer than seven cells here. The orange circle shows
   the target boundary. :ref:`Compare the methods <sphx_glr_gallery_geometry_plot_sampling.py>`.

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Build your first mesh
      :link: getting_started
      :link-type: doc

      Place six HI1060 fibers around an SMF28 core and verify its area.

   .. grid-item-card:: Choose a sampling method
      :link: sampling
      :link-type: doc

      Compare binary masks, subcells, and overlap fractions on a fixed grid.

   .. grid-item-card:: Design a taper
      :link: tapers
      :link-type: doc

      Change pitch, twist, and bore radius along a 30 mm transition.

   .. grid-item-card:: Connect an optical solver
      :link: solvers
      :link-type: doc

      Match axes, units, and material conventions across three solvers.

.. seealso::

   :ref:`Rotate a 3D taper and explore a fusion slider <sphx_glr_gallery_geometry_plot_interactive.py>`
   or :doc:`export interactive figures <plotting>`.

Which geometry should I use?
----------------------------

Use :class:`~FiberFusing.bundle.FiberBundle` for catalog-based step-index
bundles and wavelength sweeps. For control over individual layers, a fixed
cladding index, or the optimizer residual, follow the
:doc:`profile workflow <profiles>`. Both paths can return a
:class:`~FiberFusing.sampling.CrossSection` for piecewise constant indices.

.. figure:: /gallery/geometry/images/sphx_glr_plot_compare_fusion_001.png
   :alt: Three SMF28 rings on identical axes show decreasing core spacing as fusion increases.

   The same three fibers at different fusion degrees.
   :ref:`Reproduce this sweep <sphx_glr_gallery_geometry_plot_compare_fusion.py>`.

.. toctree::
   :maxdepth: 2
   :hidden:

   Start <getting_started>
   Guide <guide>
   Examples <gallery/index>
   API <code>
   Resources <resources>
