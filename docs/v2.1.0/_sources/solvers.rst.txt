Connect an optical solver
=========================

Install the solver you plan to use separately. All three examples use a
vacuum wavelength of 1550 nm. Keep the solver wavelength consistent with
the wavelength used to evaluate the refractive indices.

.. list-table::
   :header-rows: 1

   * - Solver
     - Input from FiberFusing
     - Domain
   * - PyFiberModes
     - Concentric step-index layers
     - Isolated, radially symmetric fiber
   * - SuPyMode
     - Sampled index and coordinate vectors
     - Transverse mode calculation
   * - LightWave2D
     - Lossless relative-permittivity component
     - Two-dimensional field plane

PyFiberModes
------------

Use the radial model to check an isolated fiber before interpreting a
multicore calculation. By default the outermost layer extends to infinity.
Pass ``air=True`` to keep a finite cladding and surround it with air.

.. code-block:: python

   from FiberFusing import Fiber
   from PyFiberModes.mode import LP01

   fiber = Fiber.from_catalog(name="SMF28")
   radial = fiber.to_pyfibermodes(wavelength=1.55e-6)
   print(radial.analysis.effective_index(mode=LP01))

The default silica model gives an LP01 effective index near 1.44749
for this example. Compare with a sufficiently padded isolated core and
the same cladding convention. This reference does not include neighbor coupling.

SuPyMode
--------

Pass the adapted cross-section to ``ModeSolver``. Its resolution controls
the number of transverse samples. The solver's taper ratios govern the
subsequent calculation independently of any FiberFusing taper schedule.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle
   from SuPyMode import Boundaries, ModeSolver, ureg

   fiber = Fiber.from_catalog(name="SMF28")
   bundle = FiberBundle.circular(fiber=fiber, count=1)
   cross_section = bundle.to_supymode(wavelength=1.55e-6, padding=10e-6)
   solver = ModeSolver(
       cross_section=cross_section,
       wavelength=1550 * ureg.nanometer,
       resolution=81,
       boundaries=[Boundaries()],
       n_modes=1,
       n_extra_candidates=2,
       inverse_taper_ratio_end=0.97,
       n_slices=3,
       slice_algorithm="linear",
       auto_label=False,
   )
   modes = solver.solve()

This small run checks the interface. Refine both the transverse grid
and the slice count before reporting mode values. If importing SuPyMode
fails on ``Taper``, check that its native extensions match its Python sources.

LightWave2D
-----------

The adapter centers the geometry on the simulation grid and transposes
the relative permittivity from ``(ny, nx)`` to ``(nx, ny)``. Add it first
because it fills the entire domain. Later components can overlay it.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle
   from LightWave2D.experiment import Experiment
   from LightWave2D.grid import Grid
   from TypedUnit import ureg

   grid = Grid(
       resolution=2 * ureg.micrometer,
       size_x=160 * ureg.micrometer,
       size_y=180 * ureg.micrometer,
   )
   bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
   experiment = Experiment(grid=grid)
   experiment.components.append(bundle.to_lightwave2d(grid=grid, wavelength=1.55e-6))
   print(experiment.get_epsilon().shape)

The output shape is ``(80, 90)``. This coarse grid illustrates axis
order only. Resolve the shortest in-material wavelength before running
a field simulation. The adapter freezes dispersion at the chosen wavelength.
The plane cuts across the fiber axis, so propagation in this plane cannot
represent longitudinal fiber transmission.

For a solver without a direct adapter, :doc:`export an array archive <resources>`.
