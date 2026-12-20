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
     - Bundle with ordered material regions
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

.. _material-regions:

Read material boundaries without a grid
---------------------------------------

Use :meth:`~FiberFusing.bundle.FiberBundle.material_regions` to evaluate
the lossless indices at a vacuum wavelength. Each
:class:`~FiberFusing.bundle.MaterialRegion` combines a name, an index and
a polygon in metres. The background covers the whole plane and has no
polygon. Later entries take priority where regions overlap.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle

   bundle = FiberBundle.circular(fiber=Fiber.from_catalog(name="SMF28"), count=1)
   regions = bundle.material_regions(wavelength=1.55e-6)
   for region in regions:
       print(region.name, region.index)

   core = next(region for region in regions if region.name == "0:core")
   x, y, rx, ry = core.ellipse
   print(f"Core semiaxes in µm = {rx * 1e6:.2f}, {ry * 1e6:.2f}")

For this circular core both semiaxes are 4.10 µm. A polygon without an
analytical ellipse has ``ellipse=None``. The cladding polygon includes
the cores, so adding the raw polygon areas would count the cores twice.
Use :doc:`sampling` for cell fractions or a diffused index profile.
The continuous regions describe the materials before diffusion.

SuPyMode
--------

SuPyMode 3 accepts a FiberFusing bundle and its longitudinal taper
directly. The grid controls how the solver represents the materials. Solve
the full range of inverse taper ratios first, then supply the physical
distance law when propagating the launch.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle
   from SuPyMode import Boundaries, ModeSolver, ureg
   from SuPyMode.grid import FiniteDifference

   fiber = Fiber.from_catalog(name="SMF28")
   bundle = FiberBundle.circular(fiber=fiber, count=1)
   taper = bundle.taper(length=50e-6, waist_ratio=0.97, profile="exponential")
   solver = ModeSolver(
       cross_section=bundle,
       wavelength=1550 * ureg.nanometer,
       grid=FiniteDifference(resolution=41),
       boundaries=[Boundaries()],
       n_modes=1,
       n_extra_candidates=2,
       inverse_taper_ratio_end=0.97,
       n_slices=3,
       slice_algorithm="linear",
       auto_label=False,
   )
   modes = solver.solve()
   result = modes.propagate(taper=taper, launch=modes[0])
   print(result.total_power[-1])

This single-mode example checks power conservation. A multimode calculation
is needed for power transfer. SuPyMode 3 supports compound devices and analytical gradients through uniform scaling.
For example, replace the taper above with
``bundle.pull(heating_length=1e-3, stretching_length=40e-6)``. Changing twist, core and pitch ratios
independently, fusion, bore closure or diffusion requires a different
modal basis. See :doc:`elongation` for the rate used in propagation.

The finite-difference grid averages relative permittivity over Cartesian
cells. To inspect triangles fitted to the same boundaries, install the
SuPyMode FEM extra and reuse the full-domain solver above.

.. code-block:: python

   from dataclasses import replace
   from SuPyMode.grid import FiniteElement

   grid = FiniteElement(resolution=81, padding=10 * ureg.micrometer, refinement_levels=1)
   preview = replace(solver, grid=grid).build_grid()
   print(preview.n_elements, preview.element_index.shape)
   preview.plot(show_grid=True)

The preview has one refractive index per triangle. Padding extends each
side of the domain. The fitted solver requires zero field on its outer
boundary. Diffused bundles require finite differences.

This small run checks the interface. Refine both the transverse grid
and the slice count before reporting mode values. If importing SuPyMode
fails on ``Taper``, check that its native extensions match its Python sources.

Scan a two-mode splitting
~~~~~~~~~~~~~~~~~~~~~~~~~

For two resolved supermodes the half-beat length is the ratio of pi to
the magnitude of their propagation constant difference. To search a
bounded pitch interval with a solver configured for two modes, use
``optimize_coupling``. This scan minimizes the absolute error among the
sample points. It does not predict total transferred power.

.. code-block:: python

   from dataclasses import replace
   from FiberFusing import optimize_coupling

   pair = FiberBundle.linear(fiber=fiber, count=2, fusion_degree=0.4,
                             scale=0.15, pitch_scale=0.15, core_scale=0.15)
   pair_solver = replace(solver, cross_section=pair, n_modes=2, n_extra_candidates=4)
   report = optimize_coupling(solver=pair_solver, parameter="pitch_ratio",
                              bounds=(0.9, 1.0), target_length=1.23e-3, samples=3)
   print(report["parameter"], report["lengths"])

Track mode identity under refinement. Near degeneracies a small error
in either propagation constant can dominate the splitting.
See :doc:`checks` for a radial reference calculation.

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
