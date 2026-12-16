Resources
=========

Save a mesh for another solver
------------------------------

After running :doc:`getting_started`, save the two coordinate vectors alongside
the index array. This preserves the origin, spacing, and axis order when the
mesh is loaded in a different process.

.. code-block:: python

    import numpy as np
    import FiberFusing

    np.savez_compressed(
        "seven_fibers.npz",
        x_m=grid.x_vector,
        y_m=grid.y_vector,
        refractive_index=section.refractive_index,
        wavelength_m=1.55e-6,
        region_names=section.names,
        region_indices=section.indices,
        fractions=section.material_fractions,
        fiberfusing_version=FiberFusing.__version__,
    )

    with np.load("seven_fibers.npz") as data:
        assert data["refractive_index"].shape == (data["y_m"].size, data["x_m"].size)

The archive stores relative optical data. Multiply relative permittivity
by the vacuum permittivity only if the receiving solver expects absolute
permittivity. Use :doc:`solvers` to check axis order before transposing.

To regenerate the geometry, keep the construction script with the archive.
Include the catalog name, cladding and background indices, fusion degree,
bounds, and resolution. If you randomized the core positions, also keep the
seed and displacement amplitude.

Source and support
------------------

* Consult the `project repository <https://github.com/MartinPdeS/FiberFusing>`_
  for the source and development instructions.
* Use the `issue tracker <https://github.com/MartinPdeS/FiberFusing/issues>`_
  to report a problem or request a feature.

.. toctree::
   :maxdepth: 1

   references
