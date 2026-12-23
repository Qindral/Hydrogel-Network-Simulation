"""
Off-screen version of the 3D view of HTML_Seiten/34_rek1_perspektive.html (scripts/grafiken_data/ansicht_rek1_template.html) at print
resolution (user, 2026-12-21: "wähle den renderer von: 34_rek1_perspektive.html aber mit viridis bright für Z=0 und dunkler ...
render die fibrillen nicht als kugeln oder zylinder abschnitte sondern als durchgehende rohre mit kappen an den Enden").

Same three.js r128 scene as the page, run in headless Chrome: MeshStandardMaterial (roughness 0.55, metalness 0.05, vertex colours),
hemisphere light 0.7, sun 0.7 from (200, -400, 600), head light 0.35 from the camera, white background, perspective camera of the saved
JSON (position, focal point, up, vertical view angle). Differences from the page:
  tubes    every line is ONE closed mesh with flat ends and sharp edges (flat_tube; user, 2026-12-21: "eckige kanten") instead of
           open TubeGeometry pieces;
  shadow   the sun casts shadows on the rods and on the floor of the box (user, 2026-12-21: "dürfen sie schatten auf sich und dem Boden
           werfen"); floor = invisible plane, only its shadow is drawn (FLOOR_SHADOW), within the box outline;
  colour   viridis reversed: bright (yellow) at depth 0, dark (violet) at the bottom of the box, from the depth of the centre line;
  light    all lights x LIGHT_SCALE (see there), so that the bright colours do not clip;
  box      black, 0.8 pt at every depth (figure rules) instead of the 1 px grey WebGL line.
Coordinates: plot frame of the page (x right, y up = -image y, z up = -depth, origin = top left corner of the crop at the top layer).
Needs internet for three.js, as the page.
"""
import base64
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

import _dez as Z

CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
LIGHT_SCALE = 0.72        # set by Claude: with the lights of the page (sum up to 1.75) yellow clips to a flat tone
FLOOR_SHADOW = 0.35       # set by Claude: opacity of the shadow on the white floor
PAGE = """<!DOCTYPE html><html><body style="margin:0;background:#fff;overflow:hidden"><script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const D = /*D*/null;
const arr = (s, T) => new T(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer);
const R = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(D.size, D.size); R.setClearColor(0xffffff);
document.body.appendChild(R.domElement); R.domElement.style.display = "block";
const S = new THREE.Scene(), g = new THREE.BufferGeometry();
g.setAttribute("position", new THREE.BufferAttribute(arr(D.V, Float32Array), 3));
g.setAttribute("normal", new THREE.BufferAttribute(arr(D.N, Float32Array), 3));
g.setAttribute("color", new THREE.BufferAttribute(arr(D.C, Float32Array), 3));
g.setIndex(new THREE.BufferAttribute(arr(D.F, Uint32Array), 1));
const rods = new THREE.Mesh(g, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.55, metalness: 0.05}));
rods.castShadow = rods.receiveShadow = true; S.add(rods); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
const [LX, LY, LZ] = D.L, floor = new THREE.Mesh(new THREE.PlaneGeometry(LX, LY), new THREE.ShadowMaterial({opacity: D.floor}));
floor.position.set(LX / 2, -LY / 2, -LZ); floor.receiveShadow = true; S.add(floor);
const q = D.light;
S.add(new THREE.HemisphereLight(0xffffff, 0x445566, 0.7 * q));
const sun = new THREE.DirectionalLight(0xffffff, 0.7 * q); sun.position.set(200, -400, 600); S.add(sun);
// same direction as on the page; moved to the box so that the shadow map covers it
const half = 0.55 * Math.hypot(LX, LY, LZ), ctr = new THREE.Vector3(LX / 2, -LY / 2, -LZ / 2), sd = sun.position.clone().normalize();
sun.target.position.copy(ctr); S.add(sun.target); sun.position.copy(ctr).addScaledVector(sd, 3 * half); sun.castShadow = true;
Object.assign(sun.shadow.camera, {left: -half, right: half, top: half, bottom: -half, near: half, far: 5 * half});
sun.shadow.mapSize.set(8192, 8192); sun.shadow.radius = 3; sun.shadow.normalBias = 0.25; sun.shadow.bias = -0.0002;
const head = new THREE.DirectionalLight(0xffffff, 0.35 * q); head.position.fromArray(D.eye); S.add(head);
const cam = new THREE.PerspectiveCamera(D.fov, 1, 1, 1e5); cam.up.fromArray(D.up); cam.position.fromArray(D.eye);
cam.lookAt(new THREE.Vector3().fromArray(D.focal));
if (D.window) cam.setViewOffset(1, 1, D.window[0], D.window[1], D.window[2], D.window[2]);
const black = new THREE.MeshBasicMaterial({color: 0});
for (const [a, b, ra, rb] of D.edges) {
  const A = new THREE.Vector3().fromArray(a), B = new THREE.Vector3().fromArray(b), d = new THREE.Vector3().subVectors(B, A);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rb, ra, d.length(), 16), black);
  m.position.copy(A).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); S.add(m);
  for (const [p, r] of [[A, ra], [B, rb]]) { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), black); s.position.copy(p); S.add(s); }
}
R.render(S, cam);
</script></body></html>"""


def view_axes(cam):
    eye, foc = np.asarray(cam["position"], float), np.asarray(cam["focal_point"], float)
    f = (foc - eye) / np.linalg.norm(foc - eye)
    r = np.cross(f, cam["up"])
    r /= np.linalg.norm(r)
    return eye, f, r, np.cross(r, f)


def project(P, cam, size):
    """Pixel (column, row from the top) of plot-frame points in a square image of `size` px."""
    eye, f, r, u = view_axes(cam)
    Q = np.atleast_2d(np.asarray(P, float)) - eye
    s = 0.5 * size / np.tan(np.radians(cam["view_angle_deg"] / 2)) / (Q @ f)
    p = np.column_stack([0.5 * size + s * (Q @ r), 0.5 * size - s * (Q @ u)])
    x0, y0, w = cam.get("window", (0.0, 0.0, 1.0))
    return (p - size * np.array([x0, y0])) / w


def transfer(cam, crop0, depth0, L):
    """Saved camera of a crop (w0 x h0, depth0) for a box L of another size: focal point at the same relative place in the box, same
    viewing direction and angle, distance x (Lx / w0), so the crop has the same size in the image. L = saved box: unchanged."""
    s = L[0] / crop0[0]
    foc = np.asarray(cam["focal_point"], float)
    off = np.asarray(cam["position"], float) - foc
    f2 = foc * np.array([L[0] / crop0[0], L[1] / crop0[1], L[2] / depth0])
    return dict(cam, position=(f2 + s * off).tolist(), focal_point=f2.tolist())


def fit(cam, P, bar, size, below_bar_px, margin=0.02):
    """Camera with a "window" (left, top, side; fractions of the original image): the square part of the image plane, moved and scaled
    only (eye, direction and perspective unchanged), that holds the points P and the scale bar with below_bar_px free below it."""
    q, b = project(P, cam, size), project(bar, cam, size)
    a = np.vstack([q, b])
    x0, x1, y0, y1, yb = a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), b[:, 1].max()
    free = size * (1 - 2 * margin)
    zoom = min(free / (x1 - x0), free / (y1 - y0), (free - below_bar_px) / (yb - y0))
    height = max(zoom * (y1 - y0), zoom * (yb - y0) + below_bar_px)
    left, top = x0 - 0.5 * (size - zoom * (x1 - x0)) / zoom, y0 - 0.5 * (size - height) / zoom
    return dict(cam, window=[left / size, top / size, 1 / zoom])


def fit_rect(cam, P, bar, width, height, below_bar_px, margin=0.02):
    """As fit, for a width x height image (height <= width): the window is chosen so that P and the scale bar lie inside the top
    `height` rows of the square width x width render, centred in that rectangle; crop the render to those rows (render(..., rows=height))."""
    q, b = project(P, cam, width), project(bar, cam, width)
    a = np.vstack([q, b])
    x0, x1, y0, y1, yb = a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), b[:, 1].max()
    free_w, free_h = width - 2 * margin * height, height * (1 - 2 * margin)
    zoom = min(free_w / (x1 - x0), free_h / (y1 - y0), (free_h - below_bar_px) / (yb - y0))
    tall = max(zoom * (y1 - y0), zoom * (yb - y0) + below_bar_px)
    left, top = x0 - 0.5 * (width - zoom * (x1 - x0)) / zoom, y0 - 0.5 * (height - tall) / zoom
    return dict(cam, window=[left / width, top / width, 1 / zoom])


def flat_tube(p, r, sides=64):
    """Closed tube around the polyline p with flat end discs perpendicular to the axis; the rim vertices are doubled (radial and axial
    normal), so the edge is sharp. Returns vertices, normals, triangles, z of the centre line at every vertex."""
    from hydrosim import tube_render as TR
    p = np.asarray(p, float)
    T, N, B = TR.frames(p)
    ang = 2 * np.pi * np.arange(sides) / sides
    d = np.cos(ang)[None, :, None] * N[:, None] + np.sin(ang)[None, :, None] * B[:, None]        # points x sides x 3
    V = (p[:, None] + r * d).reshape(-1, 3)
    j, i = np.meshgrid(np.arange(sides), np.arange(len(p) - 1))
    a, b, c, e = i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j
    F = [np.column_stack([a.ravel(), b.ravel(), c.ravel()]), np.column_stack([a.ravel(), c.ravel(), e.ravel()])]
    Vs, Ns, zc, n = [V], [d.reshape(-1, 3)], [np.repeat(p[:, 2], sides)], len(V)
    k = np.arange(sides)
    for q, t, ring, flip in ((p[0], -T[0], d[0], True), (p[-1], T[-1], d[-1], False)):
        Vs.append(np.vstack([q + r * ring, q]))
        Ns.append(np.tile(t, (sides + 1, 1)))
        zc.append(np.full(sides + 1, q[2]))
        f = np.column_stack([np.full(sides, n + sides), n + k, n + (k + 1) % sides])
        F.append(f[:, [0, 2, 1]] if flip else f)
        n += sides + 1
    return np.vstack(Vs), np.vstack(Ns), np.vstack(F), np.concatenate(zc)


def flat_tubes(lines, radius, smooth_nm=2.0, step_nm=1.0):
    from hydrosim import tube_render as TR
    out, off = [], 0
    for P in lines:
        V, N, F, z = flat_tube(TR.smooth_line(P, smooth_nm, step_nm), radius)
        out.append((V, N, F + off, z))
        off += len(V)
    return [np.concatenate(x) for x in zip(*out)]


def render(lines, radius, L, cam, size, edge_px, supersample=2, rows=None):
    """lines: centre lines in the plot frame. Returns the RGB image (size x size, or its top `rows` rows: fit_rect) and the largest
    distance (px) between the box corners projected here and the next black pixel of the rendered box (camera check, visible corners
    only)."""
    from PIL import Image
    from matplotlib import colormaps
    from scipy.spatial import cKDTree
    n = size * supersample
    V, N, F, zc = flat_tubes(lines, radius)
    V, N, F = V.astype(np.float32), N.astype(np.float32), F.astype(np.uint32)
    col = colormaps["viridis_r"](np.clip(-zc / L[2], 0, 1))[:, :3].astype(np.float32)
    eye, f, _, _ = view_axes(cam)
    per_px = 2 * np.tan(np.radians(cam["view_angle_deg"] / 2)) / n * cam.get("window", (0, 0, 1.0))[2]    # nm per pixel and nm of depth
    off = np.array([0, -L[1], -L[2]])
    edges = [[(a + off).tolist(), (b + off).tolist()] + [0.5 * edge_px * supersample * per_px * float((p + off - eye) @ f) for p in (a, b)]
             for a, b in Z.box_edges(L)]
    b64 = lambda x: base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()  # noqa: E731
    data = dict(size=n, V=b64(V), N=b64(N), C=b64(col), F=b64(F.ravel()), light=LIGHT_SCALE, L=[float(v) for v in L], floor=FLOOR_SHADOW, eye=eye.tolist(), up=cam["up"],
                focal=list(cam["focal_point"]), fov=cam["view_angle_deg"],
                window=cam.get("window"), edges=edges)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        page, png = Path(t) / "r.html", Path(t) / "r.png"
        page.write_text(PAGE.replace("/*D*/null", json.dumps(data)), encoding="utf-8")
        run = subprocess.run([str(CHROME), "--headless=new", f"--user-data-dir={t}\\p", "--hide-scrollbars", "--force-device-scale-factor=1",
                              f"--window-size={n},{n}", "--virtual-time-budget=20000", f"--screenshot={png}", page.as_uri()],
                             capture_output=True, text=True, timeout=180)
        if not png.exists():
            raise RuntimeError(f"Chrome wrote no image: {run.stderr[-800:]}")
        img = Image.open(png).convert("RGB")
        img.load()
    if img.size != (n, n):
        raise RuntimeError(f"Chrome image {img.size}, expected {n} x {n}")
    a = np.asarray(img)
    dark = np.argwhere(a.max(axis=2) < 10)
    if len(dark) == 0:
        raise RuntimeError("empty render (three.js not loaded?)")
    corners = project(np.array([[x, y, z] for x in (0, L[0]) for y in (0, -L[1]) for z in (0, -L[2])]), cam, n)
    inside = np.all((corners > 0) & (corners < n), axis=1)
    err = cKDTree(dark[:, ::-1] + 0.5).query(corners[inside])[0]
    out = np.asarray(img.resize((size, size), Image.LANCZOS))
    return (out if rows is None else out[:rows]), float(np.sort(err)[: max(4, len(err) // 2)].max()) / supersample
