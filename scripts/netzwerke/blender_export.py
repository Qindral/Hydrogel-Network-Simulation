"""
Blender export of the Gauss Simulation of the example crop 350kx_011 (user, 2026-12-13: "wie kann ich die Stäbchen in blender laden";
final rendering in Blender). Display only: the 3D centre lines of scripts/netzwerke/beispiel_render_2d.py (C.NET_EXAMPLE_OUT/rods_z.json)
are smoothed for display exactly as in beispiel_render_2d.smooth_lines and written in Blender coordinates
(1 Blender unit = 1 nm; X = image right, Y = image up, Z = up towards the viewer of the SEM, origin at the centre of the slab).

Written to C.NET_EXAMPLE_OUT/Blender:
  fibrillen_mittellinien.json  centre lines (nm) and the tube radius OCC_TUBE_RADIUS_NM;
  fibrillen_import.py          script for Blender (Scripting tab -> Open -> Run, or blender --python fibrillen_import.py): one curve
                               object per fibril in the collection "Fibrillen", round bevel of radius OCC_TUBE_RADIUS_NM with closed
                               caps (a continuous smooth tube, editable afterwards: Object Data -> Geometry -> Bevel), one shared
                               material "Fibrille" (Principled BSDF), a sun and an orthographic camera looking down on the slab;
  fibrillen.obj                the same tubes as a triangle mesh (one object per fibril, TUBE_SIDES around, rotation-minimising
                               frames, hemispherical end caps) for File -> Import -> Wavefront (.obj) or other programs.

Run from file: scripts/netzwerke/blender_export.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beispiel_render_2d as B2  # noqa: E402
from hydrosim import config as C  # noqa: E402
from hydrosim import tube_render as TR  # noqa: E402

OUT = B2.OUT / "Blender"
R_T = C.OCC_TUBE_RADIUS_NM
TUBE_SIDES = 24          # OBJ mesh: vertices around the tube (display only)
CAP_RINGS = 6            # OBJ mesh: rings of each hemispherical end cap (display only)

BLENDER_SCRIPT = r'''"""Import of the fibrils of the Gauss Simulation 350kx_011 (written by scripts/netzwerke/blender_export.py).
1 Blender unit = 1 nm. Run in Blender: Scripting tab -> Open this file -> Run Script, or blender --python fibrillen_import.py."""
import json
from pathlib import Path

import bpy

JSON = Path(r"__JSON__")
if not JSON.exists():
    JSON = Path(__file__).resolve().parent / "fibrillen_mittellinien.json"
d = json.loads(JSON.read_text(encoding="utf-8"))
R = d["radius_nm"]

col = bpy.data.collections.get("Fibrillen") or bpy.data.collections.new("Fibrillen")
if col.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col)
for ob in list(col.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

mat = bpy.data.materials.get("Fibrille") or bpy.data.materials.new("Fibrille")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.80, 0.80, 0.80, 1.0)
bsdf.inputs["Roughness"].default_value = 0.45

for k, pts in enumerate(d["lines_nm"]):
    cu = bpy.data.curves.new(f"fibrille_{k:03d}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_mode = "ROUND"
    cu.bevel_depth = R
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    cu.resolution_u = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(sp.points, pts):
        p.co = (x, y, z, 1.0)
    ob = bpy.data.objects.new(f"fibrille_{k:03d}", cu)
    ob.data.materials.append(mat)
    col.objects.link(ob)

W, H, Z = d["extent_nm"]
if "Sonne" not in bpy.data.objects:
    sun = bpy.data.objects.new("Sonne", bpy.data.lights.new("Sonne", "SUN"))
    sun.data.energy = 3.0
    sun.data.angle = 0.15
    sun.rotation_euler = (0.6, 0.0, -0.8)
    bpy.context.scene.collection.objects.link(sun)
if "Kamera" not in bpy.data.objects:
    cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.05 * max(W, H)
    cam.data.clip_start, cam.data.clip_end = 1.0, 10.0 * max(W, H)
    cam.location = (0.0, 0.0, 2.0 * max(W, H))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        area.spaces.active.clip_end = 10.0 * max(W, H)
print(f"{len(d['lines_nm'])} Fibrillen importiert, Radius {R} nm, Ausdehnung {W:.0f} x {H:.0f} x {Z:.0f} nm")
'''


def log(*a):
    print(*a, flush=True)


def to_blender(lines, W, H):
    """View coordinates of the reconstruction (x right, y down, z depth into the sample, nm) -> Blender (X right, Y up, Z up),
    centred on the slab."""
    zmax = max(q[:, 2].max() for q in lines)
    zmin = min(q[:, 2].min() for q in lines)
    zc = 0.5 * (zmax + zmin)
    return [np.column_stack([q[:, 0] - W / 2, H / 2 - q[:, 1], zc - q[:, 2]]) for q in lines], float(zmax - zmin)


def tube_mesh(p, r, sides=TUBE_SIDES, cap=CAP_RINGS):
    """Closed tube around the polyline p (hydrosim.tube_render.tube_mesh, shared with the final renders)."""
    return TR.tube_mesh(p, r, sides, cap)


def write_obj(path, lines, r):
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Gauss Simulation 350kx_011, fibril tubes, 1 unit = 1 nm (scripts/netzwerke/blender_export.py)\n")
        off = 0
        for k, p in enumerate(lines):
            V, Nn, Q, Tr = tube_mesh(p, r)
            f.write(f"o fibrille_{k:03d}\n")
            f.write("".join(f"v {x:.3f} {y:.3f} {z:.3f}\n" for x, y, z in V))
            f.write("".join(f"vn {x:.4f} {y:.4f} {z:.4f}\n" for x, y, z in Nn))
            f.write("s 1\n")
            f.write("".join("f " + " ".join(f"{i + 1 + off}//{i + 1 + off}" for i in q) + "\n" for q in Q))
            f.write("".join("f " + " ".join(f"{i + 1 + off}//{i + 1 + off}" for i in t) + "\n" for t in Tr))
            off += len(V)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    obs, _, xyz, meta = B2.reconstruct()
    px = meta["pixel_nm"]
    W, H = obs.shape[1] * px, obs.shape[0] * px
    lines, depth = to_blender(B2.smooth_lines(xyz), W, H)
    js = OUT / "fibrillen_mittellinien.json"
    js.write_text(json.dumps({"source": "Gauss Simulation 20mg_50nm_350kx_011_Excample, scripts/netzwerke/blender_export.py",
                              "units": "nm (1 Blender unit = 1 nm)", "axes": "X image right, Y image up, Z up (towards the SEM viewer)",
                              "radius_nm": R_T, "extent_nm": [W, H, depth],
                              "lines_nm": [np.round(q, 2).tolist() for q in lines]}), encoding="utf-8")
    (OUT / "fibrillen_import.py").write_text(BLENDER_SCRIPT.replace("__JSON__", str(js)), encoding="utf-8")
    write_obj(OUT / "fibrillen.obj", lines, R_T)
    n_pts = sum(len(q) for q in lines)
    log(f"{len(lines)} fibrils, {n_pts} points, extent {W:.0f} x {H:.0f} x {depth:.0f} nm, radius {R_T} nm -> {OUT}")


if __name__ == "__main__":
    main()
