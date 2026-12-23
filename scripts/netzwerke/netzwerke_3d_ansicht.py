"""
Torch Simulation (V1) and Gauss Simulation (V3) of every image side by side in 3D, with their depth distributions (user, 2026-12-11:
"könntest du mir die Rekonstruktionen von TOrch und Gauß zusammen anzeigen? am besten als 3D bild indem beide Netze nebeneinander
angezeigt werden und mit einer z-verteilung").

Networks (hydrosim.recon.netzwerke, nothing recomputed): Gauss = gauss_network (standard depth law C.NET_DEPTH_LAW, 2-6 points per
fibril); Torch = torch_network from the frozen archive, cut to the field of the Gauss network (clip_to), so both show the same
829 x 553 nm. Slab depth D: Torch its visible depth, Gauss the C.NET_SLAB_QUANTILE of z (as everywhere in the pipelines).
Depth distribution: length weighted (centre lines resampled every 0.5 nm), bins 2 nm. Depth against depth at the matched points
(netzwerke.compare, C.NET_MATCH_NM).

Output C.NET_OUT/Ansicht_3D/:
  <image>.pdf (+ .png): A Torch, B Gauss as tubes of radius C.OCC_TUBE_RADIUS_NM, depth drawn EXAG = 3x, coloured by depth on one scale
                       0 .. larger D of the two; C depth distributions; D Gauss depth against Torch depth;
  tiefenverteilung_alle.pdf (+ .png): depth distributions of all images; ansicht_3d.json: numbers.
HTML_Seiten/41_netzwerke_3d_torch_gauss.html: both networks of the chosen image side by side, rotated together (three.js r128 from a
CDN, needs internet; depth exaggeration selectable, SEM field as floor), depth distribution as SVG, table of all images; entry in
00_Inhaltsverzeichnis.html.

Run from file: scripts/netzwerke/netzwerke_3d_ansicht.py [--bilder NAME ...] [--ohne-pdf]
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from hydrosim import config as C  # noqa: E402
from hydrosim import plotting as PL  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

OUT = Path(C.NET_OUT) / "Ansicht_3D"
PAGES = Path(C.OUTPUT_ROOT) / "HTML_Seiten"
PAGE = PAGES / "41_netzwerke_3d_torch_gauss.html"
COLS = {"torch": PL.CAT_B[0], "gauss": PL.SINGLE[0]}
NAMES = {"torch": "Torch Simulation (V1)", "gauss": "Gauss Simulation (V3)"}
STEP_JS_NM = 3.0            # centre lines on the page: one point every 3 nm (display only)
EXAG = 3.0                  # depth drawn 3x in the PDF views (display only, as HTML page 29)


def short(image):
    return image.replace("20mg_", "")


def depths(net):
    return np.concatenate([NW.resample(q, 0.5)[:, 2] for q in net.rods])


def stats(z, D):
    p = np.percentile(z, [5, 25, 50, 75, 95])
    return {"D_nm": float(D), "p5_nm": p[0], "q1_nm": p[1], "median_nm": p[2], "q3_nm": p[3], "p95_nm": p[4], "max_nm": float(z.max()),
            "top_fraction_z_lt_0p5": float(np.mean(z < 0.5))}


def render(net, zmax, elev, azim, size=1700):
    from scripts.figures import figures_data_chapter as FD
    W, H, D = net.box
    o = np.array([*net.origin, 0.0])
    s = np.array([1.0, 1.0, EXAG])
    tubes = [(FD.to_plot((np.asarray(q, float) - o) * s), np.asarray(q, float)[:, 2]) for q in net.rods if len(q) >= 2]
    img = FD.render3d(tubes, (0.0, zmax), C.OCC_TUBE_RADIUS_NM, box=(0.0, W, -H, 0.0, -EXAG * D, 0.0), size=size, elev=elev, azim=azim)
    ink = np.any(img[..., :3] < 250, axis=2)
    r, c = np.nonzero(ink)
    return img[max(r.min() - 10, 0):r.max() + 10, max(c.min() - 10, 0):c.max() + 10]


def hist_axes(ax, zs, Ds, zmax, legend=True, fs=6):
    bins = np.arange(0, zmax + 2.0, 2.0)
    for k in ("torch", "gauss"):
        ax.hist(zs[k], bins=bins, histtype="step", density=True, color=COLS[k], lw=1.1,
                label=f"{NAMES[k].split(' ')[0]}: Median {np.median(zs[k]):.0f} nm, D {Ds[k]:.0f} nm")
        ax.axvline(Ds[k], color=COLS[k], lw=0.6, ls=PL.DASH_THEORY)
    ax.set_xlim(0, zmax)
    ax.set_xlabel("Tiefe z (nm)")
    ax.set_ylabel("Längenanteil (nm$^{-1}$)")
    if legend:
        ax.legend(fontsize=fs, frameon=True, framealpha=0.9, edgecolor="none", loc="upper right")


def figure_image(image, nets, zs, comp, path):
    Ds = {k: n.box[2] for k, n in nets.items()}
    zmax = max(Ds.values())
    imgs = {k: render(n, zmax, 24.0, -58.0) for k, n in nets.items()}
    P = comp["points"]
    with PL.style():
        fig = plt.figure(figsize=(PL.WIDTH["full"], 5.6), constrained_layout=True)
        gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
        for j, k in enumerate(("torch", "gauss")):
            ax = fig.add_subplot(gs[0, j])
            ax.imshow(imgs[k])
            ax.axis("off")
            ax.set_title(f"{NAMES[k]}: D = {Ds[k]:.0f} nm", fontsize=7)
            PL.panel_label(ax, "AB"[j], x=-0.02, y=1.06)
        sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(0, zmax))
        cb = fig.colorbar(sm, ax=fig.axes[:2], orientation="vertical", shrink=0.7, pad=0.01)
        cb.set_label("Tiefe z (nm)")
        ax = fig.add_subplot(gs[1, 0])
        hist_axes(ax, zs, Ds, 1.25 * zmax)
        PL.panel_label(ax, "C", x=-0.2, y=1.08)
        ax = fig.add_subplot(gs[1, 1])
        idx = np.random.default_rng(0).choice(len(P), min(5000, len(P)), replace=False)
        ax.plot(P[idx, 2], P[idx, 3], ".", ms=1, color=COLS["gauss"], alpha=0.35)
        lim = 1.25 * zmax
        ax.plot([0, lim], [0, lim], "k", lw=0.6, ls=PL.DASH_THEORY)
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_aspect("equal")
        ax.set_xlabel("Tiefe Torch (nm)")
        ax.set_ylabel("Tiefe Gauss (nm)")
        ax.text(0.03, 0.97, f"Spearman {comp['spearman']:.2f}\nSteigung {comp['slope']:.2f}\nΔz Median {comp['dz_median_nm']:+.1f} nm",
                transform=ax.transAxes, va="top", fontsize=6)
        PL.panel_label(ax, "D", x=-0.25, y=1.08)
        fig.suptitle(f"{short(image)} (3D-Ansichten: Tiefe {EXAG:g}× überhöht)", fontsize=8)
        fig.savefig(path.with_suffix(".pdf"), dpi=600)
        fig.savefig(path.with_suffix(".png"), dpi=200)
        plt.close(fig)


def figure_all(all_z, all_D, path):
    n = len(all_z)
    ncol = 3
    nrow = int(np.ceil(n / ncol))
    zmax = 1.25 * max(max(d.values()) for d in all_D.values())
    with PL.style():
        fig, axs = plt.subplots(nrow, ncol, figsize=(PL.WIDTH["full"], 1.75 * nrow + 0.3), sharex=True, constrained_layout=True)
        axs = np.atleast_1d(axs).ravel()
        for ax, im in zip(axs, all_z):
            hist_axes(ax, all_z[im], all_D[im], zmax, legend=False)
            ax.set_title(short(im), fontsize=7)
            ax.text(0.97, 0.95, "\n".join(f"{k[0].upper()}: Med {np.median(all_z[im][k]):.0f}, D {all_D[im][k]:.0f}" for k in ("torch", "gauss")),
                    transform=ax.transAxes, ha="right", va="top", fontsize=5)
        for ax in axs[n:]:
            ax.axis("off")
        h = [plt.Line2D([], [], color=COLS[k], lw=1.1) for k in ("torch", "gauss")]
        fig.legend(h, [NAMES[k] for k in ("torch", "gauss")], loc="outside lower center", ncol=2, fontsize=6, frameon=False)
        fig.savefig(path.with_suffix(".pdf"))
        fig.savefig(path.with_suffix(".png"), dpi=200)
        plt.close(fig)


def hist_svg(zs, Ds):
    zmax = 1.25 * max(Ds.values())
    with PL.style():
        fig, ax = plt.subplots(figsize=(3.4, 2.3), constrained_layout=True)
        hist_axes(ax, zs, Ds, zmax, fs=5.5)
        buf = io.StringIO()
        fig.savefig(buf, format="svg")
        plt.close(fig)
    s = buf.getvalue()
    return s[s.find("<svg"):]


def floor_jpeg(image, width=900):
    from PIL import Image
    obs = np.load(NW.gauss_dir(image) / "observed.npy").astype(float)
    lo, hi = np.percentile(obs, [0.5, 99.8])
    u8 = (np.clip((obs - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(u8)
    im = im.resize((width, int(round(width * obs.shape[0] / obs.shape[1]))), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def lines_js(net):
    W, H, _ = net.box
    ox, oy = net.origin
    out = []
    for q in net.rods:
        r = NW.resample(q, STEP_JS_NM)
        if len(r) < 2:
            continue
        xyz = np.column_stack([r[:, 0] - ox - W / 2, -(r[:, 1] - oy - H / 2), r[:, 2]])
        out.append(np.round(xyz, 1).ravel().tolist())
    return out


def index_entry(page, title, text, date="2026-12-11"):
    idx = PAGES / "00_Inhaltsverzeichnis.html"
    s = idx.read_text(encoding="utf-8")
    row = f'<tr><td>{date}</td><td><a href="{page.name}">{title}</a></td><td>{text}</td><td>nur lokal</td></tr>'
    pat = re.compile(r'<tr><td>[^<]*</td><td><a href="' + re.escape(page.name) + r'">.*?</tr>', re.S)
    s = pat.sub(lambda m: row, s) if pat.search(s) else s.replace("</tbody></table>", row + "\n</tbody></table>", 1)
    idx.write_text(s, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Torch and Gauss networks side by side in 3D with depth distributions")
    ap.add_argument("--bilder", nargs="*", default=list(C.NET_IMAGES))
    ap.add_argument("--ohne-pdf", action="store_true", help="only the HTML page (no pyvista renderings)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    res, all_z, all_D, page_imgs = {}, {}, {}, []
    for im in args.bilder:
        G = NW.gauss_network(im)
        T = NW.clip_to(NW.torch_network(im), G)
        nets = {"torch": T, "gauss": G}
        zs = {k: depths(n) for k, n in nets.items()}
        Ds = {k: n.box[2] for k, n in nets.items()}
        comp = NW.compare(T, G, points=True)
        all_z[im], all_D[im] = zs, Ds
        res[im] = {"stats": {k: stats(zs[k], Ds[k]) for k in nets},
                   "length_um": {k: sum(NW.length3d(q) for q in n.rods) * 1e-3 for k, n in nets.items()},
                   "n_rods": {k: len(n.rods) for k, n in nets.items()},
                   "compare": {q: comp[q] for q in ("spearman", "slope", "dz_median_nm", "rms_after_offset_nm", "dxy_median_nm",
                                                    "matched_share_of_A", "matched_share_of_B")},
                   "field_nm": list(G.box[:2])}
        if not args.ohne_pdf:
            figure_image(im, nets, zs, comp, OUT / im)
        page_imgs.append({"name": im, "short": short(im), "W": G.box[0], "H": G.box[1], "D": Ds,
                          "torch": lines_js(T), "gauss": lines_js(G), "floor": floor_jpeg(im), "hist": hist_svg(zs, Ds)})
        s = res[im]["stats"]
        print(f"  {im}: D torch {s['torch']['D_nm']:.1f} / gauss {s['gauss']['D_nm']:.1f} nm, median {s['torch']['median_nm']:.1f} / "
              f"{s['gauss']['median_nm']:.1f} nm, Spearman {comp['spearman']:.2f}", flush=True)
    figure_all(all_z, all_D, OUT / "tiefenverteilung_alle")
    (OUT / "ansicht_3d.json").write_text(json.dumps({"date": "2026-12-11", "tube_radius_nm": C.OCC_TUBE_RADIUS_NM,
                                                      "depth_law_gauss": {im: NW.depth_law(im) for im in C.NET_IMAGES}, "images": res}, indent=1, default=float),
                                         encoding="utf-8")
    write_html(page_imgs, res, OUT / "tiefenverteilung_alle.png")
    print(OUT, PAGE)


def write_html(page_imgs, res, overview_png):
    from matplotlib import colormaps
    lut = [[round(float(v), 4) for v in colormaps["viridis"](t)[:3]] for t in np.linspace(0, 1, 17)]
    data = {"images": page_imgs, "lut": lut, "R": C.OCC_TUBE_RADIUS_NM}
    f = lambda v, d=0: f"{v:.{d}f}"
    rows = "".join(
        f"<tr><td>{short(im)}</td>"
        + "".join(f"<td>{f(r['stats'][k]['D_nm'])}</td><td>{f(r['stats'][k]['median_nm'])}</td>"
                  f"<td>{f(r['stats'][k]['q1_nm'])}–{f(r['stats'][k]['q3_nm'])}</td><td>{f(r['stats'][k]['max_nm'])}</td>"
                  f"<td>{f(r['length_um'][k], 1)}</td>" for k in ("torch", "gauss"))
        + f"<td>{r['compare']['spearman']:.2f}</td><td>{r['compare']['slope']:.2f}</td><td>{r['compare']['dz_median_nm']:+.1f}</td></tr>"
        for im, r in res.items())
    png = base64.b64encode(overview_png.read_bytes()).decode()
    page = TEMPLATE.replace("__ROWS__", rows).replace("__OVERVIEW__", png).replace("__DATA__", json.dumps(data, separators=(",", ":")))
    page = page.replace("__PDFDIR__", "../Netzwerke_Torch_Gauss/Ansicht_3D/")
    PAGE.write_text(page, encoding="utf-8")
    meds = [r["stats"] for r in res.values()]
    index_entry(PAGE, "Torch und Gauss nebeneinander in 3D, mit Tiefenverteilung",
                f"{len(res)} Bilder, beide Netze im gleichen Feld, gemeinsam drehbar (three.js), Tiefenverteilung je Bild und gesamt. "
                f"Median z Torch {min(m['torch']['median_nm'] for m in meds):.0f}–{max(m['torch']['median_nm'] for m in meds):.0f} nm, "
                f"Gauss {min(m['gauss']['median_nm'] for m in meds):.0f}–{max(m['gauss']['median_nm'] for m in meds):.0f} nm.")


TEMPLATE = r"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>41 Torch und Gauss in 3D</title>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600&family=Source+Sans+3:wght@400;600&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>
body{font-family:'Source Sans 3',sans-serif;max-width:1400px;margin:1.5em auto;padding:0 1.2em;color:#1d2626;background:#f6f8f8;line-height:1.5}
h1,h2{font-family:'Barlow Condensed',sans-serif;font-weight:600}h1{font-size:2em;margin-bottom:.2em}
.note{color:#4b5858;font-size:.92em}code{font-family:'JetBrains Mono',monospace;font-size:.88em}
.bar{display:flex;flex-wrap:wrap;gap:1em;align-items:center;margin:.6em 0;font-size:.95em}
select,button{font:inherit;padding:.15em .5em}
#wrap{position:relative;width:100%;height:620px;background:#fff;border:1px solid #d5dddd}
#c{width:100%;height:100%;display:block}
.lab{position:absolute;top:8px;font-family:'Barlow Condensed',sans-serif;font-size:1.15em;background:rgba(255,255,255,.85);padding:0 .4em}
#mid{position:absolute;top:0;bottom:0;left:50%;border-left:1px solid #d5dddd}
#cbar{position:absolute;right:12px;bottom:12px;width:180px;font-size:.8em;background:rgba(255,255,255,.85);padding:4px 6px}
#grad{height:10px;border:1px solid #999}
#msg{color:#a33}
.row2{display:flex;gap:1.5em;flex-wrap:wrap;align-items:flex-start;margin-top:.8em}
.row2 svg{width:430px;height:auto;background:#fff;border:1px solid #d5dddd}
table{border-collapse:collapse;font-size:.86em;margin:.6em 0;background:#fff}td,th{border:1px solid #d5dddd;padding:.25em .5em;text-align:right}
th{background:#e6ecec}td:first-child{text-align:left}img.full{width:100%;background:#fff;border:1px solid #d5dddd}
</style></head><body>
<h1>Torch und Gauss nebeneinander in 3D</h1>
<p class="note">2026-12-11. Links die Torch Simulation (V1, eingefrorenes Archiv, auf das Feld der Gauss Simulation zugeschnitten), rechts die Gauss Simulation
(V3, Gauß-Tiefengesetz, 2–6 Punkte je Fibrille). Gleiches Feld, gleiche Farbskala der Tiefe (0 bis zum größeren D), Röhren mit 5 nm Radius,
Kasten = Schicht D des Netzes. Beide Ansichten drehen sich gemeinsam (linke Maustaste drehen, rechte verschieben, Rad zoomen).
Skript <code>scripts/netzwerke/netzwerke_3d_ansicht.py</code>.</p>
<div class="bar">
 <label>Bild <select id="sel"></select></label>
 <label>Tiefe überhöht <select id="ex"><option>1</option><option>2</option><option selected>3</option><option>5</option></select>×</label>
 <label><input type="checkbox" id="floor" checked> SEM-Bild als Boden</label>
 <button id="v0">schräg</button><button id="v1">von oben</button><button id="v2">von der Seite</button>
 <a id="pdf" href="#">PDF dieses Bildes</a>
 <span id="msg"></span>
</div>
<div id="wrap"><canvas id="c"></canvas><div id="mid"></div>
 <div class="lab" id="lt" style="left:8px"></div><div class="lab" id="lg" style="left:calc(50% + 8px)"></div>
 <div id="cbar"><div id="grad"></div><div style="display:flex;justify-content:space-between"><span>0 nm</span><span>Tiefe z</span><span id="zmax"></span></div></div>
</div>
<div class="row2"><div id="hist"></div>
<div class="note" style="max-width:520px">Tiefenverteilung längengewichtet (Mittellinien alle 0,5 nm, Klassen 2 nm), gestrichelt die Schichttiefe D
(Torch: sichtbare Tiefe des V1-Batches; Gauss: 99,5-%-Quantil von z). Das PDF zeigt zusätzlich die Gauss- gegen die Torch-Tiefe an den
zugeordneten Punkten.</div></div>
<h2>Alle Bilder</h2>
<table><tr><th rowspan="2">Bild</th><th colspan="5">Torch Simulation (V1)</th><th colspan="5">Gauss Simulation (V3)</th><th colspan="3">Gauss gegen Torch</th></tr>
<tr><th>D (nm)</th><th>Median z</th><th>Quartile</th><th>max z</th><th>Länge (µm)</th><th>D (nm)</th><th>Median z</th><th>Quartile</th><th>max z</th><th>Länge (µm)</th>
<th>Spearman</th><th>Steigung</th><th>Δz Median (nm)</th></tr>__ROWS__</table>
<img class="full" src="data:image/png;base64,__OVERVIEW__" alt="Tiefenverteilungen aller Bilder">
<p class="note"><a href="__PDFDIR__tiefenverteilung_alle.pdf">PDF</a> · Zahlen in <code>Netzwerke_Torch_Gauss/Ansicht_3D/ansicht_3d.json</code>.</p>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
<script>
const DATA = __DATA__;
const $ = id => document.getElementById(id);
const LUT = DATA.lut, R = DATA.R, RAD = 8;
let renderer, cam, controls, scenes = {torch: null, gauss: null}, cur = 0;
function lut(t){t = Math.min(1, Math.max(0, t)); const n = LUT.length - 1, i = Math.min(n - 1, Math.floor(t * n)), f = t * n - i, a = LUT[i], b = LUT[i + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];}
$("grad").style.background = "linear-gradient(to right," + LUT.map(c => `rgb(${c.map(v => Math.round(255 * v)).join(",")})`).join(",") + ")";
function exag(){return parseFloat($("ex").value);}
function dispose(sc){if(!sc) return; sc.traverse(o => {if(o.geometry) o.geometry.dispose(); if(o.material){if(o.material.map) o.material.map.dispose(); o.material.dispose();}});}
function buildScene(key){
  const im = DATA.images[cur], e = exag(), zmax = Math.max(im.D.torch, im.D.gauss), Dz = im.D[key];
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0xffffff);
  sc.add(new THREE.AmbientLight(0xffffff, 0.55));
  const dl = new THREE.DirectionalLight(0xffffff, 0.75); dl.position.set(-0.4, -0.6, 1); sc.add(dl);
  const dl2 = new THREE.DirectionalLight(0xffffff, 0.25); dl2.position.set(0.5, 0.8, 0.3); sc.add(dl2);
  const mat = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.55, metalness: 0.0});
  for(const fl of im[key]){
    const pts = []; for(let k = 0; k < fl.length; k += 3) pts.push(new THREE.Vector3(fl[k], fl[k + 1], -fl[k + 2] * e));
    if(pts.length < 2) continue;
    const curve = new THREE.CatmullRomCurve3(pts, false, "centripetal");
    const seg = Math.max(2, pts.length * 2);
    const geo = new THREE.TubeGeometry(curve, seg, R, RAD, false);
    const col = new Float32Array(geo.attributes.position.count * 3);
    for(let i = 0; i <= seg; i++){const p = curve.getPointAt(i / seg), c = lut((-p.z / e) / zmax);
      for(let j = 0; j <= RAD; j++){const v = (i * (RAD + 1) + j) * 3; col[v] = c[0]; col[v + 1] = c[1]; col[v + 2] = c[2];}}
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    sc.add(new THREE.Mesh(geo, mat));
  }
  const box = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(im.W, im.H, Dz * e)), new THREE.LineBasicMaterial({color: 0x8a9494}));
  box.position.set(0, 0, -Dz * e / 2); sc.add(box);
  if($("floor").checked){
    const tex = new THREE.TextureLoader().load(im.floor);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(im.W, im.H), new THREE.MeshBasicMaterial({map: tex, side: THREE.DoubleSide}));
    pl.position.set(0, 0, -zmax * e * 1.25 - 15); sc.add(pl);
  }
  return sc;
}
function rebuild(){
  dispose(scenes.torch); dispose(scenes.gauss);
  scenes.torch = buildScene("torch"); scenes.gauss = buildScene("gauss");
  const im = DATA.images[cur];
  $("lt").textContent = `Torch Simulation (V1) · D = ${im.D.torch.toFixed(0)} nm`;
  $("lg").textContent = `Gauss Simulation (V3) · D = ${im.D.gauss.toFixed(0)} nm`;
  $("zmax").textContent = Math.max(im.D.torch, im.D.gauss).toFixed(0) + " nm";
  $("hist").innerHTML = im.hist;
  $("pdf").href = "__PDFDIR__" + im.name + ".pdf";
}
function view(k){
  const im = DATA.images[cur], e = exag(), D = Math.max(im.D.torch, im.D.gauss) * e, s = 1.5 * Math.max(1, 1.25 / cam.aspect), W = im.W * s;
  controls.target.set(0, 0, -D / 2);
  if(k === 0) cam.position.set(-0.3 * W, -0.95 * W, 0.6 * W);
  if(k === 1) cam.position.set(0, -0.001, 1.1 * W);
  if(k === 2) cam.position.set(0, -1.2 * W, -D / 2);
  cam.lookAt(controls.target); controls.update();
}
function resize(){
  const c = renderer.domElement, w = c.clientWidth, h = c.clientHeight;
  renderer.setSize(w, h, false); cam.aspect = (w / 2) / h; cam.updateProjectionMatrix();
}
function draw(){
  requestAnimationFrame(draw);
  const c = renderer.domElement, w = c.clientWidth, h = c.clientHeight;
  renderer.setScissorTest(true);
  [["torch", 0], ["gauss", 1]].forEach(([k, i]) => {renderer.setViewport(i * w / 2, 0, w / 2, h); renderer.setScissor(i * w / 2, 0, w / 2, h);
    if(scenes[k]) renderer.render(scenes[k], cam);});
}
function init(){
  DATA.images.forEach((im, i) => {const o = document.createElement("option"); o.value = i; o.textContent = im.short; $("sel").appendChild(o);});
  if(!window.THREE || !THREE.OrbitControls){ $("msg").textContent = "3D-Ansicht nicht verfügbar: three.js konnte nicht geladen werden (Internet nötig). Die PDFs zeigen dieselben Netze.";
    $("hist").innerHTML = DATA.images[0].hist; $("sel").onchange = () => {cur = +$("sel").value; $("hist").innerHTML = DATA.images[cur].hist;}; return; }
  renderer = new THREE.WebGLRenderer({canvas: $("c"), antialias: true}); renderer.setPixelRatio(devicePixelRatio);
  cam = new THREE.PerspectiveCamera(32, 1, 1, 20000); cam.up.set(0, 0, 1);
  controls = new THREE.OrbitControls(cam, renderer.domElement);
  resize(); rebuild(); view(0); draw();
  window.addEventListener("resize", resize);
  $("sel").onchange = () => {cur = +$("sel").value; rebuild(); view(0);};
  $("ex").onchange = () => {rebuild(); view(0);};
  $("floor").onchange = rebuild;
  $("v0").onclick = () => view(0); $("v1").onclick = () => view(1); $("v2").onclick = () => view(2);
}
init();
</script>
</body></html>"""


if __name__ == "__main__":
    main()
