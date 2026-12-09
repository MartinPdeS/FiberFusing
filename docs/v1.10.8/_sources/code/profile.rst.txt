Profiles and catalog fibers
===========================

Use a profile to place the glass and set its refractive index before calling
:meth:`~FiberFusing.geometry.Geometry.from_profile`. In a fused assembly the
profile supplies the outer cladding. Use
:meth:`~FiberFusing.fiber.loader.FiberLoader.load_fiber` to load a standalone
fiber with its catalog layers.

.. autoclass:: FiberFusing.profile.Profile
   :members: add_structure, add_single_fiber, cores, fusion_diagnostics, randomize_core_positions

.. autoclass:: FiberFusing.profile.StructureType
   :members: CIRCULAR, LINEAR

.. autoclass:: FiberFusing.fiber.loader.FiberLoader
   :members: load_fiber
