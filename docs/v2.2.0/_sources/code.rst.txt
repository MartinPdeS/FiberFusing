.. _source_code:

API reference
=============

The first three entries cover the catalog-to-mesh workflow. For explicit layer
placement, start with profiles and geometry.

.. grid:: 1 2 3 3
   :gutter: 2

   .. grid-item-card:: Fibers and bundles
      :link: code/bundles
      :link-type: doc

      Define materials, lay out fibers, and select a solver adapter.

   .. grid-item-card:: Cross-sections
      :link: code/sections
      :link-type: doc

      Read region fractions, indices, and coordinate arrays.

   .. grid-item-card:: Tapers and relaxation
      :link: code/tapers
      :link-type: doc

      Sample axial positions and inspect model assumptions.

   .. grid-item-card:: Profiles and catalog fibers
      :link: code/profile
      :link-type: doc

      Arrange fibers and load material layers.

   .. grid-item-card:: Geometry
      :link: code/geometry
      :link-type: doc

      Construct and inspect fiber geometries.

   .. grid-item-card:: Coordinate system
      :link: code/coordinate_system
      :link-type: doc

      Work with the simulation coordinate system.

   .. grid-item-card:: Shapes
      :link: code/shapes
      :link-type: doc

      Explore the shapes used to build structures.

   .. grid-item-card:: Components
      :link: code/components
      :link-type: doc

      Browse the available fiber components.

   .. grid-item-card:: Utilities
      :link: code/utils
      :link-type: doc

      Find supporting functions and utilities.

.. toctree::
   :hidden:
   :maxdepth: 2
   :caption: Classes and Modules

   code/bundles
   code/sections
   code/tapers
   code/design
   code/profile.rst
   code/geometry.rst
   code/coordinate_system.rst
   code/shapes.rst
   code/components.rst
   code/utils.rst
