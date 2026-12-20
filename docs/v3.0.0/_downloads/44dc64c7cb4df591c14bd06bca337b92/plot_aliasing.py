"""
Detect an unresolved annular wall
=================================

Count the cells across a thin wall before attempting an optical calculation. Cell coverage alone does not establish mode convergence.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
tube = FiberBundle.antiresonant(radius=60e-6, jacket=7e-6, tube_radius=12e-6, wall=1e-6)
for count in (101,201,401):
    mesh = tube.rasterize(wavelength=1.55e-6, resolution=count)
    print(f"{count} cells per axis, {1e-6/mesh.coordinate_system.dx:.2f} cells per wall")

# %%
mesh.plot(xlim=(25,55), ylim=(-16,16))
