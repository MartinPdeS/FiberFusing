Fibers and bundles
==================

Import ``Fiber``, ``Material`` and ``FiberBundle`` directly from ``FiberFusing``.
See :doc:`/layouts` for layer order and :doc:`/solvers` for optional dependencies.

.. autoclass:: FiberFusing.materials.Material
   :members: fused_silica

.. autoclass:: FiberFusing.materials.Fiber
   :members: from_catalog, step_index, indices, to_pyfibermodes

.. autoclass:: FiberFusing.bundle.FiberBundle
   :members: circular, linear, hexagonal, geometry, regions, rasterize, iter_tiles, pull, optimize, plot, plot_fusion, taper, to_supymode, to_lightwave2d
   :member-order: bysource
