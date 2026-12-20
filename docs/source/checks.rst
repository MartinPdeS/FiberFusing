Check a simulation before using it
==================================

Separate geometric invariants from optical accuracy. A conserved area
checks a drawing law. It does not show that an optical calculation
resolves the fields.

.. list-table::
   :header-rows: 1

   * - Observable
     - Reference and diagnostic
   * - Area of a circular core
     - :doc:`Exact disk area <gallery/validation/plot_waist_mesh>`. Repeat with a half-cell shift and inspect signed errors.
   * - Original material length
     - :doc:`Initial hot-zone length <gallery/fabrication/plot_volume>`. Relative tolerance 1e-10 for smooth double-precision test cases.
   * - Axial gradient
     - :doc:`Centered differences <gallery/validation/plot_gradient>`. Halving the step should initially reduce the error about fourfold.
   * - Center spacing
     - :doc:`Rotation <gallery/validation/plot_rotation>` preserves Euclidean distances. Changing fusion can change pitch.
   * - Dispersion
     - :doc:`Wavelength sweep <gallery/validation/plot_dispersion>` keeps the same material fractions.
   * - Interface index
     - :doc:`Mixed cells <gallery/validation/plot_interfaces>` use a scalar average of squared indices.
   * - Taper endpoint
     - :doc:`Published diameters <gallery/fabrication/plot_published>` constrain the ratio without identifying a unique fabrication history.

Compare the fundamental mode
-----------------------------

For a radial reference use a single concentric fiber. Set the surrounding
material to the cladding model in the Cartesian solve to approximate the
same exterior. Keep the 1550 nm vacuum wavelength fixed. This comparison
requires a PyFiberModes version with the unit-aware radial API and a
compatible SuPyMode checkout. Check their declared dependencies before
installation. If needed, run the two solvers separately.

.. code-block:: python

   from FiberFusing import Fiber
   from PyFiberModes.mode import LP01

   fiber = Fiber.from_catalog(name="SMF28")
   radial = fiber.to_pyfibermodes(wavelength=1.55e-6)
   print(radial.analysis.effective_index(mode=LP01))

.. code-block:: python

   import numpy as np
   from FiberFusing import Fiber, FiberBundle
   from SuPyMode import Boundaries, ModeSolver, ureg
   from SuPyMode.grid import FiniteDifference

   fiber = Fiber.from_catalog(name="SMF28")
   guide = FiberBundle.circular(fiber=fiber, count=1, background=fiber.cladding)
   for cells in (31, 51, 71):
       modes = ModeSolver(
           cross_section=guide, wavelength=1550*ureg.nm, grid=FiniteDifference(resolution=cells),
           boundaries=[Boundaries()], n_modes=1, n_extra_candidates=2,
           n_slices=2, slice_algorithm="linear", inverse_taper_ratio_end=0.99,
           auto_label=False,
       ).solve()
       print(cells, modes[0].beta.data[0]*1.55e-6/(2*np.pi))

A local run gave a radial effective index of 1.44749050.

.. list-table::
   :header-rows: 1

   * - Cells per axis
     - Cartesian effective index
     - Absolute difference
   * - 31
     - 1.44736405
     - 1.26 × 10⁻⁴
   * - 51
     - 1.44756843
     - 7.79 × 10⁻⁵
   * - 71
     - 1.44739972
     - 9.08 × 10⁻⁵

The error increases at the last refinement. These coarse grids establish
the scale of the discrepancy. They do not establish convergence. Repeat
with finer sampling and vary padding separately until changes are below
the error budget for the quantity of interest.

Reproduce performance measurements
------------------------------------

Run ``python benchmarks/geometry.py`` against the installed checkout.
The script reports quartiles over five repeats. It checks material
fractions and compares vectorized radius evaluation with building every
full section. Traced Python allocations exclude some native library
buffers. For large fields use :doc:`row tiles <gallery/validation/plot_tiles>`
and measure memory in the target application.
