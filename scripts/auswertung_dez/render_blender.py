"""
Blender (Cycles) render of a 3D network for the comparison with the SEM image (user, 2026-12-17/18). Display only: no quantity is changed.

History of the user's requests: 2026-12-17 "Achse z des Hydrogels soll y werden zum anzeigen, so dass der rechteckig steht ... ähneln
wuerfel_render_lam1_quader_400x200x300_quer_rohr.pdf ... [PBR table] ... erstmal ein Demonstrationsbild"; then frame and scale bar,
"Scalebar perspektivisch vorne am Quader", "Licht von vorne dominieren für die Belichtung des Materials, aber nicht für den
Schattenwurf ... Vergleich mit dem SEM-Bild"; 2026-12-18 "direkt von vorne ... in einer weißen Umgebung, die etwas Schatten empfängt
... maximale Intensität bei z = 0 und dann nach hinten abfallen, sodass Fibrillen in z durch ihre Abdunklung Tiefeninformationen
geben ... Ähnlichkeiten wie das zugrundeliegende SEM-Bild"; then tips for Blender (material, three-point light, ambient occlusion,
camera-related depth mask) with "Die Struktur soll möglichst plastikähnlich und glatt sein, nicht unbedingt organisch. Ansonsten
versuche es vor allem von der Perspektive der Beleuchtungstechnik umzusetzen".

Data       dataset network.pkl of the state (hydrosim.recon.netzwerke.state_dir(image, lambda)), lines of mirror copy 0 = the simulation
           window (abb_rek1_netzwerk_einzeln.window), default C.D13_IMAGE at lambda 1 (the crop of 4.24).
Axes       network (x right, y down in the SEM image, depth into the sample, 0 = surface) -> Blender X = x - Lx/2 (right),
           Y = depth - Lz/2 (away from the viewer: the SEM surface is the front face), Z = Ly - y (up; floor at Z = 0). A rotation, no
           mirror image; the window stands upright, the front face shows the SEM image the right way round.
Geometry   centre lines resampled every STEP_NM and smoothed with a Gaussian of SMOOTH_NM (display only), every line one closed tube mesh
           (hydrosim.tube_render.tube_mesh; user decision 2026-12-14) of diameter D13_FIBRIL_D_NM, exact tube normals, smooth shading.
Material   smooth, plastic-like Principled BSDF (MAT; no noise bump, user 2026-12-18 "plastikähnlich und glatt"): base #397F89 (the
           user's PBR table), metallic 0, roughness MAT["roughness"], IOR 1.46, specular IOR level, a thin coat; ambient occlusion
           (AO node, distance AO_DIST_NM, mixed AO_MIX into the base colour: darker crossings and narrow gaps).
Depth mask brightness factor f(d) = exp(-ln(1 / DEPTH_END) ((d - d_f) / (Lz - d_f))^2) of the depth d = distance behind the front face
           z = 0 (object coordinate Y; orthographic front camera: camera depth), d_f = DEPTH_FOCUS_FRAC x Lz the brightest plane: f = 1
           at d_f, DEPTH_END at the back face, smooth (Gaussian) on both sides; it multiplies the base colour and the specular level
           (brightness only, the hue stays). Default d_f = 0: brightest at the SEM surface, as the user asked on 2026-12-18 (the tips'
           mid-volume focus plane is DEPTH_FOCUS_FRAC = 0.5). Works in Cycles and EEVEE (material nodes).
Light      three-point light of the tips (all area lights at LIGHT_DIST_R x R from the box centre, R = half the space diagonal):
             key   large, above left of the camera, slightly in front (LIGHTS["key"]), casts the shadows (fibrils on fibrils and on
                   the environment);
             fill  right of the camera, slightly above the centre, FILL_RATIO of the key, no shadows;
             rim   behind the network, opposite the camera, RIM_RATIO of the key, lights the fibrils only and is blocked by the fibrils
                   only (light linking), separates overlapping fibrils;
             environment light: shadowless, on wall and floor only, so their shadows darken by at most about one third ("etwas
                   Schatten"); world #E9E5E1 at WORLD_STRENGTH (little ambient light).
           Environment: shadow catchers (back wall WALL_GAP_NM behind the rearmost fibril, floor below the lowest fibril), film transparent; the image is laid
           over BACKGROUND afterwards (exact colour, only the shadows of the fibrils show).
Frame      the 12 box edges as black tubes of 0.8 pt printed width (figure rule 2026-12-17), unlit, no shadows.
Scale bar  a 3D object in the front plane z = 0 just in front of the foremost fibril: the dissertation scale bar (white bar 3 pt, label 8 pt
           Open Sans, black box, 2 pt margin, 4 % / 5 % from the right / bottom edge of the front face), unlit, valid in that plane.
Camera     orthographic, straight from the front (AZ_DEG = EL_DEG = 0, user 2026-12-18); view transform AgX; Cycles, denoised.
Output     AUSWERTUNG_DEZ/Rekonstruktion_3D_Render/<stem>.png (600 dpi), the Blender scene <stem>.blend and the settings <stem>.json.
           Default stem render_demo_<image>_lam<lambda>.

Run from file: scripts/auswertung_dez/render_blender.py [--bild NAME] [--lam 1.0] [--samples 256] [--breite half] [--ratio 1.0]
               [--stem NAME]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import _dez as Z  # noqa: E402
from abb_rek1_netzwerk_einzeln import window  # noqa: E402
from hydrosim import tube_render as TR  # noqa: E402

C = Z.C
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SUB = "Rekonstruktion_3D_Render"
STEP_NM, SMOOTH_NM = 1.0, 3.0           # display smoothing as wuerfel_render (user, 2026-12-14: "noch etwas glatter")
TUBE_SIDES, CAP_RINGS = 32, 8
AZ_DEG, EL_DEG = 0.0, 0.0              # user, 2026-12-18: "direkt von vorne"
WALL_GAP_NM = 40.0                     # set by Claude: shadow-catcher back wall this far behind the rearmost fibril point (the
                                       # wall hid fibril pieces that reach behind the back face); floor just below the lowest point
MARGIN = 1.10                          # set by Claude: free border around the projected box
EDGE_PT = 0.8                          # figure rule 2026-12-17: box edges 0.8 pt
MAT = dict(base="#397F89", metallic=0.0, roughness=0.40, ior=1.46, specular=0.50, coat=0.0, coat_roughness=0.25)
# base, metallic, IOR: the user's PBR table (2026-12-17); roughness 0.40, specular 0.50, coat 0.10: the tips of 2026-12-18 (roughness
# 0.35-0.5, specular moderate) read as "plastikähnlich und glatt" (values set by Claude); coat 0 and a rim light without specular:
# a coat of 0.10 gave white grazing glints on tubes pointing at the camera
AO_DIST_NM, AO_MIX = 6.0, 0.5          # set by Claude: AO "nicht zu stark", darker crossings and gaps (tips 2026-12-18)
DEPTH_FOCUS_FRAC = 0.0                 # user 2026-12-18: brightest at z = 0 (tips: 0.5 = mid-volume focus plane)
DEPTH_END = 0.15                       # set by Claude: brightness at the back face relative to the brightest plane
BACKGROUND = "#E9E5E1"                 # user (PBR table, 2026-12-17): background warm white
WORLD_STRENGTH = 0.06                  # user 2026-12-17: "wenig Umgebungslicht" (value set by Claude)
KEY_IRRADIANCE = 4.5                   # set by Claude: key brightness (W/m^2 equivalent at the box)
FILL_RATIO, RIM_RATIO = 0.25, 0.35     # tips 2026-12-18: fill 20-30 % of the key; rim: set by Claude (0.8 gave white glints)
ENV_RATIO = 1.5                        # set by Claude: shadowless environment light / key (shadows on wall and floor ~ 1/3 dark)
LIGHT_SIZE_R, LIGHT_DIST_R = 1.2, 4.0  # set by Claude: area light edge and distance in units of R (soft shadows)
LIGHTS = {"key": (-40.0, 40.0, 1.0), "fill": (45.0, 10.0, FILL_RATIO), "rim": (180.0, 30.0, RIM_RATIO),
          "umgebung": (0.0, 20.0, ENV_RATIO)}
# (deg from the view direction, + = right; elevation; power / key). key: above left, in front; fill: right, slightly above; rim: behind,
# opposite the camera; umgebung: environment only. Light linking and shadows per light in BPY.
FONT = Path(r"C:\Users\Jonas\AppData\Local\Microsoft\Windows\Fonts\OpenSans-Regular.ttf")   # figure rules: Open Sans
BAR_WHITE = 40.0                       # set by Claude: emission of the white scale-bar parts (white after AgX)


def tube_arrays(lines, radius):
    Vs, Ns, Fs, off = [], [], [], 0
    for P in lines:
        if len(P) < 2 or np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < 0.5:
            continue
        q = TR.smooth_line(P, SMOOTH_NM, STEP_NM)
        if len(q) < 2:
            continue
        V, Nn, Q, Tr = TR.tube_mesh(q, radius, TUBE_SIDES, CAP_RINGS)
        Vs.append(V)
        Ns.append(Nn)
        Fs.append(np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], Tr]) + off)
        off += len(V)
    return np.vstack(Vs), np.vstack(Ns), np.vstack(Fs)


def blender_coords(lines, L):
    Lx, Ly, Lz = L
    return [np.column_stack([P[:, 0] - Lx / 2, P[:, 2] - Lz / 2, Ly - P[:, 1]]) for P in (np.asarray(p, float) for p in lines)]


def srgb_to_linear(hex_):
    c = np.array([int(hex_[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return [float(v) for v in np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)]


def depth_factor(d, Lz, focus_frac=DEPTH_FOCUS_FRAC, end=DEPTH_END):
    """Brightness of the depth mask at depth d behind the front face (the same formula as the material nodes in BPY)."""
    df = focus_frac * Lz
    return np.exp(-np.log(1 / end) * ((np.asarray(d, float) - df) / (Lz - df)) ** 2)


BPY = r'''
import json, math, sys
import bpy, numpy as np
from mathutils import Vector

S = json.loads(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8").read())
D = np.load(S["mesh"])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mesh_obj(name, V, F):
    m_ = bpy.data.meshes.new(name); m_.vertices.add(len(V)); m_.vertices.foreach_set("co", V.astype(np.float32).ravel())
    m_.loops.add(F.size); m_.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    m_.polygons.add(len(F)); m_.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    m_.update(); m_.validate(); o_ = bpy.data.objects.new(name, m_); sc.collection.objects.link(o_); return o_

def flat_mat(name, color, value):
    m_ = bpy.data.materials.new(name); m_.use_nodes = True; nn = m_.node_tree.nodes
    for n_ in list(nn):
        if n_.type != "OUTPUT_MATERIAL": nn.remove(n_)
    e_ = nn.new("ShaderNodeEmission"); e_.inputs["Color"].default_value = (*color, 1); e_.inputs["Strength"].default_value = value
    m_.node_tree.links.new(e_.outputs["Emission"], nn["Material Output"].inputs["Surface"]); return m_

def unlit(o_):
    o_.visible_shadow = False; o_.visible_diffuse = False; o_.visible_glossy = False; o_.visible_transmission = False

# fibrils: one mesh, exact tube normals
ob = mesh_obj("fibrillen", D["V"], D["F"]); me = ob.data
me.shade_smooth(); me.normals_split_custom_set_from_vertices([tuple(n) for n in D["N"].astype(np.float32)])
fib = bpy.data.collections.new("fibrillen"); fib.objects.link(ob)

# frame and scale bar (unlit)
ed = mesh_obj("rahmen", D["EV"], D["EF"]); ed.data.shade_smooth(); ed.data.materials.append(flat_mat("Rahmen", (0, 0, 0), 1.0)); unlit(ed)
B = S["bar"]
for name, (x0, x1, z0, z1, y, val) in (("balken_box", (*B["box"], B["y"] + 0.4, 0.0)), ("balken", (*B["bar"], B["y"], S["bar_white"]))):
    o_ = mesh_obj(name, np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float), np.array([[0, 1, 2], [0, 2, 3]]))
    o_.data.materials.append(flat_mat(name, (1, 1, 1), val)); unlit(o_)
cu = bpy.data.curves.new("balken_text", "FONT"); cu.body = B["label"]; cu.font = bpy.data.fonts.load(S["font"])
cu.size = B["font_nm"]; cu.align_x = "CENTER"; cu.align_y = "BOTTOM_BASELINE"
to = bpy.data.objects.new("balken_text", cu); sc.collection.objects.link(to)
to.location = (B["text_x"], B["y"] - 0.2, B["text_base_z"]); to.rotation_euler = (math.pi / 2, 0, 0)
cu.materials.append(flat_mat("balken_text", (1, 1, 1), S["bar_white"])); unlit(to)

# material: smooth plastic, AO, depth mask on base colour and specular
m = S["mat"]; mat = bpy.data.materials.new("Fibrille"); mat.use_nodes = True
nt = mat.node_tree; nd = nt.nodes; ln = nt.links
b = nd["Principled BSDF"]
b.inputs["Metallic"].default_value = m["metallic"]; b.inputs["Roughness"].default_value = m["roughness"]
b.inputs["IOR"].default_value = m["ior"]; b.inputs["Coat Weight"].default_value = m["coat"]
b.inputs["Coat Roughness"].default_value = m["coat_roughness"]
def math_(op, a=None, v=None):
    n_ = nd.new("ShaderNodeMath"); n_.operation = op
    if a is not None: ln.new(a, n_.inputs[0])
    if v is not None: n_.inputs[1].default_value = v
    return n_
tc = nd.new("ShaderNodeTexCoord"); sx = nd.new("ShaderNodeSeparateXYZ"); ln.new(tc.outputs["Object"], sx.inputs["Vector"])
dk = S["depth"]
t1 = math_("SUBTRACT", sx.outputs["Y"], dk["y_focus"])          # d - d_f
t2 = math_("DIVIDE", t1.outputs[0], dk["width"])
t3 = math_("POWER", t2.outputs[0], 2.0)
t4 = math_("MULTIPLY", t3.outputs[0], -dk["k"])
f = math_("EXPONENT", t4.outputs[0])                              # depth mask f
ao = nd.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = S["ao_dist_nm"]; ao.samples = 16
ao.inputs["Color"].default_value = (*S["base_lin"], 1.0)
mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["Factor"].default_value = S["ao_mix"]
mix.inputs["A"].default_value = (*S["base_lin"], 1.0); ln.new(ao.outputs["Color"], mix.inputs["B"])
mul = nd.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
ln.new(mix.outputs["Result"], mul.inputs["A"]); ln.new(f.outputs[0], mul.inputs["B"])
ln.new(mul.outputs["Result"], b.inputs["Base Color"])
sp = math_("MULTIPLY", f.outputs[0], m["specular"]); ln.new(sp.outputs[0], b.inputs["Specular IOR Level"])
me.materials.append(mat)

# environment: shadow catchers
R = S["R"]; s = 20 * R
zf = S["floor_z"]
fo = mesh_obj("boden", np.array([[-s, -s, zf], [s, -s, zf], [s, s, zf], [-s, s, zf]], float), np.array([[0, 1, 2], [0, 2, 3]]))
yw = S["wall_y"]
wo = mesh_obj("wand", np.array([[-s, yw, -s], [s, yw, -s], [s, yw, s], [-s, yw, s]], float), np.array([[0, 1, 2], [0, 2, 3]]))
fo.is_shadow_catcher = True; wo.is_shadow_catcher = True
for o_ in (fo, wo): o_.visible_glossy = False; o_.visible_diffuse = False   # no pale reflections of the bright wall on the tubes
env = bpy.data.collections.new("umgebung"); env.objects.link(fo); env.objects.link(wo)
all_ = bpy.data.collections.new("fibrillen_und_umgebung"); all_.objects.link(ob); all_.objects.link(fo); all_.objects.link(wo)

# camera
c = Vector(S["center"]); az, el = math.radians(S["az"]), math.radians(S["el"])
view = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
cam = bpy.data.objects.new("kamera", bpy.data.cameras.new("kamera")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = S["ortho_scale"]; cam.data.clip_end = 100 * R
cam.location = c + 10 * R * view; cam.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
cam.data.shift_x, cam.data.shift_y = S["shift"]
sc.camera = cam

# lights: (receivers, blockers, shadow) per light
LINK = {"key": (all_, fib, True), "fill": (all_, fib, False), "rim": (fib, fib, True), "umgebung": (env, fib, False)}
for name, (dphi, elev, ratio) in S["lights"].items():
    ph = az + math.radians(dphi); e = math.radians(elev)
    d = Vector((math.sin(ph) * math.cos(e), -math.cos(ph) * math.cos(e), math.sin(e)))
    li = bpy.data.lights.new(name, "AREA"); li.shape = "DISK"; li.size = S["light_size"]
    rec, blk, shadow = LINK[name]
    li.energy = ratio * S["key_power"]; li.use_shadow = shadow
    if name == "rim": li.specular_factor = 0.0
    lo = bpy.data.objects.new(name, li); lo.location = c + S["light_dist"] * d
    lo.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(lo)
    lo.light_linking.receiver_collection = rec; lo.light_linking.blocker_collection = blk

w = bpy.data.worlds.new("welt"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*S["bg_lin"], 1.0)
bg.inputs["Strength"].default_value = S["world_strength"]

sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        if any(d.type == t for d in prefs.devices):
            for d in prefs.devices: d.use = d.type == t
            sc.cycles.device = "GPU"; break
    except Exception:
        pass
print("device", sc.cycles.device, prefs.compute_device_type)
sc.cycles.samples = S["samples"]; sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = S["px"]; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"
sc.render.filepath = S["raw_png"]
bpy.ops.wm.save_as_mainfile(filepath=S["blend"])
bpy.ops.render.render(write_still=True)
'''


def frame_mesh(L, r, sides=16):
    """The 12 edges of the box (Blender coordinates) as closed tubes of radius r, each lengthened by r at both ends (clean corners)."""
    Lx, Ly, Lz = L
    P = np.array([[x, y, z] for x in (-Lx / 2, Lx / 2) for y in (-Lz / 2, Lz / 2) for z in (0, Ly)])
    Vs, Fs, off = [], [], 0
    for i in range(8):
        for j in range(i + 1, 8):
            if np.sum(P[i] != P[j]) != 1:
                continue
            a, b = P[i], P[j]
            t = (b - a) / np.linalg.norm(b - a)
            n = np.cross(t, [1.0, 0, 0] if abs(t[0]) < 0.9 else [0, 1.0, 0])
            n /= np.linalg.norm(n)
            m = np.cross(t, n)
            ang = 2 * np.pi * np.arange(sides) / sides
            ring = r * (np.cos(ang)[:, None] * n + np.sin(ang)[:, None] * m)
            V = np.vstack([a - r * t + ring, b + r * t + ring, [a - r * t, b + r * t]])
            k = np.arange(sides)
            k1 = (k + 1) % sides
            F = np.vstack([np.column_stack([k, k1, sides + k1]), np.column_stack([k, sides + k1, sides + k]),
                           np.column_stack([np.full(sides, 2 * sides), k1, k]),
                           np.column_stack([np.full(sides, 2 * sides + 1), sides + k, sides + k1])])
            Vs.append(V)
            Fs.append(F + off)
            off += len(V)
    return np.vstack(Vs), np.vstack(Fs)


def ortho_frame(L, az, el, aspect):
    """Camera right/up axes, the orthographic scale and the shift that centre the projected box (corners of the standing box)."""
    Lx, Ly, Lz = L
    a, e = np.radians(az), np.radians(el)
    view = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    right = np.cross(-view, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, -view)
    P = np.array([[x, y, z] for x in (-Lx / 2, Lx / 2) for y in (-Lz / 2, Lz / 2) for z in (0, Ly)])
    c = np.array([0, 0, Ly / 2])
    u, v = (P - c) @ right, (P - c) @ up
    wu, wv = u.max() - u.min(), v.max() - v.min()
    # Blender: ortho_scale and the shift both refer to the longer image side
    scale = MARGIN * (max(wu, wv * aspect) if aspect >= 1 else max(wv, wu / aspect))
    return c, scale, (float(0.5 * (u.max() + u.min()) / scale), float(0.5 * (v.max() + v.min()) / scale))


def scalebar_3d(L, px_nm, y_front):
    """Dissertation scale bar in the front plane (Blender x, z in nm): bar, black box, label position; printed points -> nm."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    Lx, Ly, _ = L
    pt = px_nm * 600.0 / 72.0
    length = Z.nice_length(Lx)
    label = Z.scalebar_label(length)
    font_nm = Z.SCALEBAR_FONT_PT * pt
    ext = TextPath((0, 0), label, size=font_nm, prop=FontProperties(fname=str(FONT))).get_extents()
    bh, pad = Z.SCALEBAR_THICK_PT * pt, Z.SCALEBAR_PAD_PT * pt
    x1 = Lx / 2 - Z.SCALEBAR_EDGE_FRACTION[0] * Lx
    z0 = Z.SCALEBAR_EDGE_FRACTION[1] * Ly
    xc = x1 - length / 2
    base = z0 + bh + 0.5 * pad - ext.y0                       # ink bottom of the label 0.5 pad above the bar (as scalebar_box)
    left, right = min(x1 - length, xc - ext.width / 2), max(x1, xc + ext.width / 2)
    return {"length_nm": length, "label": label, "font_nm": font_nm, "y": float(y_front),
            "bar": [x1 - length, x1, z0, z0 + bh], "box": [left - pad, right + pad, z0 - pad, base + ext.y1 + pad],
            "text_x": xc, "text_base_z": base, "pt_nm": pt}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bild", default=C.D13_IMAGE)
    ap.add_argument("--lam", type=float, default=1.0)
    ap.add_argument("--samples", type=int, default=256)
    ap.add_argument("--breite", default="half")
    ap.add_argument("--ratio", type=float, default=1.0)
    ap.add_argument("--stem", default=None)
    a = ap.parse_args()
    out = Z.folder(SUB)
    stem = a.stem or f"render_demo_{a.bild}_lam{a.lam:g}"
    w = window(a.bild, a.lam)
    L = np.asarray(w["L"], float)
    lines = blender_coords(w["lines"], L)
    V, N, F = tube_arrays(lines, C.D13_FIBRIL_D_NM / 2)
    wpx = int(round(Z.width_in(a.breite) * 600))
    hpx = int(round(wpx / a.ratio))
    c, scale, shift = ortho_frame(L, AZ_DEG, EL_DEG, wpx / hpx)
    px_nm = scale / max(wpx, hpx)
    EV, EF = frame_mesh(L, 0.5 * EDGE_PT / 72.0 * 600 * px_nm)
    bar = scalebar_3d(L, px_nm, float(V[:, 1].min()) - 1.0)   # just in front of the foremost fibril
    mesh = out / f"{stem}_mesh.npz"
    np.savez(mesh, V=V, N=N, F=F, EV=EV, EF=EF)
    R = 0.5 * float(np.linalg.norm(L))
    key_power = KEY_IRRADIANCE * np.pi * (LIGHT_DIST_R * R) ** 2   # area light: irradiance ~ P / (pi d^2) on axis
    front_y, df = -L[2] / 2, DEPTH_FOCUS_FRAC * L[2]
    depth = {"y_focus": float(front_y + df), "width": float(L[2] - df), "k": float(np.log(1 / DEPTH_END)),
             "focus_frac": DEPTH_FOCUS_FRAC, "end": DEPTH_END}
    S = {"mesh": str(mesh), "blend": str(out / f"{stem}.blend"), "raw_png": str(out / f"{stem}_roh.png"), "R": R,
         "center": c.tolist(), "az": AZ_DEG, "el": EL_DEG, "ortho_scale": scale, "shift": list(shift), "px": [wpx, hpx],
         "mat": MAT, "base_lin": srgb_to_linear(MAT["base"]), "bg_lin": srgb_to_linear(BACKGROUND), "world_strength": WORLD_STRENGTH,
         "ao_dist_nm": AO_DIST_NM, "ao_mix": AO_MIX, "depth": depth,
         "lights": LIGHTS, "light_size": LIGHT_SIZE_R * R, "light_dist": LIGHT_DIST_R * R, "key_power": float(key_power),
         "wall_y": float(max(L[2] / 2, V[:, 1].max()) + WALL_GAP_NM), "floor_z": float(min(0.0, V[:, 2].min()) - 1.0), "px_nm": px_nm, "bar": bar, "font": str(FONT), "bar_white": BAR_WHITE,
         "samples": a.samples, "image": a.bild, "lambda": a.lam, "box_nm": L.tolist(), "n_lines": len(lines),
         "axes": "Blender X = x - Lx/2, Y = depth - Lz/2, Z = Ly - y (network x right, y down, depth into the sample)"}
    sj = out / f"{stem}.json"
    sj.write_text(json.dumps(S, indent=1), encoding="utf-8")
    bp = out / f"{stem}_blender.py"
    bp.write_text(BPY, encoding="utf-8")
    r = subprocess.run([str(BLENDER), "-b", "--factory-startup", "--python", str(bp), "--", str(sj)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    log = r.stdout + r.stderr
    (out / f"{stem}_blender.log").write_text(log, encoding="utf-8")
    if r.returncode != 0 or not Path(S["raw_png"]).exists():
        print(log[-4000:])
        raise RuntimeError("Blender render failed")
    print([ln_ for ln_ in log.splitlines() if ln_.startswith("device")])
    raw = np.asarray(Image.open(S["raw_png"]), float)
    raw = raw / (65535.0 if raw.max() > 255 else 255.0)
    rgb, alpha = raw[..., :3], raw[..., 3:4]
    bg = np.array([int(BACKGROUND[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    img = rgb * alpha + bg * (1 - alpha)                  # straight alpha over the background colour
    Image.fromarray(np.round(255 * np.clip(img, 0, 1)).astype(np.uint8)).save(out / f"{stem}.png", dpi=(600, 600))
    mesh.unlink()
    print(out / f"{stem}.png", wpx, hpx, len(F), "triangles", f"{px_nm:.3f} nm/px, scale bar {bar['length_nm']:g} nm")


if __name__ == "__main__":
    main()
