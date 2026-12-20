Export geometry and optical data
================================

Use the ``cad`` extra for Gmsh and HDF5. The ``units`` extra installs
TypedUnit. Core operations accept bare SI magnitudes or compatible
physical quantities. Install optional dependencies with your active Python.

.. code-block:: console

   $ python -m pip install "FiberFusing[cad,units]"

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle, export_geometry, export_mesh, export_taper
   from TypedUnit import ureg

   fiber = Fiber.step_index(core_radius=4.1*ureg.um, cladding_radius=62.5*ureg.um,
                            numerical_aperture=0.14)
   bundle = FiberBundle.circular(fiber=fiber, count=1)
   device = bundle.taper(length=5*ureg.mm, waist_ratio=0.4)
   section = device.at(z=2*ureg.mm)
   mesh = section.rasterize(wavelength=1550*ureg.nm, resolution=301)
   export_geometry(bundle=section, path="slice.svg")
   export_mesh(section=mesh, path="index.h5")
   export_taper(device=device, path="glass.step", count=17, samples=64)

Geometry in millimeters
------------------------

SVG labels each region. DXF uses a separate layer for each numbered region.
Gmsh MSH creates triangular physical groups. For a uniform extrusion, pass
``length`` to ``export_geometry`` and select STEP or STL. STEP preserves
internal partitions. STL describes the outer glass and cavities. STL has
no unit field, so select millimeters in the importing program.

``export_taper`` joins sampled exterior outlines with ruled surfaces.
It supports one simply connected glass envelope with fixed base shape,
scaling and twist. Cores are omitted. Increase axial count and perimeter
samples independently. Recheck volume and watertightness in the receiving
program. Gmsh exports use a separate session and refuse an already active
Gmsh model.

Fields in meters
----------------

.. list-table::
   :header-rows: 1

   * - Format
     - Contents and orientation
   * - :doc:`NPZ <gallery/exchange/plot_archive>` and :doc:`HDF5 <gallery/exchange/plot_hdf5>`
     - Coordinates, index, dominant IDs, indices, names and fractions. Arrays are (y, x) or (region, y, x).
   * - :doc:`VTK <gallery/exchange/plot_vtk>`
     - Rectilinear point data at z = 0 with x varying fastest.
   * - :doc:`MAT <gallery/exchange/plot_mat>`
     - Column axes and x-first index for use in an optical solver script such as Lumerical.
   * - :doc:`TXT <gallery/exchange/plot_table>`
     - COMSOL interpolation columns x, y and scalar index with a percent-prefixed header.

Check units and the index at a known asymmetric feature after import.
The MAT and text files are data inputs. They contain no proprietary solver
project or boundary settings. For grids too large to retain all fractions,
:doc:`stream row tiles <gallery/validation/plot_tiles>`. Gaussian diffusion
needs a full grid because the filter crosses tile boundaries.
