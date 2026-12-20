Design, fabrication and exchange
=================================

.. autoclass:: FiberFusing.draw.Pull
   :members:

.. autoclass:: FiberFusing.draw.Viscosity
   :members:

.. autoclass:: FiberFusing.taper.TaperSequence
   :members: add_transition, add_linear, add_polynomial, add_gaussian, add_exponential, add_waist, add_mirrored_transition, add_pull, at, length, breaks

.. autoclass:: FiberFusing.draw.AxialProfile
   :members: ratio, gradient, contraction, material_length

.. autoclass:: FiberFusing.designs.Designs
   :members:

.. autofunction:: FiberFusing.inverse.measurements
.. autofunction:: FiberFusing.inverse.optimize
.. autofunction:: FiberFusing.inverse.optimize_coupling
.. autofunction:: FiberFusing.inverse.tolerance_study
.. autofunction:: FiberFusing.inverse.segment_image
.. autofunction:: FiberFusing.inverse.compare_image
.. autofunction:: FiberFusing.export.export_geometry
.. autofunction:: FiberFusing.export.export_taper
.. autofunction:: FiberFusing.export.export_mesh
