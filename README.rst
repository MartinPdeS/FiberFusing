FiberFusing
===========

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/logo-light.svg#gh-light-mode-only
   :alt: FiberFusing logo
   :width: 100%

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/logo-dark.svg#gh-dark-mode-only
   :alt: FiberFusing logo
   :width: 100%

Parametrized fused-fiber cross-sections and refractive-index meshes.

|mps-pypi| |mps-downloads| |mps-pypi-release|

|mps-conda| |mps-conda-downloads| |mps-conda-release|

**How much of a grid cell lies inside a fiber core?** The answer matters
when a core spans only a few samples. FiberFusing builds the glass boundary,
places catalog layers at each core, and gives you both a refractive-index
grid and the fraction of each cell occupied by each region.

Build a ring, row, hexagonal array, or custom layout. Keep the geometry
fixed for a wavelength sweep, or vary the pitch, twist, and bore radius
along a taper.

`Getting started <https://martinpdes.github.io/FiberFusing/docs/latest/getting_started.html>`__ ·
`Example gallery <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/index.html>`__ ·
`API reference <https://martinpdes.github.io/FiberFusing/docs/latest/code.html>`__ ·
`Colab notebook <https://colab.research.google.com/github/MartinPdeS/FiberFusing/blob/master/notebook.ipynb>`__

|mps-docs| |mps-python|

.. figure:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/core-coverage.png

   One SMF28 core on a 1.25 µm grid. The orange circle marks the 4.1 µm radius.
   Errors compare sampled area with the circle area at this particular offset.
   `Reproduce the comparison <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/docs/examples/geometry/plot_sampling.py>`__.

Installation
------------

Requires Python ``>=3.10``.

**PyPI**

.. code-block:: bash

   python -m pip install FiberFusing

**Conda · martinpdes channel**

.. code-block:: bash

   conda install -c martinpdes fiberfusing

Measure a core in a seven-fiber bundle
--------------------------------------

Use the editable checkout above for the new bundle API if your installed
release lacks ``FiberBundle``. Place six HI1060 fibers around one SMF28
fiber and sample at a vacuum wavelength of 1.55 µm. Bare lengths are in meters.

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

Documentation
-------------

Use the `FiberFusing documentation <https://martinpdes.github.io/FiberFusing/>`__ to work through
examples and look up the inputs and return values of individual functions.

Read the result
---------------

Expected output for the bundled catalog

.. code-block:: text

   (350, 350)
   Center core area = 52.810 µm²

The first axis runs along y and the second along x. The area agrees to
three decimal places with π × (4.1 µm)². Check the quantity your solver
uses separately. A good area estimate alone cannot establish mode accuracy.

.. list-table::
   :header-rows: 1

   * - Array
     - Meaning
   * - ``section.refractive_index``
     - Scalar index at each cell, shape ``(ny, nx)``
   * - ``section.permittivity``
     - Relative permittivity, averaged by region coverage
   * - ``section.material_fractions``
     - Coverage in ``section.names`` order, shape ``(regions, ny, nx)``
   * - ``section.material_ids``
     - Index of the largest fraction in each cell

To inspect the mesh, call ``section.plot()``. To save it without opening
a window, use ``section.plot(show=False).write_html("bundle.html")``.

Explore an interactive layout
-----------------------------

FiberFusing returns Plotly figures. Click a layer in the legend to
toggle it, hover over a cell for its index and coverage, or drag to
rotate a tapered device. Transverse axes use micrometers.

.. code-block:: python

   bundle.plot_fusion(degrees=[0.1, 0.3, 0.5, 0.7])
   section.plot(region="0:core", xlim=(-8, 8), ylim=(-8, 8))

HTML export works offline. For optional PNG or SVG output, install
``FiberFusing[export]`` and Chrome, then use ``figure.write_image("bundle.svg")``.
Existing scripts can replace ``axes=`` with ``figure=`` and Plotly
subplot coordinates.

Sweep wavelength or taper the bundle
------------------------------------

Reuse the last grid and sampling settings to evaluate another wavelength.
By default the silica index changes with wavelength and catalog numerical
apertures stay fixed.

.. code-block:: python

   second = bundle.rasterize(wavelength=1.31e-6, grid=grid, method="conservative")
   print(section.indices[2], second.indices[2])

   device = bundle.taper(length=30e-3, waist_ratio=0.2, twist=0.52)
   waist = device.at(z=30e-3)
   device.plot_cross_sections(count=3)
   device.plot_3d(theme="dark", show=False).write_html("taper.html")

Twist is in radians. A waist ratio of 0.2 scales the cladding, pitch,
and inner radii to one fifth of their input values by default.
`Run the full taper and capillary example <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/docs/examples/geometry/plot_bundle.py>`__.

Choose a workflow
-----------------

* Use ``FiberBundle`` for lossless step-index layers and wavelength sweeps.
* Use ``Profile`` and ``Geometry`` for explicit cladding indices, graded
  layers, or access to the geometric optimizer's area residual.
  `Start with a three-fiber ring <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/docs/examples/geometry/plot_ring_3.py>`__.
* For optical calculations, export an isolated radial fiber to PyFiberModes,
  a transverse section to SuPyMode, or a lossless dielectric to LightWave2D.
  Install the solver separately.

Regular rings and rows use the geometric optimizer. Hexagonal and custom
layouts prescribe pitch contraction. The optional surface-energy and
viscous models are experimental and have no fabrication calibration.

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
