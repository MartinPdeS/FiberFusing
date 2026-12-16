Set the cladding index explicitly
=================================

Use this workflow for a fixed cladding index or to inspect the core positions
returned by the geometric optimizer. The example uses SI lengths.

Set the glass geometry
----------------------

SMF28 has a 125 µm cladding diameter in the bundled catalog. The profile
takes a **radius in meters**, so pass ``62.5e-6``. A circular arrangement
of three fibers puts their centers at the vertices of an equilateral triangle.

.. code-block:: python

    from FiberFusing import Geometry
    from FiberFusing.profile import Profile, StructureType

    profile = Profile().add_structure(
        structure_type=StructureType.CIRCULAR,
        number_of_fibers=3,
        fiber_radius=62.5e-6,
        fusion_degree=0.4,
    )
    profile.refractive_index = 1.4444
    for core in profile.cores:
        print(f"({core.x * 1e6:.1f}, {core.y * 1e6:.1f}) µm")

The three coordinates locate the cores after fusion. At this degree their
nearest-neighbor spacing is about 97.3 µm. To build a row of fibers, change
the arrangement to ``StructureType.LINEAR``.

Place the materials and sample them
-----------------------------------

.. code-block:: python

    geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=350)
    grid = geometry.coordinate_system
    print(geometry.mesh.shape)
    print(geometry.get_index_range())

The mesh has 350 rows along y and 350 columns along x. The material list
starts with air (1.0) and fused cladding (1.4444), followed by an index of
about 1.45117 for each core. The loader uses the catalog numerical aperture
of 0.14 and the supplied cladding index to calculate the core index.

.. figure:: /gallery/geometry/images/sphx_glr_plot_ring_3_001.png
   :alt: Geometric outlines and core centers alongside the rasterized index mesh for the three-fiber ring.

   The left panel shows the constituent fiber outlines inside the fused boundary.
   The right panel shows the refractive index assigned to each sample. The cores
   occupy only a few pixels at this scale.

Save the two panels from a script with ``geometry.plot(show=False).write_html("ring.html")``.
To extract numbers from the same mesh, continue to :doc:`cuts`. The
:ref:`complete ring example <sphx_glr_gallery_geometry_plot_ring_3.py>` includes
a downloadable script.
