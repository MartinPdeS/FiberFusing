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

Start with a circular or linear arrangement of optical fibers and vary the fusion
degree to change the cladding boundary and core positions. Place catalog fibers
at those positions and rasterize the cross-section to obtain a two-dimensional
refractive-index mesh.

Run the `Colab notebook <https://colab.research.google.com/github/MartinPdeS/FiberFusing/blob/master/notebook.ipynb>`_
in your browser, or explore other arrangements in the
`example gallery <https://martinpdes.github.io/FiberFusing/docs/latest/gallery/index.html>`_.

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

Model a three-fiber ring
------------------------

Arrange three SMF28 fibers in air with a cladding radius of 62.5 µm and a
fusion degree of 0.4. The script uses meters for length and dimensionless
refractive indices. For headless use, ``geometry.plot(show=False)`` returns
the Matplotlib figure.

.. code-block:: python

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

   # %%
   geometry.plot(gamma=1, figure_size=(9, 4), style={"axes.formatter.limits": (-3, 3)})

.. figure:: https://raw.githubusercontent.com/MartinPdeS/FiberFusing/HEAD/docs/images/example_3x3.png

   Three-fiber fused cross-section and its refractive-index mesh.

`View the example source <https://github.com/MartinPdeS/FiberFusing/blob/HEAD/docs/examples/geometry/plot_ring_3.py>`__.

Documentation
-------------

Use the `FiberFusing documentation <https://martinpdes.github.io/FiberFusing/>`__ to work through
examples and look up the inputs and return values of individual functions.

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
