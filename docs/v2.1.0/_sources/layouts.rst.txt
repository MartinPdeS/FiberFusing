Choose a layout and material
============================

Start with the same fiber definition for all three regular layouts.
The catalog stores layer radii in meters from the outer cladding inward.
The first layer has zero numerical aperture by convention.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle

   fiber = Fiber.from_catalog(name="SMF28")
   print(fiber.layers)
   ring = FiberBundle.circular(fiber=fiber, count=3, fusion_degree=0.4)
   row = FiberBundle.linear(fiber=fiber, count=3, fusion_degree=0.4)
   array = FiberBundle.hexagonal(
       center=fiber,
       surrounding=Fiber.from_catalog(name="HI1060"),
       rings=1,
       fusion_degree=0.4,
   )

.. list-table::
   :header-rows: 1
   :widths: 23 37 40

   * - Layout
     - Initial placement
     - Fusion rule
   * - Circular
     - Equal fibers on a ring
     - Geometric optimizer for positive fusion
   * - Linear
     - Equal fibers in a row
     - Same optimizer as the ring
   * - Hexagonal
     - One center and complete shells of 6, 12, … fibers
     - Contract pitch and restore the summed disk area
   * - Custom
     - Explicit center per fiber, unequal radii allowed
     - Same contraction rule as the hexagonal layout

A fusion degree of 0.4 has different meanings across these two model
families. For custom and hexagonal layouts the initial pitch multiplier is
:math:`1-0.25f`, or 0.9 here. A uniform dilation then restores area.
For a quantitative comparison use the final center coordinates in meters.

.. code-block:: python

   from scipy.spatial.distance import pdist

   for bundle in (ring, row, array):
       glass, centers = bundle.geometry
       print(len(centers), pdist(centers).min() * 1e6, "µm minimum spacing")

Define a custom fiber
---------------------

Each layer tuple contains the name, radius, and numerical aperture relative
to the preceding layer. The radii must decrease strictly. Use the same
cladding material for every fiber in a fused bundle.

.. code-block:: python

   small = Fiber(name="small", layers=(("cladding", 40e-6, 0), ("core", 3e-6, 0.12)))
   pair = FiberBundle(
       fibers=(fiber, small),
       positions=((-62.5e-6, 0), (40e-6, 0)),
       fusion_degree=0.3,
   )
   section = pair.rasterize(wavelength=1.55e-6, padding=10e-6)
   print(section.names)

If an inner layer lies outside the glass or overlaps another fiber's inner
layers, sampling raises an error. Check the positions, layer order, and
core scale. For a graded profile use :doc:`profiles` and the
:ref:`graded-index example <sphx_glr_gallery_extra_custom_graded_index_fiber.py>`.

Change wavelength without rebuilding the layout
--------------------------------------------------

At vacuum wavelength :math:`\lambda` the default silica model uses a
three-term Sellmeier expression over 0.21–3.71 µm. For each inner layer,
:math:`n_i^2=n_{i-1}^2+\mathrm{NA}_i^2`. Numerical apertures remain fixed.
For a constant outer index pass ``cladding=1.4444`` to ``Fiber.from_catalog``.
A lossless PyOptik material or a callable taking meters also works.

.. code-block:: python

   for wavelength_nm in (1310, 1490, 1550):
       section = array.rasterize(
           wavelength=wavelength_nm * 1e-9, resolution=350,
           padding=20e-6, method="conservative",
       )
       print(wavelength_nm, section.indices[section.names.index("0:core")])

Each bundle caches its most recent set of fractions. Keep the grid,
method and subcell count fixed to reuse them. A different wavelength
changes the material values. Storing every resulting dense index mesh can
still consume substantial memory.
