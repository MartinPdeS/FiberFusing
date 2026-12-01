FiberFusing
===========

.. image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/logo.png
   :alt: FiberFusing logo
   :width: 100%

.. list-table::
   :width: 100%
   :widths: 35 65
   :header-rows: 1

   * - Badge
     - Status
   * - Python versions
     - |mps-python|
   * - Documentation
     - |mps-docs|
   * - Tests
     - |mps-ci| |mps-coverage|
   * - PyPI
     - |mps-pypi| |mps-downloads|
   * - Conda
     - |mps-conda| |mps-conda-downloads| |mps-conda-release|

Parametrized fused-fiber cross-sections and refractive-index meshes.

Start with a circular or linear arrangement of optical fibers and vary the fusion
degree to change the cladding boundary and core positions. Place catalog fibers
at those positions and rasterize the cross-section to obtain a two-dimensional
refractive-index mesh.

Run the `Colab notebook <https://colab.research.google.com/github/MartinPdeS/FiberFusing/blob/master/notebook.ipynb>`_
in your browser, or explore other arrangements in the
`example gallery <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/index.html>`_.

Installation
------------

Requires Python ``>=3.10``.

.. code-block:: console

   $ python -m pip install FiberFusing

Install from the ``martinpdes`` Conda channel:

.. code-block:: console

   $ conda install -c martinpdes fiberfusing

For an editable source installation:

.. code-block:: console

   $ git clone https://github.com/MartinPdeS/FiberFusing.git
   $ cd FiberFusing
   $ python -m pip install -e .

Model a three-fiber ring
------------------------

Arrange three SMF28 fibers in air with a cladding radius of 62.5 µm and a
fusion degree of 0.4. The script uses meters for length and dimensionless
refractive indices. For headless use, ``geometry.plot(show=False)`` returns
the Matplotlib figure.

.. code-block:: python

   """
   Model a 3-fiber ring
   ====================
   Place SMF28 cores in a fused silica cladding surrounded by air.
   """

   from FiberFusing import Geometry
   from FiberFusing.profile import Profile, StructureType

   profile = Profile().add_structure(
       structure_type=StructureType.CIRCULAR,
       number_of_fibers=3,
       fusion_degree=0.4,
       fiber_radius=62.5e-6,
   )
   profile.refractive_index = 1.4444
   geometry = Geometry.from_profile(profile=profile, fiber_name="SMF28", resolution=350)
   geometry.plot(gamma=1, figure_size=(9, 4), style={"axes.formatter.limits": (-3, 3)})

.. figure:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/example_3x3.png

   Three-fiber fused cross-section and its refractive-index mesh.

Documentation
-------------

Use the `FiberFusing documentation <https://martinpdes.github.io/FiberFusing/>`__ to work through
examples and look up the inputs and return values of individual functions.

Contributing
------------

Bug reports, worked examples, and documentation corrections are welcome.
To set up a development checkout and run the tests, follow the `contributing guide <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/CONTRIBUTING.md>`__.

Contact
-------

For questions, contact `Martin Poinsinet de Sivry-Houle <mailto:martin.poinsinet.de.sivry@gmail.com?subject=FiberFusing>`__.
Report bugs on the `issue tracker <https://github.com/MartinPdeS/FiberFusing/issues>`__.

License
-------

FiberFusing is licensed under `MIT <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/LICENSE>`__.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/fiberfusing.svg
   :alt: Supported Python versions
   :target: https://pypi.org/project/fiberfusing/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/fiberfusing.svg
   :alt: PyPI version
   :target: https://pypi.org/project/fiberfusing/

.. |mps-downloads| image:: https://img.shields.io/pypi/dm/fiberfusing.svg
   :alt: Monthly PyPI downloads
   :target: https://pypistats.org/packages/fiberfusing

.. |mps-docs| image:: https://github.com/MartinPdeS/FiberFusing/actions/workflows/deploy_documentation.yml/badge.svg
   :alt: Documentation
   :target: https://martinpdes.github.io/FiberFusing/

.. |mps-ci| image:: https://github.com/MartinPdeS/FiberFusing/actions/workflows/tests.yml/badge.svg
   :alt: Tests
   :target: https://github.com/MartinPdeS/FiberFusing/actions/workflows/tests.yml

.. |mps-coverage| image:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/python-coverage-comment-action-data/badge.svg
   :alt: Test coverage
   :target: https://htmlpreview.github.io/?https://github.com/MartinPdeS/FiberFusing/blob/python-coverage-comment-action-data/htmlcov/index.html

.. |mps-conda| image:: https://anaconda.org/martinpdes/fiberfusing/badges/version.svg
   :alt: Anaconda version
   :target: https://anaconda.org/martinpdes/fiberfusing

.. |mps-conda-downloads| image:: https://anaconda.org/martinpdes/fiberfusing/badges/downloads.svg
   :alt: Anaconda downloads
   :target: https://anaconda.org/martinpdes/fiberfusing

.. |mps-conda-release| image:: https://anaconda.org/martinpdes/fiberfusing/badges/latest_release_relative_date.svg
   :alt: Latest Anaconda release
   :target: https://anaconda.org/martinpdes/fiberfusing
