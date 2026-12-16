Choose a cross-section and fit a design
=======================================

For several cores in an existing jacket use ``FiberBundle.multicore``.
For a fused assembly use ``linear``, ``circular`` or ``hexagonal``.
A fixed polygon already specifies the outer boundary, so fusion cannot
be varied on it. The template supplies inner layers and cladding material.

.. list-table::
   :header-rows: 1

   * - Goal
     - Example
     - Check before sampling
   * - Solid or hollow photonic crystal
     - :doc:`Lattice <gallery/structures/plot_lattice>`
     - Pitch exceeds the hole diameter and the jacket encloses every hole.
   * - Air cladding
     - :doc:`Thin webs <gallery/structures/plot_air_clad>`
     - Resolve the narrowest remaining glass bridge.
   * - Nested antiresonant tubes
     - :doc:`Nested walls <gallery/structures/plot_nested>`
     - Wall thickness and attachment geometry. Guidance needs a wave calculation.
   * - Flat sensing face
     - :doc:`Side polish <gallery/structures/plot_polished>`
     - Retain enough glass to contain the core.
   * - Polarization-maintaining layout
     - :doc:`PANDA rods <gallery/structures/plot_panda>`
     - Scalar index does not predict stress-induced birefringence.
   * - Imported section
     - :doc:`WKT polygon <gallery/structures/plot_polygon>`
     - Convert to Cartesian meters before specifying core centers.
   * - Photonic lantern
     - :doc:`Seven ports <gallery/structures/plot_lantern>`
     - Verify containment at intermediate slices and resolve each core.

Fit dimensions
--------------

.. literalinclude:: ../examples/inverse/plot_targets.py
   :language: python
   :start-at: from FiberFusing

``outer_diameter`` is the horizontal span. ``core_spacing`` is the minimum
pair distance. ``core_diameter`` uses the innermost layer of the first
fiber and the equivalent circular area. The glass filling fraction uses
the axis-aligned bounding rectangle. Hold orientation fixed when fitting.

The optimizer minimizes squared residuals divided by squared target
values, or by the supplied measurement variances. It uses exact scale
sensitivities and bounded numerical differences for fusion. User bounds
limit the dimensionless parameters. Pitch and core scale follow the waist
unless separately included. A design must satisfy the relative residual
tolerance and the resulting regions must be physically valid.

Check ``rank``, ``optimality`` and ``residuals`` as well as ``success``.
:doc:`An active bound can prevent a match <gallery/inverse/plot_bound>`.
Local standard errors assume independent measurement errors and full
rank away from active bounds. :doc:`Sample fabrication variation
<gallery/inverse/plot_tolerance>` to study a nonlinear tolerance budget.

Measure an image
----------------

Use :doc:`a transverse grayscale frame <gallery/inverse/plot_image>` with
calibrated square pixels. Choose thresholds from the intensity histogram.
The largest connected bright component represents the glass. Its filled
exterior yields an equivalent diameter. Smaller bright components inside
the glass identify cores. Shadows, merged cores and saturated pixels
can bias these measurements.

The origin is the center of the image. Positive y points up. Register
rotation and translation before :doc:`comparing the centers
<gallery/inverse/plot_registration>`. The comparison matches cores by
minimum total squared displacement. Its diameter uses equivalent outer
area, which can differ from horizontal span for asymmetric devices.
