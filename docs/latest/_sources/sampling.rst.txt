Choose a sampling method
========================

Choose the representation first. For a solver that fits triangles to
material boundaries, pass the bundle directly or use the
:ref:`ordered material regions <material-regions>`. For a Cartesian array,
call ``bundle.rasterize`` with a sampling method below.

A curved boundary can cut a cell even when the cell center lies outside
the glass. Choose the approximation based on the observable you need.

.. list-table::
   :header-rows: 1
   :widths: 26 39 35

   * - ``method``
     - What each cell records
     - When to use it
   * - ``"binary"``
     - One region selected at the center
     - Fast previews and discrete labels
   * - ``"supersampling"``
     - Mean over ``samples`` points per axis, four by default
     - Approximate fractional coverage with a tunable cost
   * - ``"conservative"``
     - Polygon intersection area divided by cell area
     - Small cores, area budgets, and partially filled cells

.. figure:: /gallery/geometry/images/sphx_glr_plot_sampling_001.png
   :alt: The binary approximation has a stepped edge while the overlap calculation assigns partial coverage.

   A core of radius 4.1 µm centered at (0.35, −0.2) µm on a 1.25 µm grid.
   Each square shows one cell. The same calculation gives different binary
   errors when the center moves.

.. figure:: /gallery/geometry/images/sphx_glr_plot_sampling_002.png
   :alt: Logarithmic plot of area error against core offset over one cell spacing for all three methods.

   Conservative integration follows the polygon. Its small residual against
   a circle comes from the 1024 straight segments used for bundle cores.
   :ref:`Run the offset sweep <sphx_glr_gallery_geometry_plot_sampling.py>`.

Read the arrays
---------------

Starting with ``section`` from :doc:`getting_started`, check the fraction
sum and reconstruct the relative permittivity.

.. code-block:: python

   import numpy as np

   fractions = section.material_fractions
   print(fractions.shape, section.names)
   np.testing.assert_allclose(fractions.sum(axis=0), 1.0, atol=1e-12, rtol=0)
   epsilon_r = np.einsum("i,iyx->yx", section.indices**2, fractions)
   np.testing.assert_allclose(epsilon_r, section.permittivity)
   np.testing.assert_allclose(np.sqrt(epsilon_r), section.mesh)

The seven-fiber example produces nine regions, including background and
cladding. ``fractions[i, row, column]`` belongs to ``section.names[i]``.
The center of that cell lies at ``grid.x_vector[column]`` and
``grid.y_vector[row]``. Values of ``grid.dx`` and ``grid.dy`` are in meters.
Each edge cell extends half a step beyond its center.

The scalar mixture uses :math:`\epsilon_r=\sum_i f_i n_i^2`. If a
vector solver applies a different rule at interfaces, pass the fractions
and indices to that rule. ``material_ids`` chooses the largest fraction
and breaks ties in region order. It discards subcell information.

Control the domain
------------------

Supply a fixed grid to compare multiple layouts at the same physical
coordinates. This overrides ``resolution`` and ``padding`` on a bundle.
A crop only measures the area inside the sampled window.

.. code-block:: python

   from FiberFusing.coordinate_system import CoordinateSystem

   window = CoordinateSystem(
       nx=161, ny=121, x_min=-8e-6, x_max=8e-6, y_min=-6e-6, y_max=6e-6,
   )
   detail = bundle.rasterize(wavelength=1.55e-6, grid=window, method="conservative")
   assert detail.mesh.shape == (121, 161)

For a convergence study, hold the window fixed, double the number of
intervals on each axis, and compare the final observable. Repeat with
larger padding to separate domain truncation from discretization error.
Check the actual modal index or coupling coefficient if that is the goal.

Memory for the dense float64 fractions alone is
:math:`8 N_{\rm regions} N_y N_x` bytes. Nine regions on a 350 × 350 grid
use about 8.4 MiB. Allow additional space for masks and computed arrays.
