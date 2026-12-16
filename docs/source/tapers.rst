Follow a taper from input to waist
==================================

Choose :doc:`elongation` to compare radius laws and estimate material
extension. Open :doc:`three_d` to rotate a device and inspect its sections.

A call to ``bundle.taper`` describes one transition. Use ``Taper(bundle=bundle)`` for a :doc:`sequence <fabrication>`. ``at(z=...)`` returns a new bundle at
axial distance ``z`` between zero and the specified length. Start with
the seven-fiber ``bundle`` from :doc:`getting_started`.

.. code-block:: python

   import numpy as np

   device = bundle.taper(
       length=30e-3, waist_ratio=0.2, profile="exponential",
       fusion_degree=(0.4, 0.7), twist=np.pi / 6,
   )
   middle = device.at(z=15e-3)
   print(f"{middle.scale:.4f}", middle.fusion_degree, np.degrees(middle.angle))
   waist = device.at(z=30e-3)
   section = waist.rasterize(wavelength=1.55e-6, method="conservative")

.. figure:: /gallery/geometry/images/sphx_glr_plot_bundle_002.png
   :alt: Shared transverse axes at the input, midpoint, and waist show decreasing bundle diameter.

   All three sections use the same axes. At the midpoint the radial scale
   is √0.2 ≈ 0.4472, the fusion degree is 0.55 and the rotation is 15°.

.. figure:: /gallery/geometry/images/sphx_glr_plot_bundle_003.png
   :alt: The prescribed scale curves decay exponentially while fusion increases linearly.

   The cladding, core, and pitch scales coincide by default. Changing
   fusion also changes the underlying center positions.

Control each change independently
---------------------------------

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Parameter
     - Interpretation
   * - ``waist_ratio``
     - Final relative outer scale. A ratio of 0.2 gives 4% of the starting area for a fixed shape.
   * - ``core_ratio`` and ``pitch_ratio``
     - Independent final inner-layer and center-position scales. Both default to the waist ratio.
   * - ``profile``
     - For relative position t and endpoint ratio r, exponential gives :math:`r^t` and linear gives :math:`1+t(r-1)`.
   * - ``twist``
     - Total additional counterclockwise rotation in radians.
   * - ``ellipticity``
     - Vertical to horizontal inner-layer axis ratio. Axes stay aligned to the laboratory frame and the area is preserved.
   * - ``diffusion``
     - Final Gaussian width in meters. This smooths fractions within glass and approximates dopant spreading.
   * - ``collapse``
     - Fraction of each explicit bore radius removed before the overall taper scale is applied.

Close a capillary
-----------------

.. literalinclude:: ../examples/geometry/plot_bundle.py
   :language: python
   :start-at: tube = Fiber

.. figure:: /gallery/geometry/images/sphx_glr_plot_bundle_004.png
   :alt: An annulus contracts its outside radius as the central bore closes, ending in a solid disk.

   For a 60 µm outer radius and 40 µm bore, conservation of glass area
   gives a closed radius of approximately √(60² − 40²) = 44.72 µm.
   Here the waist ratio is one, so bore closure accounts for the change.

The bore schedule is prescribed. A sequence of sections supplies geometry
for subsequent calculations. It cannot determine a heating time or
predict transmission on its own. :ref:`Download the worked example <sphx_glr_gallery_geometry_plot_bundle.py>`.
