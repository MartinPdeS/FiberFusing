"""
Cut a triangular air-hole lattice
=================================

Count the holes in a three-ring photonic crystal fiber. A missing central hole leaves a solid defect.
"""

from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
pcf = FiberBundle.photonic_crystal(radius=50e-6, pitch=12e-6, hole_radius=3e-6, rings=3)
print("Air holes", len(pcf.geometry[0].interiors))
assert len(pcf.geometry[0].interiors) == 36

# %%
pcf.plot()
