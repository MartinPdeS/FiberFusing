"""Portable geometry and lossless index exports. Axes are Cartesian."""

from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from scipy.io import savemat
import shapely
from FiberFusing.materials import metres


def export_mesh(*, section, path):
    """Write an index map in HDF5, VTK, MATLAB, NPZ or interpolation text format.

    Parameters
    ----------
    section : CrossSection
        Sampled relative index with array order (y, x).
    path : path-like
        Output file. MAT stores index with x first. Text columns are x, y, n.
        Coordinates use metres and indices are dimensionless.
    """
    target = Path(path)
    ext = target.suffix.lower()
    grid = section.coordinate_system
    x, y = grid.x_vector, grid.y_vector
    data = dict(x=x, y=y, n=section.mesh, material_id=section.material_ids, indices=section.indices)
    if ext == ".npz":
        np.savez_compressed(
            target, **data, names=section.names, fractions=section.material_fractions, units="m", axes="yx"
        )
    elif ext in (".h5", ".hdf5"):
        import h5py

        with h5py.File(target, "w") as out:
            out.attrs.update(units="m", axes="yx", names=list(section.names))
            for key, value in data.items():
                out[key] = value
            out.create_dataset("fractions", data=section.material_fractions, compression="gzip")
    elif ext == ".mat":
        savemat(
            target,
            dict(
                x=x[:, None],
                y=y[:, None],
                n=data["n"].T,
                axes="xy",
                units="m",
                material_id=data["material_id"].T,
                names=np.array(section.names, dtype=object),
            ),
        )
    elif ext == ".txt":
        xx, yy = np.meshgrid(x, y)
        np.savetxt(
            target,
            np.column_stack((xx.ravel(), yy.ravel(), data["n"].ravel())),
            header="x (m)  y (m)  refractive_index",
            comments="% ",
        )
    elif ext == ".vtk":
        with target.open("w") as stream:
            stream.write("# vtk DataFile Version 3.0\nFiberFusing coordinates in m\nASCII\nDATASET RECTILINEAR_GRID\n")
            stream.write(f"DIMENSIONS {len(x)} {len(y)} 1\n")
            for axis, vector in zip("XYZ", (x, y, [0.0])):
                stream.write(f"{axis}_COORDINATES {len(vector)} double\n")
                np.savetxt(stream, vector)
            stream.write(f"POINT_DATA {len(x) * len(y)}\n")
            for name in ("n", "material_id"):
                stream.write(f"SCALARS {name} double 1\nLOOKUP_TABLE default\n")
                np.savetxt(stream, data[name].ravel())
    else:
        raise ValueError("Choose .npz, .h5, .mat, .txt or .vtk")
    return target


def export_geometry(*, bundle, path, length=None, tolerance=0.1e-6, mesh_size=5e-6):
    """Export exact polygon outlines or extrude a uniform section with Gmsh.

    Parameters
    ----------
    bundle : FiberBundle
        Input section. Each ring is assigned its region number.
    path : path-like
        SVG and DXF outlines in mm, STEP and STL extrusions in mm,
        or a triangular Gmsh MSH file with physical groups in mm.
    length : float or quantity, optional
        Extrusion length for STEP and STL, in metres.
    tolerance : float or quantity
        Maximum polygon simplification deviation in metres for Gmsh.
    mesh_size : float or quantity
        Nominal Gmsh surface element size in metres.
    """
    target = Path(path)
    ext = target.suffix.lower()
    regions = bundle.regions
    if ext in (".svg", ".dxf"):
        left, bottom, right, top = np.array(regions[0][0].bounds) * 1e3
        root = ET.Element(
            "svg",
            xmlns="http://www.w3.org/2000/svg",
            width=f"{right - left}mm",
            height=f"{top - bottom}mm",
            viewBox=f"{left} {-top} {right - left} {top - bottom}",
        )
        records = [
            "0",
            "SECTION",
            "2",
            "HEADER",
            "9",
            "$INSUNITS",
            "70",
            "4",
            "0",
            "ENDSEC",
            "0",
            "SECTION",
            "2",
            "ENTITIES",
        ]
        for index, (shape, _) in enumerate(regions, 1):
            paths = []
            for part in shapely.get_parts(shape):
                for ring in (part.exterior, *part.interiors):
                    points = shapely.get_coordinates(ring)[:-1] * 1e3
                    paths.append("M" + " L".join(f"{x},{-y}" for x, y in points) + " Z")
                    records.extend(["0", "POLYLINE", "8", f"region_{index}", "66", "1", "70", "1"])
                    for x, y in points:
                        records.extend(["0", "VERTEX", "8", f"region_{index}", "10", str(x), "20", str(y), "30", "0"])
                    records.extend(["0", "SEQEND"])
            ET.SubElement(
                root,
                "path",
                id=f"region_{index}",
                d=" ".join(paths),
                fill="#60bad0" if index == 1 else "#f38c33",
                **{"fill-rule": "evenodd"},
            )
        if ext == ".svg":
            ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)
        else:
            target.write_text("\n".join(records + ["0", "ENDSEC", "0", "EOF", ""]), encoding="ascii")
        return target
    if ext not in (".stl", ".step", ".stp", ".msh"):
        raise ValueError("Choose SVG, DXF, STL, STEP or MSH.")
    if ext != ".msh" and (length is None or metres(length) <= 0):
        raise ValueError("A positive extrusion length is required.")
    if metres(tolerance) < 0 or metres(mesh_size) <= 0:
        raise ValueError("Check mesh size and tolerance.")
    import gmsh

    if gmsh.isInitialized():
        raise RuntimeError("Export requires an independent Gmsh session.")
    gmsh.initialize([], readConfigFiles=False)
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("FiberFusing_mm")
        occ = gmsh.model.occ
        surfaces = []
        for shape, _ in regions[:1] if ext == ".stl" else regions:
            for part in shapely.get_parts(shape.simplify(metres(tolerance))):
                loops = []
                for ring in (part.exterior, *part.interiors):
                    points = [occ.addPoint(x, y, 0) for x, y in shapely.get_coordinates(ring)[:-1] * 1e3]
                    edges = [occ.addLine(a, b) for a, b in zip(points, points[1:] + points[:1])]
                    loops.append(occ.addCurveLoop(edges))
                surfaces.append((2, occ.addPlaneSurface(loops)))
        if len(surfaces) > 1:
            surfaces, mapping = occ.fragment(surfaces[:1], surfaces[1:])
        else:
            mapping = [surfaces]
        if ext == ".msh":
            occ.synchronize()
            assigned = set()
            for index in reversed(range(len(mapping))):
                tags = {tag for dim, tag in mapping[index] if dim == 2} - assigned
                if tags:
                    gmsh.model.addPhysicalGroup(2, sorted(tags), name=f"region_{index + 1}")
                    assigned.update(tags)
        else:
            occ.extrude(surfaces, 0, 0, metres(length) * 1e3)
            occ.synchronize()
        if ext in (".stl", ".msh"):
            gmsh.option.setNumber("Mesh.MeshSizeMax", metres(mesh_size) * 1e3)
            gmsh.model.mesh.generate(2)
        gmsh.write(str(target))
    finally:
        gmsh.finalize()
    return target


def export_taper(*, device, path, count=17, samples=64):
    """Loft a simply connected glass envelope to STEP or STL in millimeters.

    Parameters
    ----------
    device : Transition or Taper
        One or more sections with a fixed base shape, allowing twist and scaling.
    path : path-like
        STEP solid or triangulated STL surface. STL coordinates are in mm.
    count, samples : int
        Minimum axial sections and boundary samples per section. Include
        enough slices to resolve twist. The result excludes internal cores.

    Returns
    -------
    Path
        File containing a closed piecewise ruled outer surface.
    """
    from dataclasses import replace
    import gmsh

    target = Path(path)
    ext = target.suffix.lower()
    if (
        ext not in (".step", ".stp", ".stl")
        or type(count) is not int
        or count < 2
        or type(samples) is not int
        or samples < 8
    ):
        raise ValueError("Use STEP or STL, at least two sections and eight perimeter samples.")
    baseline = replace(device.bundle, scale=1, angle=0)
    glass = baseline.geometry[0]
    if glass.geom_type != "Polygon" or glass.interiors:
        raise ValueError("The loft requires connected glass without cavities.")
    ring = glass.exterior
    points = shapely.get_coordinates(
        shapely.line_interpolate_point(ring, np.arange(samples) / samples, normalized=True)
    )
    z = np.unique(np.r_[device.breaks, np.linspace(0, device.length, count)])
    slices = [device.at(z=value) for value in z]
    if any((part.fusion_degree, part.collapse) != (baseline.fusion_degree, baseline.collapse) for part in slices):
        raise ValueError("Loft requires a fixed base shape.")
    if np.max(np.abs(np.diff([part.angle for part in slices]))) > np.pi / 4:
        raise ValueError("Increase count to resolve twist.")
    if gmsh.isInitialized():
        raise RuntimeError("Export requires an independent Gmsh session.")
    gmsh.initialize([], readConfigFiles=False)
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("FiberFusing_loft_mm")
        occ = gmsh.model.occ
        wires = []
        for position, part in zip(z, slices):
            xy = (points[:, 0] + 1j * points[:, 1]) * part.scale * np.exp(1j * part.angle) * 1e3
            vertices = [occ.addPoint(point.real, point.imag, position * 1e3) for point in xy]
            edges = [occ.addLine(a, b) for a, b in zip(vertices, vertices[1:] + vertices[:1])]
            wires.append(occ.addWire(edges, checkClosed=True))
        entities = occ.addThruSections(wires, makeSolid=True, makeRuled=True)
        occ.synchronize()
        if not any(dim == 3 and occ.getMass(dim, tag) > 0 for dim, tag in entities):
            raise ValueError("No solid was produced.")
        if ext == ".stl":
            gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
            gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
            gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
            gmsh.model.mesh.generate(2)
        gmsh.write(str(target))
    finally:
        gmsh.finalize()
    return target
