"""
Define a fiber using physical diameters
=======================================

Convert diameters to radii before defining the layer stack. The material model applies the numerical aperture to the cladding at 1310 nm.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.step_index(core_radius=9e-6/2, cladding_radius=125e-6/2, numerical_aperture=0.13)
print("Cladding and core indices", fiber.indices(wavelength=1.31e-6))
guide = FiberBundle.circular(fiber=fiber, count=1)

# %%
guide.plot()
