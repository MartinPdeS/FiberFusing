.. _theory:

Theoretical background
======================


From fusion degree to core spacing
----------------------------------

For a regular ring or row in the initial arrangement, two adjacent fibers of radius :math:`R` touch at
a center separation of :math:`2R`. For a dimensionless fusion degree
:math:`f` between zero and one, the model scales the center positions by

.. math::

   s(f) = 1 - (2 - \sqrt{2})f.

At :math:`R = 62.5` µm and :math:`f = 0.4`, neighboring fiber centers are
therefore about 95.7 µm apart before the core-position optimization. The
three-fiber ring ends with about 97.3 µm between shifted cores. Use
``profile.cores`` when placing optical layers or measuring final core spacing.

Cladding area conservation
--------------------------

Fusion moves equal-radius fiber centers closer together, then optimizes the
virtual connections to restore the summed area of the original fiber polygons.
Circle boundaries are polygonal approximations. On a circle, ``resolution`` is the
number of segments per quadrant (passed to Shapely as ``quad_segs``).

After adding fused structures, inspect ``profile.fusion_diagnostics``. Each entry
contains ``area_residual`` (absolute area error in squared geometry units) and
``relative_area_residual`` (absolute error divided by the original polygon-area
sum). ``FiberLine`` and ``FiberRing`` expose these same attributes after
``compute_optimal_structure()``. These diagnostics measure conservation of polygon area. Experimental
agreement and error against analytical circles require separate checks.
Optimizer failure or nonfinite results raise ``RuntimeError``. A failed assembly
is not appended to a profile. Solver success alone does not impose a universal
residual threshold, so applications should check the reported relative error
against their required accuracy.

Moving a finished profile
-------------------------

Profile rotation uses degrees about the origin. Translation and rotation move
both nominal and shifted cores exactly once and preserve areas. Position scaling
moves fiber centers about the origin while retaining fiber radii. It recomputes
fused connections and optimized cores. Previously randomized offsets are reset
for fused assemblies. Failed recomputation leaves the original profile intact.
Cached unions are invalidated after profile edits. Modify profiles through their
methods to keep cached geometry consistent.

``randomize_core_positions(factor, seed=42)`` draws independent uniform shifts
per coordinate in ``[-factor, factor]`` around the nominal core. Alternatively,
pass a NumPy ``Generator`` using ``rng=``. Nominal cores remain unchanged, repeated
calls replace the previous offsets, and zero leaves existing shifted
cores unchanged. This replaces the former positive-only, global-RNG behavior.
Use the same coordinate units for the factor and geometry.

Sampling the optical layers
---------------------------

Raster masks approximate the polygon on the supplied sampling grid. Refine the
grid to assess discretization error. Individual refinements need not improve
monotonically because boundary pixels change discretely.

The :ref:`sphx_glr_gallery_geometry_plot_fusion_sweep.py` example tracks
nearest-neighbor spacing and cladding area conservation independently. Its
mesh refinement table compares each rasterized SMF28 core to the catalog
radius and modeled core position. Use the errors for the observable of
interest when selecting a grid resolution.

``Geometry.from_profile`` uses the fused profile as the outer cladding
and places the remaining catalog layers at the shifted core positions.
Set the profile refractive index before construction. Catalog radii are
in meters and refractive indices are dimensionless.

Experimental interface relaxation
-----------------------------------

The default ``model="geometric"`` ends after layout construction. Two
optional models evolve the boundary of one connected polygon while
holding the core positions fixed. Both discretize the outer boundary
with 256 points and each cavity with 48 points. Each step rescales the
polygon to correct area drift. Small features can be lost when resampling.

* ``surface_energy`` moves vertices in the direction of decreasing
  perimeter. With constant surface tension this reduces the interfacial
  energy per unit length. The iteration count has no physical time unit.
* ``viscous`` evaluates a planar Stokes single-layer approximation for
  equal viscosities on either side of the interface. Specify surface
  tension in N/m, viscosity in Pa s, duration in seconds and a positive
  integer step count. The nominal time increment is duration divided by steps.

.. code-block:: python

   from dataclasses import replace
   from FiberFusing import Fiber, FiberBundle

   fiber = Fiber.from_catalog(name="SMF28")
   pair = FiberBundle(
       fibers=(fiber, fiber), positions=((-60e-6, 0), (60e-6, 0)), fusion_degree=0.4,
   )
   for model in ("geometric", "surface_energy", "viscous"):
       trial = replace(pair, model=model, steps=20, tension=0.3, viscosity=1e6, duration=1.0)
       shape, centers = trial.geometry
       print(model, shape.area * 1e12, "µm²", shape.length * 1e6, "µm")

Compare the area and perimeter independently. Repeat the viscous calculation
with more steps at the same duration to test time discretization. A smaller
time step cannot recover missing spatial detail. Neither model includes axial
flow, a temperature field, gas pressure, or topology changes. Use :doc:`tapers`
for prescribed bore closure. The example parameters illustrate numerical
behavior and have no experimental calibration.
