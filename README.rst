FiberFusing
===========

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/logo-light.svg#gh-light-mode-only
   :alt: FiberFusing logo
   :width: 410px

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/logo-dark.svg#gh-dark-mode-only
   :alt: FiberFusing logo
   :width: 410px

|mps-pypi| |mps-downloads| |mps-pypi-release|

|mps-conda| |mps-conda-downloads| |mps-conda-release|

**Design a fused fiber bundle and follow its cores through a taper.**
FiberFusing turns a fiber layout into glass boundaries, a refractive-index
grid and a longitudinal profile. Inspect the geometry in Plotly or pass
a cross-section to an optical solver.

`Move a plane through a twisted pair in 3D <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/interactive/plot_dashboard.html>`__
to see the core positions and index map change together. Drag the slider
to the waist, then rotate the glass to inspect the two paths.

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/twisted-pair.png
   :target: https://martinpdes.github.io/FiberFusing/docs/latest/gallery/interactive/plot_dashboard.html
   :alt: At 10 mm the twisted pair has a radius ratio of 0.725. The orange plane marks the cross-section shown in the geometry and index maps.
   :width: 100%

`Documentation <https://martinpdes.github.io/FiberFusing/>`__ · `Getting started <https://martinpdes.github.io/FiberFusing/docs/latest/getting_started.html>`__ · `Example gallery <https://martinpdes.github.io/FiberFusing/docs/latest/examples.html>`__ · `API reference <https://martinpdes.github.io/FiberFusing/docs/latest/code.html>`__ · `Colab notebook <https://colab.research.google.com/github/MartinPdeS/FiberFusing/blob/master/notebook.ipynb>`__

|mps-docs| |mps-python|

Installation
------------

Requires Python ``>=3.10``.

**PyPI**

.. code-block:: bash

   python -m pip install FiberFusing

**Conda · martinpdes channel**

.. code-block:: bash

   conda install -c martinpdes fiberfusing

Build a seven-fiber bundle at 1550 nm
-------------------------------------

Place six HI1060 fibers around one SMF28 fiber. The center core has
a radius of 4.1 µm. How closely does its area on a 350 × 350 grid
match the area of a disk?

The conservative sampler records the fraction of each cell inside
each region. Sum the center core's fractions and multiply by the cell
area. Bare lengths are in meters and the final factor converts m² to µm².

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle

   bundle = FiberBundle.hexagonal(
       center=Fiber.from_catalog(name="SMF28"),
       surrounding=Fiber.from_catalog(name="HI1060"),
       rings=1,
       fusion_degree=0.4,
   )
   section = bundle.rasterize(
       wavelength=1.55e-6,
       padding=20e-6,
       resolution=350,
       method="conservative",
   )

   grid = section.coordinate_system
   core = section.material_fractions[section.names.index("0:core")]
   print(section.refractive_index.shape)
   print(f"Center core area = {core.sum() * grid.dx * grid.dy * 1e12:.3f} µm²")

`View the example source <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/docs/examples/geometry/plot_quickstart.py>`__.

Check the mesh
--------------

With the bundled catalog the example prints

.. code-block:: text

   (350, 350)
   Center core area = 52.810 µm²

This agrees with π × (4.1 µm)² to three decimal places. A cell
with 30% core coverage contributes 0.3 cell areas even when its
center lies outside the core.

.. figure:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/core-coverage.png
   :alt: Three sampling methods applied to the same circular core on a coarse grid.

   A separate test on a 1.25 µm grid. The orange circle marks the
   physical boundary. `Compare sampling methods <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/geometry/plot_sampling.html>`__
   to see how a small shift of the grid affects each estimate.

Arrays use **row y, column x** ordering. Choose the field that
matches your solver's input.

.. list-table::
   :header-rows: 1

   * - Field
     - Shape
     - Meaning
   * - ``section.refractive_index``
     - ``(ny, nx)``
     - Scalar refractive index
   * - ``section.permittivity``
     - ``(ny, nx)``
     - Relative permittivity averaged by area
   * - ``section.material_fractions``
     - ``(regions, ny, nx)``
     - Coverage in ``section.names`` order
   * - ``section.material_ids``
     - ``(ny, nx)``
     - Region with the largest coverage

For a wavelength sweep, hold the grid fixed. To check convergence,
refine the grid and compare the optical quantity you need, such as
effective index. The area check alone cannot establish mode accuracy.

.. code-block:: python

   second = bundle.rasterize(wavelength=1.31e-6, grid=grid, method="conservative")
   center = section.names.index("0:core")
   print(section.indices[center], second.indices[center])

Inspect material boundaries before sampling
-------------------------------------------

Reuse the bundle above at 1550 nm.
Read the geometry and indices directly, even for a core narrower
than the spacing of a proposed grid.

.. code-block:: python

   regions = bundle.material_regions(wavelength=1.55e-6)
   core = next(region for region in regions if region.name == "0:core")
   x, y, rx, ry = core.ellipse
   print(f"Center core radius = {rx * 1e6:.2f} µm")
   print("Core refractive index", core.index)

Regions run from background to cladding, layers and inserts.
Later regions override earlier ones. Coordinates are in metres.
Pass ``bundle`` directly to SuPyMode to choose conservative finite
differences or fitted triangles there. For diffused profiles, use
Cartesian sampling. See the `solver guide <https://martinpdes.github.io/FiberFusing/docs/latest/solvers.html>`__.

Compare two tapers with the same waist
--------------------------------------

Reduce every transverse dimension to 20% of its initial value
over 30 mm. Both devices have the same end faces. Their
cross-sections halfway along the transition differ.

.. code-block:: python

   for law in ("linear", "exponential"):
       device = bundle.taper(length=30e-3, waist_ratio=0.2, profile=law)
       print(f"{law} at 15 mm = {device.ratio(z=15e-3):.3f}")

The linear profile retains **60.0%** of the input radius at 15 mm.
The exponential profile retains **44.7%**. To see the effect on
core spacing, open the interactive HTML file in a browser and move
the slider. This uses the exponential device from the loop.

.. code-block:: python

   view = device.plot_dashboard(wavelength=1.55e-6, count=11, show=False)
   view.write_html("taper.html")

`Compare all six profiles <https://martinpdes.github.io/FiberFusing/docs/latest/elongation.html>`__
or `join a taper, waist and return <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/elongation/plot_waist.html>`__.
Twist angles are in radians.

How far should the stages move?
-------------------------------

The finished transition length and the change in stage separation
describe different distances. For a separate draw with a constant
4 mm hot zone, use the same target ratio to estimate the pull.

.. code-block:: python

   from FiberFusing import Pull

   draw = Pull.for_waist(heating_length=4e-3, waist_ratio=0.2, alpha=0.0)
   print(f"Total pull = {draw.stretching_length * 1e3:.2f} mm")
   print(f"One transition = {draw.transition_length * 1e3:.2f} mm")

The model predicts **12.88 mm** of total extension and **6.44 mm**
per transition for a symmetric draw. These values assume a uniform
hot zone and incompressible glass. Calibrate the effective hot-zone
length against your setup before using the prediction in fabrication.

Save a cross-section or hand it to a solver
-------------------------------------------

Save the original input mesh with its region fractions and export
the waist outline separately. The SVG uses millimeters.

.. code-block:: python

   from FiberFusing import export_geometry, export_mesh

   export_mesh(section=section, path="input.npz")
   export_geometry(bundle=device.at(z=30e-3), path="waist.svg")

* **SuPyMode** accepts the bundle and longitudinal profile directly.
* **PyFiberModes** accepts an isolated, concentric step-index fiber.
* **LightWave2D** accepts a lossless dielectric map.

Install the solver separately and use the same vacuum wavelength
when evaluating the material indices and solving for the fields.
`Follow the solver examples <https://martinpdes.github.io/FiberFusing/docs/latest/solvers.html>`__.

Explore the gallery
-------------------

.. list-table::
   :header-rows: 1

   * - Design question
     - Worked example
   * - How do the cores move as the glass contracts?
     - `Inspect a photonic lantern <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/structures/plot_lantern.html>`__
   * - Which combination of pitch, core size and cladding meets a target?
     - `Fit three dimensions <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/inverse/plot_targets.html>`__
   * - What changes when the hot zone grows during a pull?
     - `Solve for a prescribed waist <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/fabrication/plot_target.html>`__
   * - Can I recover the index map from saved region fractions?
     - `Check a NumPy round trip <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/exchange/plot_archive.html>`__

The base install supports interactive Plotly views and offline HTML.
Add ``FiberFusing[cad]`` for Gmsh and HDF5, ``FiberFusing[units]``
for TypedUnit, or ``FiberFusing[export]`` plus Chrome for static
Plotly images. See the `file format guide <https://martinpdes.github.io/FiberFusing/docs/latest/exchange.html>`__
for units and limits on three-dimensional exports.

Contributing
------------

|mps-ci| |mps-coverage|

For an editable source installation:

.. code-block:: bash

   git clone https://github.com/MartinPdeS/FiberFusing.git
   cd FiberFusing
   python -m pip install -e .

For development setup, tests, and pull requests, see the `contributing guide <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/CONTRIBUTING.md>`__.

Contact
-------

For questions, contact `Martin Poinsinet de Sivry-Houle <mailto:martin.poinsinet.de.sivry@gmail.com?subject=FiberFusing>`__.
Report bugs on the `issue tracker <https://github.com/MartinPdeS/FiberFusing/issues>`__.

License
-------

FiberFusing is licensed under `MIT <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/LICENSE>`__.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/fiberfusing.svg?style=flat&labelColor=282D35&logoColor=white&label=Python&logo=python&color=505E70
   :height: 22px
   :alt: Supported Python versions
   :target: https://pypi.org/project/fiberfusing/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/fiberfusing.svg?style=flat&labelColor=282D35&logoColor=white&label=PyPI&logo=pypi&color=23679C
   :width: 110px
   :height: 22px
   :alt: PyPI version
   :target: https://pypi.org/project/fiberfusing/

.. |mps-downloads| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpepy.tech%2Fbadge%2Ffiberfusing&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=23679C
   :width: 165px
   :height: 22px
   :alt: Total PyPI downloads
   :target: https://pepy.tech/projects/fiberfusing

.. |mps-pypi-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpypi.org%2Frss%2Fproject%2Ffiberfusing%2Freleases.xml&query=substring%28%2Frss%2Fchannel%2Fitem%5B1%5D%2FpubDate%2C+6%2C+11%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=pypi&color=23679C
   :width: 167px
   :height: 22px
   :alt: Latest PyPI release date
   :target: https://pypi.org/project/fiberfusing/#history

.. |mps-docs| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/FiberFusing/deploy_documentation.yml?style=flat&labelColor=282D35&logoColor=white&label=Docs&logo=readthedocs
   :height: 22px
   :alt: Documentation
   :target: https://martinpdes.github.io/FiberFusing/

.. |mps-ci| image:: https://img.shields.io/github/actions/workflow/status/MartinPdeS/FiberFusing/tests.yml?style=flat&labelColor=282D35&logoColor=white&label=Tests&logo=githubactions
   :height: 22px
   :alt: Tests
   :target: https://github.com/MartinPdeS/FiberFusing/actions/workflows/tests.yml

.. |mps-coverage| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fraw.githubusercontent.com%2FMartinPdeS%2FFiberFusing%2Fpython-coverage-comment-action-data%2Fbadge.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Coverage&logo=codecov&color=505E70
   :height: 22px
   :alt: Test coverage
   :target: https://htmlpreview.github.io/?https://github.com/MartinPdeS/FiberFusing/blob/python-coverage-comment-action-data/htmlcov/index.html

.. |mps-conda| image:: https://img.shields.io/conda/vn/martinpdes/fiberfusing?style=flat&labelColor=282D35&logoColor=white&label=Conda&logo=anaconda&color=286A50
   :width: 110px
   :height: 22px
   :alt: Conda version
   :target: https://anaconda.org/martinpdes/fiberfusing

.. |mps-conda-downloads| image:: https://img.shields.io/conda/dn/martinpdes/fiberfusing?style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=286A50
   :width: 165px
   :height: 22px
   :alt: Total Conda downloads
   :target: https://anaconda.org/martinpdes/fiberfusing

.. |mps-conda-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fanaconda.org%2Fmartinpdes%2Ffiberfusing%2Fbadges%2Flatest_release_date.svg&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=anaconda&color=286A50
   :width: 167px
   :height: 22px
   :alt: Latest Conda release date
   :target: https://anaconda.org/martinpdes/fiberfusing
