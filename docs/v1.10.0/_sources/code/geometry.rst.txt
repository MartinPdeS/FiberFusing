.. _code_geometry:

Geometry Module
---------------

.. autoclass:: FiberFusing.geometry.Geometry
    :members:
    :inherited-members:
    :member-order: bysource

    The `Geometry` class defines the geometric profiles, including background and fiber structures, used in the package. This class provides methods for configuring and visualizing these structures.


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
