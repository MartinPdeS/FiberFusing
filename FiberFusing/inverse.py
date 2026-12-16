"""Bounded inverse geometry, tolerances and cross-section image metrology."""

from dataclasses import dataclass, replace
import numpy as np
import shapely
from scipy.optimize import least_squares
from scipy.spatial.distance import pdist, cdist
from scipy.optimize import linear_sum_assignment
from scipy.ndimage import label, center_of_mass, binary_fill_holes
from FiberFusing.materials import metres, scalar


def measurements(*, bundle):
    """Return glass area in m², x span, minimum pitch and first core equivalent diameter in m."""
    glass, centers = bundle.geometry
    left, bottom, right, top = glass.bounds
    result = dict(
        outer_diameter=right - left,
        glass_area=glass.area,
        filling_fraction=glass.area / ((right - left) * (top - bottom)),
    )
    if len(centers) > 1:
        result["core_spacing"] = float(pdist(centers).min())
    if len(bundle.fibers[0].layers) > 1:
        result["core_diameter"] = 2 * bundle.fibers[0].layers[-1][1] * bundle.core_scale
    return result


@dataclass(frozen=True, kw_only=True)
class Fit:
    """Bounded least-squares result with relative residuals and local identifiability."""

    bundle: object
    parameters: dict
    residuals: dict
    success: bool
    rank: int
    standard_errors: dict
    optimality: float

    def plot(self, **options):
        """Display the fitted geometry using the standard bundle plot options."""
        return self.bundle.plot(**options)


def candidate(*, bundle, parameters):
    """Apply relative scale ratios and absolute fusion to a reference geometry."""
    ratios = {"waist_ratio", "pitch_ratio", "core_ratio", "fusion_degree"}
    if not parameters or set(parameters) - ratios:
        raise ValueError("Unknown or empty geometry parameters")
    scale = parameters.get("waist_ratio", 1.0)
    return replace(
        bundle,
        fusion_degree=parameters.get("fusion_degree", bundle.fusion_degree),
        scale=bundle.scale * scale,
        pitch_scale=bundle.pitch_scale * parameters.get("pitch_ratio", scale),
        core_scale=bundle.core_scale * parameters.get("core_ratio", scale),
    )


def optimize(*, bundle, targets, variables, bounds=None, uncertainty=None, tolerance=1e-4):
    """Fit multiple positive measurements using weighted, dimensionless residuals.

    Parameters
    ----------
    targets : dict
        Outer x diameter, minimum core spacing, core diameter (m), glass area (m²) or filling fraction.
    variables : sequence
        Independent dimensionless parameters. Unspecified pitch and core ratios follow waist ratio.
    bounds : dict, optional
        Lower and upper bounds per parameter.
    uncertainty : dict, optional
        Independent one-sigma errors in target units, used for local linear covariance.
    tolerance : float
        Maximum relative residual for declaring the design feasible.

    Returns
    -------
    Fit
        Local solution. Standard errors are unavailable without a full rank unconstrained fit and input errors.
    """
    names = tuple(variables)
    if len(names) != len(set(names)) or len(names) > len(targets) or not names or not targets:
        raise ValueError("Supply unique variables and at least as many observations.")
    units = {"glass_area": "meter**2", "filling_fraction": "dimensionless"}
    goal = np.array([scalar(value, unit=units.get(key, "meter")) for key, value in targets.items()])
    weights = (
        goal
        if uncertainty is None
        else np.array([scalar(uncertainty[key], unit=units.get(key, "meter")) for key in targets])
    )
    if np.any(goal <= 0) or np.any(weights <= 0) or set(targets) - measurements(bundle=bundle).keys():
        raise ValueError("Check target names and positive values.")
    limits = [(bounds or {}).get(name, (0.001, 0.999) if name == "fusion_degree" else (0.01, 2.0)) for name in names]
    lower, upper = np.asarray(limits).T

    def residual(values):
        """Compute weighted discrepancies for the optimizer."""
        trial = candidate(bundle=bundle, parameters=dict(zip(names, values)))
        data = measurements(bundle=trial)
        return (np.array([data[key] for key in targets]) - goal) / weights

    def jacobian(values):
        """Use exact scale sensitivities and bounded differences for nonlinear fusion."""
        jac = np.zeros((len(goal), len(names)))
        data = measurements(bundle=candidate(bundle=bundle, parameters=dict(zip(names, values))))
        for j, name in enumerate(names):
            if name == "fusion_degree":
                plus = values.copy()
                minus = values.copy()
                plus[j] = min(upper[j], values[j] + 1e-5)
                minus[j] = max(lower[j], values[j] - 1e-5)
                jac[:, j] = (residual(plus) - residual(minus)) / (plus[j] - minus[j])
                continue
            for i, key in enumerate(targets):
                driver = {"core_diameter": "core_ratio", "core_spacing": "pitch_ratio"}.get(key, "waist_ratio")
                if driver not in names:
                    driver = "waist_ratio"
                if driver == name and key != "filling_fraction":
                    jac[i, j] = data[key] * (2 if key == "glass_area" else 1) / (weights[i] * values[j])
        return jac

    support = np.array([bundle.fusion_degree if key == "fusion_degree" else 1.0 for key in names])
    start = np.clip(support, lower + 0.01 * (upper - lower), upper - 0.01 * (upper - lower))
    solution = least_squares(residual, start, jac=jacobian, bounds=(lower, upper), x_scale="jac", max_nfev=150)
    params = dict(zip(names, solution.x))
    fitted = candidate(bundle=bundle, parameters=params)
    _ = fitted.regions
    errors = solution.fun * weights / goal
    rank = np.linalg.matrix_rank(solution.jac)
    deviations = {}
    if uncertainty is not None and rank == len(names) and not solution.active_mask.any():
        deviations = dict(zip(names, np.linalg.norm(np.linalg.pinv(solution.jac), axis=1)))
    return Fit(
        bundle=fitted,
        parameters=params,
        residuals=dict(zip(targets, errors)),
        success=bool(solution.success and np.max(np.abs(errors)) <= tolerance),
        rank=int(rank),
        standard_errors=deviations,
        optimality=solution.optimality,
    )


def tolerance_study(*, bundle, deviations, count=100, seed=0):
    """Sample independent normal process errors around the input geometry.

    Returns a dictionary of SI measurement vectors and a validity mask.
    Invalid geometries are recorded as NaN rather than silently resampled.
    """
    if type(count) is not int or count < 1:
        raise ValueError("Positive integer count required.")
    rng = np.random.default_rng(seed)
    values = {key: np.full(count, np.nan) for key in measurements(bundle=bundle)}
    samples = {
        key: rng.normal(bundle.fusion_degree if key == "fusion_degree" else 1.0, width, count)
        for key, width in deviations.items()
    }
    candidate(
        bundle=bundle, parameters={key: bundle.fusion_degree if key == "fusion_degree" else 1.0 for key in samples}
    )
    for i in range(count):
        try:
            trial = candidate(bundle=bundle, parameters={name: vector[i] for name, vector in samples.items()})
            _ = trial.regions
            for key, value in measurements(bundle=trial).items():
                values[key][i] = value
        except ValueError:
            continue
    values["valid"] = np.isfinite(values["glass_area"])
    return values


def segment_image(*, image, pixel_size, glass_threshold, core_threshold, minimum_pixels=4):
    """Measure a calibrated bright-field cross-section with cores brighter than glass.

    Parameters
    ----------
    image : ndarray
        Finite grayscale array (rows, columns), row zero at the top.
    pixel_size : float or quantity
        Square pixel pitch in metres.
    glass_threshold, core_threshold : float
        Lower intensity thresholds for glass and bright cores.
    minimum_pixels : int
        Suppress smaller connected core components.

    Returns
    -------
    dict
        Glass mask, exterior boundary polygon, equivalent diameter in metres
        and core centers (n, 2) in metres about the image center, y upwards.
    """
    pixels = np.asarray(image)
    step = metres(pixel_size)
    if (
        pixels.ndim != 2
        or not np.isfinite(pixels).all()
        or step <= 0
        or glass_threshold >= core_threshold
        or minimum_pixels < 1
    ):
        raise ValueError("Check image, pixel pitch and thresholds.")
    groups, count = label(pixels >= glass_threshold)
    if not count:
        raise ValueError("No glass detected.")
    glass = groups == (np.bincount(groups.ravel())[1:].argmax() + 1)
    labels, count = label(glass & (pixels >= core_threshold))
    ids = np.flatnonzero(np.bincount(labels.ravel())[1:] >= minimum_pixels) + 1
    centers = np.array(center_of_mass(glass, labels, ids)).reshape(-1, 2)[:, ::-1]
    origin = (np.array(pixels.shape[::-1]) - 1) / 2
    # Merge runs of calibrated pixel cells, preserving the half-pixel edges.
    filled = binary_fill_holes(glass)
    edges = np.diff(np.pad(filled.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    rows, starts = np.nonzero(edges == 1)
    stops = np.nonzero(edges == -1)[1]
    strips = shapely.box(
        (starts - origin[0] - 0.5) * step,
        (origin[1] - rows - 0.5) * step,
        (stops - origin[0] - 0.5) * step,
        (origin[1] - rows + 0.5) * step,
    )
    return dict(
        mask=glass,
        boundary=shapely.union_all(strips),
        outer_diameter=2 * np.sqrt(filled.sum() / np.pi) * step,
        centers=(centers - origin) * [step, -step],
    )


def optimize_coupling(*, solver, parameter, bounds, target_length, samples=9, mode_indices=(0, 1)):
    """Scan valid geometries for a two-supermode beat-length target with SuPyMode.

    Parameters
    ----------
    solver : SuPyMode.ModeSolver
        Configured for a FiberBundle and at least two resolved modes.
    parameter : str
        One of fusion_degree, pitch_ratio, core_ratio or waist_ratio.
    bounds : pair
        Dimensionless scan limits.
    target_length : float or quantity
        Desired half-beat length in metres.
    samples : int
        Number of uniformly spaced candidates.
    mode_indices : pair of int
        Indices of the supermodes compared at the input slice.

    Returns
    -------
    dict
        Best sampled bundle, dimensionless parameter, lengths in metres and
        sampled values. Check mode identity and convergence before interpretation.
    """
    goal = metres(target_length)
    if type(samples) is not int or samples < 2 or goal <= 0 or not bounds[0] < bounds[1]:
        raise ValueError("Check bounds, number of samples and target length.")
    values = np.linspace(*bounds, samples)
    lengths = np.full(samples, np.nan)
    for i, value in enumerate(values):
        design = candidate(bundle=solver.cross_section, parameters={parameter: value})
        basis = replace(solver, cross_section=design).solve()
        first, second = (basis[number].beta.data[0] for number in mode_indices)
        if abs(first - second) > np.finfo(float).eps * max(abs(first), abs(second)):
            lengths[i] = np.pi / abs(first - second)
    if not np.isfinite(lengths).any():
        raise ValueError("No resolvable mode splitting.")
    best = np.nanargmin(np.abs(lengths - goal))
    return dict(
        bundle=candidate(bundle=solver.cross_section, parameters={parameter: values[best]}),
        parameter=values[best],
        lengths=lengths,
        values=values,
    )


def compare_image(*, bundle, image, pixel_size, glass_threshold, core_threshold, minimum_pixels=4):
    """Match measured and modeled centers in the same registered SI frame.

    Returns a dictionary of measured positions, residual vectors (m),
    RMS distance (m), and relative error of the equivalent exterior diameter.
    """
    data = segment_image(
        image=image,
        pixel_size=pixel_size,
        glass_threshold=glass_threshold,
        core_threshold=core_threshold,
        minimum_pixels=minimum_pixels,
    )
    shape, centers = bundle.geometry
    if len(centers) != len(data["centers"]) or shape.geom_type != "Polygon":
        raise ValueError("A single glass component and matching core counts are required.")
    rows, columns = linear_sum_assignment(cdist(centers, data["centers"]) ** 2)
    residual = data["centers"][columns] - centers[rows]
    return dict(
        centers=data["centers"][columns],
        residuals=residual,
        rms=np.sqrt(np.mean(np.sum(residual**2, axis=1))),
        diameter_error=data["outer_diameter"] / (2 * np.sqrt(shapely.Polygon(shape.exterior).area / np.pi)) - 1,
    )
