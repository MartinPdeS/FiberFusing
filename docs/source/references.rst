.. _references:

Model and catalog references
============================

Fusion geometry
---------------

Suzanne Lacroix, François Gonthier, and Jacques Bures studied how fusion degree
and taper ratio affect symmetric two-fiber couplers. The paper develops the
cross-sectional geometry and then calculates supermodes and coupling. FiberFusing
uses the geometric construction to produce cross-sections for further analysis.
See `Modeling of symmetric 2 × 2 fused-fiber couplers, Applied Optics 33, 8361–8369 (1994)
<https://doi.org/10.1364/AO.33.008361>`_.

Catalog inputs
--------------

For the examples in this documentation, the bundled YAML records specify radii
in meters and layer numerical apertures. The profile workflow takes a cladding index from the caller. Bundles
evaluate the cladding material at the chosen vacuum wavelength. Inspect the records to reproduce a calculation or compare fibers
with different layer counts.

* `SMF28 catalog record <https://github.com/MartinPdeS/FiberFusing/blob/master/FiberFusing/fiber/fiber_files/SMF28.yaml>`_
* `F2028M21 catalog record <https://github.com/MartinPdeS/FiberFusing/blob/master/FiberFusing/fiber/fiber_files/F2028M21.yaml>`_
