.. _code_geometry:

Geometry and sampling
=====================

.. autoclass:: FiberFusing.geometry.Geometry
    :members:
    :inherited-members:
    :member-order: bysource

    For a piecewise constant profile with a uniform background, use
    ``geometry.rasterize(method="conservative")`` to obtain a separate
    :class:`~FiberFusing.sampling.CrossSection`. This samples the layers
    before Gaussian filtering. For graded layers use ``geometry.mesh``.


Material indices and sampled values
-----------------------------------

``geometry.get_index_range()`` lists assigned material indices in assembly
order. Use ``include_background=False`` to select the fiber materials.
A graded layer contributes its center and edge values. The maximum property
includes the background and the minimum property excludes it.

After initialization, ``geometry.mesh.min()`` and ``geometry.mesh.max()``
give the extrema sampled on the current grid. Cropping the domain can exclude
a material entirely, and a coarse grid can miss a small core.
See :ref:`sphx_glr_gallery_extra_plot_index_cross_section.py` for a cropped
example.
