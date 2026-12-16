Modeling guide
==============

Choose a starting point by the quantity you want to control. A catalog
bundle evaluates material indices at a vacuum wavelength. An explicit
profile lets you assign the cladding index yourself. Use identical physical
bounds when comparing the resulting meshes.

.. toctree::
   :maxdepth: 1

   layouts
   design
   sampling
   tapers
   elongation
   fabrication
   three_d
   solvers
   profiles
   cuts
   theory
   plotting
   exchange
   checks

Common questions
----------------

**Why does the core disappear in the plot?**
Air and glass have a much larger index difference than core and cladding.
Plot the core fraction or take a :doc:`cut through its center <cuts>`.
For a binary mesh, check whether any cell center actually lands in the core.

**Why did two identical fibers produce different sampled areas?**
A subcell shift changes which cell centers fall inside each disk.
:doc:`Compare coverage fractions <sampling>` before increasing resolution.

**Why does my area check fail after tapering?**
A radius ratio of 0.2 gives an area ratio of 0.04. Account for prescribed
scaling before testing conservation. If the grid clips a layer, only
the portion inside the grid contributes to its sampled area.

**Which angle units apply?**
Profile rotation takes degrees. Bundle angles and taper twist use radians.
