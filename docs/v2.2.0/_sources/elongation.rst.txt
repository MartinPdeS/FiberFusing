Choose a longitudinal elongation profile
========================================

Suppose a 125 µm diameter fiber must reach a 25 µm diameter over 30 mm.
The radius ratio is 0.2. The linear and exponential laws give identical end faces
and different radii everywhere between them. The 30 mm is the **finished
transition length**. It does not specify how far to pull a stage.

.. figure:: /gallery/elongation/images/sphx_glr_plot_laws_001.png
   :alt: The exponential radius falls faster near the input than the linear radius, reaching 27.95 and 37.5 micrometers respectively at 15 millimeters.

   :doc:`Compare the radii interactively <gallery/elongation/plot_laws>`.
   At the midpoint the two profiles differ by about 9.55 µm in radius.

Choose a law
------------

Let :math:`t=z/L` for axial position :math:`0 \le z \le L`, and let
:math:`r=R(L)/R(0)`. For a self-similar draw the scale
:math:`s(z)=R(z)/R(0)` multiplies each transverse length.

.. list-table::
   :header-rows: 1
   :widths: 23 30 47

   * - Profile
     - Scale
     - Useful when
   * - ``"linear"``
     - :math:`1+(r-1)t`
     - The radius changes by a constant amount per millimeter.
   * - ``"exponential"`` (default)
     - :math:`r^t`
     - Each millimeter removes a constant fraction of the remaining radius.
   * - ``"cubic"``
     - Smoothstep
     - The radius slope must vanish at both ends.
   * - ``"quintic"``
     - Fifth-order smoothstep
     - The first two derivatives should vanish at the joins.
   * - ``"gaussian"``
     - Normalized Gaussian progress
     - Radius changes slowly at the input and most rapidly in the interior.
   * - ``"alpha"``
     - Variable hot-zone law
     - The hot-zone growth is known. See :doc:`fabrication`.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle

   fiber = Fiber.from_catalog(name="SMF28")
   bundle = FiberBundle.circular(fiber=fiber, count=1)
   for law in ("linear", "exponential"):
       device = bundle.taper(length=30e-3, waist_ratio=0.2, profile=law)
       middle = device.at(z=15e-3)
       print(law, round(62.5 * middle.scale, 2), "µm")

Inputs without units use meters. The scale of a pre-scaled bundle is
absolute relative to its original geometry. Divide a section's ``scale``
by ``device.bundle.scale`` to get its ratio relative to the transition input.

Find the steepest part
----------------------

The local logarithmic contraction rate :math:`g=-d\ln(s)/dz` is positive
for contraction and negative for expansion. For a linear taper it equals
:math:`(1-r)/(Ls)`. For an exponential taper it equals :math:`-\ln(r)/L`.

.. figure:: /gallery/elongation/images/sphx_glr_plot_laws_002.png
   :alt: The linear profile's contraction rate rises towards the waist while the exponential rate stays constant.

   With the same endpoints, the linear rate rises from 26.7 to 133.3 per
   meter. The exponential rate stays near 53.6 per meter.

:doc:`Double the transition length <gallery/elongation/plot_length>` to
halve the rate at each relative position. Whether light transfers between
modes also depends on the optical modes and their propagation constants.
Use :doc:`solvers` to investigate that question.

Estimate material elongation
-----------------------------

For constant density and no material loss, a short slice of the finished
device occupies the same volume as its original material. With initial
area :math:`A_0`, the initial material length is

.. math::

   L_0 = \int_0^L \frac{A(z)}{A_0}\,dz.

Under uniform scaling :math:`A(z)/A_0=s(z)^2`. This gives the following
estimates for a single transition.

.. list-table::
   :header-rows: 1

   * - Profile
     - Initial length
     - Extension :math:`L-L_0`
   * - Linear
     - 12.40 mm
     - 17.60 mm
   * - Exponential
     - 8.95 mm
     - 21.05 mm

:doc:`Integrate the glass volume <gallery/elongation/plot_material_stretch>`
and :doc:`check the actual polygon area <gallery/validation/plot_area>`.
If the cross-section changes shape, use its measured glass area excluding
holes. Inferring a heating zone, pull speed or time history needs a separate
process model.

Build a complete device
-----------------------

.. figure:: /gallery/elongation/images/sphx_glr_plot_waist_001.png
   :alt: Two 15 mm transitions join a straight 5 mm waist at one quarter of the input radius.

   :doc:`Assemble the three segments <gallery/elongation/plot_waist>`.
   Each segment has its own origin. Start the return at the waist and
   use the reciprocal ratio to recover the input dimensions.

Use ``waist_ratio=1`` for a constant scale and a value above one for
expansion. For smooth joins, :doc:`remap the axial coordinate
<gallery/elongation/plot_smooth_draw>`. The cubic example constructs a
sequence of sections. For the same law in a solver pass ``profile="cubic"``.
Compare :doc:`polynomial slopes <gallery/elongation/plot_polynomial>` and
:doc:`Gaussian contraction <gallery/elongation/plot_gaussian>`. For native
composition see :doc:`fabrication`.

When the cross-section changes
------------------------------

* :doc:`Set different cladding, core and pitch ratios <gallery/transitions/plot_scales>`
  to separate their contributions to the geometry.
* :doc:`Measure core spacing <gallery/validation/plot_pitch>` when fusion changes.
  The pitch multiplier alone omits the rearrangement of the centers.
* :doc:`Inspect a closing bore <gallery/transitions/plot_bore_closure>`
  or :doc:`change the core aspect ratio <gallery/transitions/plot_ellipticity>`.
* :doc:`Check grid resolution at the waist <gallery/validation/plot_waist_mesh>`
  before interpreting an index map.
