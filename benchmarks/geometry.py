"""Measure cold rasterization, axial sampling and peak traced allocations."""

from time import perf_counter
import tracemalloc
import numpy as np
from FiberFusing import Fiber, FiberBundle

fiber = Fiber.from_catalog(name="SMF28")
for resolution in (128, 256, 512):
    records = []
    for repeat in range(5):
        bundle = FiberBundle.hexagonal(center=fiber, surrounding=fiber, rings=1, fusion_degree=0.4)
        tracemalloc.start()
        start = perf_counter()
        mesh = bundle.rasterize(wavelength=1.55e-6, resolution=resolution, method="binary")
        elapsed = perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        np.testing.assert_allclose(mesh.material_fractions.sum(axis=0), 1)
        records.append([elapsed, peak / 2**20])
    print("cells", resolution, "quartiles [seconds, MiB]", np.percentile(records, [25, 50, 75], axis=0))
device = bundle.taper(length=20e-3, waist_ratio=0.2)
distance = np.linspace(0, device.length, 10001)
for vectorized in (False, True):
    times = []
    for repeat in range(5):
        start = perf_counter()
        values = device.ratio(z=distance) if vectorized else np.array([device.at(z=z).scale for z in distance])
        times.append(perf_counter() - start)
    np.testing.assert_allclose(values, 0.2 ** (distance / device.length))
    print("vectorized", vectorized, "seconds", np.percentile(times, [25, 50, 75]))
