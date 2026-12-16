From stage travel to a finished taper
=====================================

A 5 mm hot zone and 10 mm of total extension produce a 15 mm device in
the uniform, constant-zone model. The two shoulders each occupy 5 mm and
the straight waist retains the initial 5 mm heating length. For 125 µm
input diameter the predicted waist diameter is about 46 µm.

.. code-block:: python

   from FiberFusing import Fiber, FiberBundle, Pull

   fiber = Fiber.from_catalog(name="SMF28")
   bundle = FiberBundle.circular(fiber=fiber, count=1)
   device = bundle.pull(heating_length=5e-3, stretching_length=10e-3)
   print(device.breaks * 1e3)                # mm
   print(device.ratio(z=device.breaks))     # dimensionless
   print(device.material_length * 1e3)     # equivalent starting length in mm
   device.plot_longitudinal()

:doc:`Watch the pull in time <gallery/interactive/plot_pull>` or
:doc:`inspect the moving transverse plane <gallery/interactive/plot_dashboard>`.

The hot-zone model
------------------

Write the total increase in stage separation as :math:`u`, the initial
heated length as :math:`H_0`, and its growth rate as :math:`\alpha`.
The uniform zone has length :math:`H(u)=H_0+\alpha u`. Conservation of
volume during uniform incremental extension gives
:math:`d\ln R/du=-1/(2H(u))`. The implied final waist ratio is

.. math::

   r = \begin{cases}
       \exp[-u/(2H_0)] & \alpha=0, \\
       (1+\alpha u/H_0)^{-1/(2\alpha)} & \alpha\ne0.
   \end{cases}

The code uses the exponential limit at zero growth and ``log1p`` near
zero. Each shoulder occupies :math:`(1-\alpha)u/2`. Require positive
initial and final heated lengths and growth below one. Within a shoulder,
replace :math:`u` in the ratio law by :math:`2z/(1-\alpha)`.
A growing zone leaves a larger waist at fixed travel. Compare
:doc:`several growth rates <gallery/fabrication/plot_alpha>`.

Design from the output
----------------------

.. code-block:: python

   draw = Pull.for_waist(heating_length=4e-3, waist_ratio=25/125, alpha=0.15)
   print(draw.stretching_length * 1e3, draw.final_zone * 1e3)  # mm
   draw.plot_pull(speed=2e-4, initial_radius=62.5e-6)

``speed`` is total separation speed in m/s. At equal travel each stage
contributes half that speed. In :doc:`the asymmetric travel example
<gallery/fabrication/plot_stages>`, the stage split moves the reference
midpoint. The split alone does not set different shoulder lengths. Use
:doc:`two independently specified transitions <gallery/fabrication/plot_asymmetric>`
for an asymmetric device.

Join several heating stages
----------------------------

.. code-block:: python

   from FiberFusing import Taper

   schedule = Taper(bundle=bundle)
   schedule.add_pull(heating_length=4e-3, stretching_length=3e-3, symmetric=False)
   schedule.add_transition(length=4e-3, waist_ratio=0.6, profile="quintic")
   schedule.add_waist(length=2e-3)
   schedule.add_mirrored_transition()
   print(schedule.ratio(z=schedule.breaks))
   schedule.plot_3d(volumetric=True, wavelength=1.55e-6)

``symmetric=False`` adds only the contracting shoulder. The next segment
starts at the previous output. Mirroring retraces all preceding segments
in reverse and leaves a terminal straight waist in place once. At a join,
``gradient`` takes the right-hand derivative. The final endpoint uses
the last segment's derivative. Complete construction before propagation.

Limits of the model
-------------------

* :doc:`Brush position <gallery/fabrication/plot_brush>` follows a triangular
  trajectory. It prescribes motion without modeling heat deposition.
* :doc:`Viscosity <gallery/fabrication/plot_viscosity>` uses an Arrhenius law
  relative to supplied measurements. Use its result in Pa s as the
  viscosity of the experimental planar relaxation model only within the
  fitted temperature interval.
* :doc:`The published diameter example <gallery/fabrication/plot_published>`
  reconstructs the endpoints from Figure 9 of the
  `experimental study <https://doi.org/10.1140/epjti/s40485-020-00062-3>`_.
  The nominal hot-zone estimate comes from a different figure. There is
  no independent measurement of the corresponding travel in this example.
