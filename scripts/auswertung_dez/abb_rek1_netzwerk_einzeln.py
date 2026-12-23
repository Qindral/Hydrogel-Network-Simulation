"""
Dissertation figures of the reconstructed network (user, 2026-12-22; list numbers of the user: "Fig. 4.19 wird mit folgendem
substituiert erstmal 2x2 großer ausschnitt SEM-Bild ersetzen: A SEM-Bild, mit Rekonstruktion rechts daneben B (Draufsicht), C Side
View (seite), D Cavity Distribution"; "Neue Abbildung anlegen mit A Fibrillenlänge und B Persistenzlänge"). The 2x2 figure takes the
place of abb_rek1_netzwerk (4.20 in the user's size table; until 2026-12-21: 3D crop of the 300 nm simulation window, SEM crop,
fibril length and Lp as separate files); the cavity distribution was abb_rek2_porenkennwerte_3d (4.21).
All networks: Gauss Simulation (C.RECON_PIPELINE, hydrosim.recon.netzwerke.network) with the depth model decided by the user on
2026-12-21/22 (D per image from the ladder fit with 9 nm fibrils as V1, depth limited to D, bending penalty, crossing order from the SEM
image, real occlusion; tubes 10 nm).

Figure 2x2 (abb_rek1_netzwerk_<A|B|C|D>; every panel drawn 7.8 cm wide, set to 0.5 linewidth = 6.5 cm in LaTeX (user 2026-12-22), height = width / (crop width / crop height)):
  crop      the user's crop of 20mg_50nm_500kx_013 (CROP, from the view files Data_Chapter_Draufsicht.json / Data_Chapter_seite.json,
            user 2026-12-22), rounded to the pixel grid; the same window in A-D
  A  .png   measured SEM crop, contrast 0.5-99.8 % of the whole image, scale bar of the figure rules
  B  .png   reconstruction in 3D seen from above (VIEWS["draufsicht"]), C  .png  from the front above (VIEWS["seite"]): renderer of
            _three.py (closed tubes of C.D13_FIBRIL_D_NM with flat ends, viridis reversed: bright at the top layer, shadows on the
            tubes and the box floor); cameras = the user's JSON files moved to the box of the new depth (_three.transfer), image plane
            fitted to the rectangle (_three.fit_rect); scale bar as meth_sem_ladder.py (plane of the top layer in B, of the box bottom
            in C). Box = crop x max(slab depth of the image, deepest rod in the crop + radius).
  D  .pdf   pore size of the crop (since 2026-12-22, user: "Alle Cavity werte sollen mit Hypopy berechnet werden (d_EDM)"; before:
            3D local thickness): distribution of the HyPoPy EDM values (HYPOPY_3D_EDM_FACTOR x distance to the nearest fibril surface or
            wall, mean = d_EDM,3D) of the whole reconstructed field with walls on all six faces (pores3d.slab_field, as the
            pore size of poren_3d_waende.py; user 2026-12-17 "immer mit Wänden ... zu allen Seiten"), grid CAVITY_GRID_NM, counted in
            the crop over the slab depth; volume weighted, BIN_NM bins, mean dashed.
Figure 2x1 (drawn 7.8 x 5.5 cm, set to 0.5 linewidth each):
  A  abb_rek1_netzwerk_fibrillenlaenge.pdf   3D contour length of every fibril of every 20 mg/mL reconstruction (C.NET_IMAGES_CPD_20;
            user 2026-12-22: "bei der Fibrillenlänge führe nur die 20 Milligramm pro Milliliter auf"; fibrils cut by the field border
            included, as before), probability density, 10 nm bins up to the 99th percentile, median dashed
  B  abb_rek1_netzwerk_persistenzlaenge.pdf   persistence length, the estimator decided by the user (2026-12-15: mean square
            end-to-end distance of the long top-lying fibrils, hydrosim.persistenz.select / msed, worm-like chain + noise constant),
            2D (xy projection) and 3D, pooled per concentration, 68 % bootstrap bands
Every image or plot has a CSV of the same name with its data and results (user, 2026-12-22): _A.csv (crop, pixel, contrast, scale
bar), _B.csv / _C.csv (centre lines drawn, box, camera, projection check), _D.csv (histogram, mean, median, p90, solid fraction),
_fibrillenlaenge.csv (histogram and statistics), _persistenzlaenge.csv (<R^2>(s), band, fit, Lp). Further: _daten.csv (panel overview),
_bilder.csv (per image: fibrils, lengths, Lp 2D/3D of the image alone, D), _fibrillenlaenge_einzeln.csv (every fibril),
abb_rek1_netzwerk.json, captions. Files of the 2026-12-17 version are moved to _alt_2026-12-22/ before the run.
window() (the 300 nm simulation window of a state; used by netzwerke_bilder_3d.py and render_blender.py) is kept.
Output AUSWERTUNG_DEZ/Rekonstruktion_3D.

Run from file: scripts/auswertung_dez/abb_rek1_netzwerk_einzeln.py
"""
import json
import pickle
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import _dez as Z  # noqa: E402
import _three as T3  # noqa: E402
from hydrosim import persistenz as PZ  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

K, C, PL, plt = Z.K, Z.C, Z.PL, Z.plt
SUB = "Rekonstruktion_3D"
STEM = "abb_rek1_netzwerk"
ALT = "_alt_2026-12-22"
# from user, 2026-12-22 (Data_Chapter_Draufsicht.json, Data_Chapter_seite.json; plot frame x right, y up = -image y, z up = -depth,
# origin = top left corner of the crop at the top layer): crop x0, y0, w, h in nm of the image, depth of the box when saved
CROP = {"image": "20mg_50nm_500kx_013", "crop_nm": (127.84, 22.51, 575.28, 452.76), "depth_nm": 107.465}
VIEWS = {
    "draufsicht": dict(position=[287.638, -240.62, 1577.937], focal_point=[287.638, -226.381, -53.733], up=[0, 0, 1],
                       view_angle_deg=30, bar="top"),
    "seite": dict(position=[603.888, -1268.44, 449.092], focal_point=[287.638, -226.381, -53.733], up=[0, 0, 1],
                  view_angle_deg=30, bar="bottom"),
}
PANEL_VIEW = {"B": "draufsicht", "C": "seite"}
BAR_FRONT_GAP, BAR_RIGHT_MARGIN = 0.06, 0.04       # as meth_sem_ladder.py (set by Claude)
CAVITY_GRID_NM = C.GD_PORE_GRID_NM                 # 2 nm, the grid of the 3D cavity of the states (abb_rek2 before)
BIN_NM = 8.0                                       # as abb_rek2_kavitaet_ausschnitt.py
LEN_BIN_NM = 10.0                                  # as the fibril-length panel before
WIDTH = "styleguide_half"                          # user, 2026-12-22: inserted "mit dem Faktor 0,5 Line-Width"; drawn at 7.8 cm (_dez WIDTH_CM)
LEN_CONC = 20                                     # user, 2026-12-22: "bei der Fibrillenlänge führe nur die 20 Milligramm pro Milliliter auf"
CONCS = {20: C.NET_IMAGES_CPD_20, 42: C.NET_IMAGES_CPD_42}   # every reconstructed CPD image (user, 2026-12-22)
LP_STYLE = {2: ("2D", "o", "-"), 3: ("3D", "s", (0, (1.2, 1.2)))}


def window(image=None, lam=1.0):
    """Lines of the unmirrored octant (copy 0) of the state's network.pkl, the window box (Lx, Ly, Lz) and its position in the image."""
    image = C.D13_IMAGE if image is None else image
    d = NW.state_dir(image, lam)
    net, copy = pickle.load(open(d / "network.pkl", "rb"))
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    if st["params"]["image"] != image or abs(st["params"]["lambda"] - lam) > 1e-9:
        raise ValueError(f"{d}: state of {st['params']['image']}, lambda {st['params']['lambda']}")
    L = 0.5 * np.asarray(net.box, float)
    lines = [np.asarray(q, float) for q, c in zip(net.lines, copy) if c == 0]
    kinds = [k for k, c in zip(net.kinds, copy) if c == 0]
    return {"lines": lines, "kinds": kinds, "L": L, "lo": np.asarray(net.stats["window_lo_nm"]), "hi": np.asarray(net.stats["window_hi_nm"]),
            "state_dir": d}


def archive_old(out):
    """Move the files of the 2026-12-17 version (and earlier runs of this one) to out/ALT (nothing deleted, nothing overwritten)."""
    old = sorted(p for p in out.glob(f"{STEM}*") if p.is_file())
    if not old:
        return 0
    dest = out / ALT
    dest.mkdir(exist_ok=True)
    stamp = time.strftime("%H%M%S")
    for p in old:
        t = dest / p.name
        shutil.move(str(p), str(t if not t.exists() else dest / f"{p.stem}_{stamp}{p.suffix}"))
    return len(old)


def crop_window(px):
    x0, y0, w, h = (int(round(v / px)) for v in CROP["crop_nm"])
    return x0, y0, w, h


def panel_sem(net, out):
    from hydrosim.recon import pipeline as PP
    img, meta = PP.load_image(C.OCC_BATCH_DIR / f"{CROP['image']}.tif")
    px = float(meta["pixel_nm"])
    if abs(px - net.pixel_nm) > 1e-6:
        raise ValueError(f"pixel of the TIFF {px} differs from the reconstruction {net.pixel_nm}")
    img = np.asarray(img, float)
    x0, y0, w, h = crop_window(px)
    lohi = np.percentile(img, (0.5, 99.8))
    _, _, bar = Z.image_figure(img[y0:y0 + h, x0:x0 + w], px, None, out / f"{STEM}_A", WIDTH, ratio=w / h, lo_hi=(0, 100),
                               draw=lambda ax: ax.images[0].set_clim(*lohi))
    crop = img[y0:y0 + h, x0:x0 + w]
    Z.write_data(pd.DataFrame([{"image": CROP["image"], "x0_px": x0, "y0_px": y0, "width_px": w, "height_px": h, "pixel_nm": px,
                                "x0_nm": x0 * px, "y0_nm": y0 * px, "width_nm": w * px, "height_nm": h * px,
                                "scale_bar_nm": bar["scale_bar_nm"], "grey_low": lohi[0], "grey_high": lohi[1],
                                "contrast": "0.5-99.8 % of the whole image", "grey_mean_crop": float(crop.mean()),
                                "grey_sd_crop": float(crop.std())}]), out / f"{STEM}_A")
    return (x0, y0, w, h), px, bar["scale_bar_nm"]


def crop_lines(net, win, px):
    x0, y0, w, h = win
    lo = np.array([x0 * px, y0 * px, 0.0])
    runs = [P - lo for P in NW._clip_lines(net.rods, x0 * px, (x0 + w) * px, y0 * px, (y0 + h) * px)]
    r = 0.5 * C.D13_FIBRIL_D_NM
    arc = np.array([np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for P in runs])
    lines = [P * np.array([1.0, -1.0, -1.0]) for P, a in zip(runs, arc) if a >= 2 * r]        # plot frame; shorter cuts look like discs
    zz = np.concatenate([P[:, 2] for P in runs])
    L = (w * px, h * px, max(net.box[2], float(zz.max()) + r))
    return lines, runs, L, zz


def panel_3d(lines, L, view, bar_nm, ratio, path, width=None):
    """Half-width render of width/ratio height with scale bar (PNG 600 dpi); returns camera and projection check (px)."""
    Wi = Z.width_in(width or WIDTH)
    n = int(round(Wi * 600))
    rows = int(round(n / ratio))
    r = 0.5 * C.D13_FIBRIL_D_NM
    cam = T3.transfer(view, CROP["crop_nm"][2:], CROP["depth_nm"], L)
    zb = -L[2] if view["bar"] == "bottom" else 0.0
    xr, yb = L[0] * (1 - BAR_RIGHT_MARGIN), -L[1] * (1 + BAR_FRONT_GAP)
    bar = np.array([[xr - bar_nm, yb, zb], [xr, yb, zb]])
    corners = np.array([[x, y, z] for x in (0, L[0]) for y in (0, -L[1]) for z in (0, -L[2])])
    label_px = (0.5 * Z.SCALEBAR_THICK_PT + 1.5 + 1.4 * Z.SCALEBAR_FONT_PT) * 600 / 72
    cam = T3.fit_rect(cam, np.vstack([corners, T3.flat_tubes(lines, r)[0]]), bar, n, rows, label_px)
    img, err = T3.render(lines, r, L, cam, n, Z.EDGE_PT * 600 / 72, rows=rows)
    if err > 3.0:
        raise ValueError(f"{path.name}: box corners projected here are {err:.1f} px off the rendered ones")
    ends = T3.project(bar, cam, n)
    with Z.style():
        fig = plt.figure(figsize=(Wi, Wi * rows / n))
        fig.set_layout_engine("none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(img, interpolation="none", extent=(0, n, rows, 0))
        ax.plot(ends[:, 0], ends[:, 1], color="black", lw=Z.SCALEBAR_THICK_PT, solid_capstyle="butt")
        ax.annotate(Z.scalebar_label(bar_nm), (ends[:, 0].mean(), ends[:, 1].max()), xytext=(0, -0.5 * Z.SCALEBAR_THICK_PT - 1.5),
                    textcoords="offset points", ha="center", va="top", fontsize=Z.SCALEBAR_FONT_PT, color="black")
        ax.set_xlim(0, n)
        ax.set_ylim(rows, 0)
        ax.set_axis_off()
        Z.save_png(fig, path)
    return cam, err


def pore_edm(net, win, px):
    """HyPoPy EDM values of the pore voxels in the crop (user, 2026-12-22: "Alle Cavity werte sollen mit Hypopy berechnet werden
    (d_EDM)"): HYPOPY_3D_EDM_FACTOR x distance to the nearest fibril surface or wall (hydrosim.pores3d.edm_pore_diameter, as
    poren_3d_waende.py) of the walled whole field (pores3d.slab_field), counted in the crop over the slab depth; their mean is d_EDM,3D.
    Until 2026-12-22: 3D local thickness (cavity). Returns (values, solid fraction, slab depth)."""
    from hydrosim.recon import pores3d as RP
    o = np.array([net.origin[0], net.origin[1], 0.0])
    W, H, D = (float(v) for v in net.box)
    h = CAVITY_GRID_NM
    F, zc = RP.slab_field([np.asarray(q, float) - o for q in net.rods], W, H, D, h, 0.5 * C.D13_FIBRIL_D_NM)
    x0, y0, w, hh = win
    xs, ys = np.arange(F.shape[0]) * h + o[0], np.arange(F.shape[1]) * h + o[1]
    cx = (xs >= x0 * px) & (xs <= (x0 + w) * px)
    cy = (ys >= y0 * px) & (ys <= (y0 + hh) * px)
    cz = (zc >= 0.0) & (zc <= D)
    Fc = F[np.ix_(cx, cy, cz)]
    return C.HYPOPY_3D_EDM_FACTOR * Fc[Fc > 0].astype(float), float((Fc <= 0).mean()), D


def fig_pore_edm(v, ratio, path, width=None):
    """Distribution of the EDM values (factor x wall distance) of the pore voxels; dashed: their mean = d_EDM,3D."""
    e = np.arange(0, np.ceil(v.max() / BIN_NM) * BIN_NM + BIN_NM, BIN_NM)
    cnt = np.histogram(v, bins=e)[0]
    dens = cnt / (cnt.sum() * np.diff(e))
    mean = float(v.mean())
    W = Z.width_in(width or WIDTH)
    with Z.style():
        fig, ax = plt.subplots(figsize=(W, W / ratio), layout="constrained")
        ax.stairs(dens, e, fill=True, color=PL.SINGLE[0], alpha=0.6, lw=0)
        ax.stairs(dens, e, color=PL.SINGLE[1], lw=Z.DATA_LW)
        ax.axvline(mean, ymax=0.8, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label=rf"$d_\mathrm{{EDM}}$ ({mean:.0f} nm)")
        ax.set_xlim(0, e[-1])
        ax.set_ylim(0, 1.45 * dens.max())
        ax.set_xlabel(rf"{C.HYPOPY_3D_EDM_FACTOR:g} $\times$ wall distance (nm)")
        ax.set_ylabel("Density $p$ (1/nm)")
        ax.legend(loc="upper left")
        Z.save_plot(fig, path)
    return pd.DataFrame({"bin_low_nm": e[:-1], "bin_high_nm": e[1:], "voxels": cnt, "probability_density_per_nm": dens,
                         "d_edm_nm": mean, "median_nm": float(np.median(v)), "p90_nm": float(np.percentile(v, 90)),
                         "edm_factor": C.HYPOPY_3D_EDM_FACTOR})


def fibril_rows(nets):
    rows = []
    for im, net in nets.items():
        W, H, _ = net.box
        x0, y0 = net.origin
        sel = PZ.select(net.fibrils, (x0, x0 + W, y0, y0 + H))
        for r in sel:
            q = np.asarray(net.fibrils[r["index"]], float)
            rows.append({"image": im, "conc_mg_ml": int(im.split("mg_")[0]), "fibril": r["index"], "length_3d_nm": NW.length3d(q),
                         **{k: r[k] for k in ("length_xy_nm", "long", "top", "complete", "selected") if k in r}})
    return pd.DataFrame(rows)


def lp_images(c):
    """Images pooled for the Lp fit of concentration c: all of CONCS[c] except C.LP_POOL_EXCLUDE (user 2026-12-22)."""
    return [im for im in CONCS[c] if im not in C.LP_POOL_EXCLUDE]


def lp_fit(nets, images, F):
    sel = F[F.image.isin(images) & F.selected]
    lines = [np.asarray(nets[im].fibrils[i], float) for im, i in zip(sel.image, sel.fibril)]
    res = {d: PZ.msed(lines, d, dist=PZ.distances(lines, d)) for d in LP_STYLE}
    return res, len(lines)


def fig_lengths(F, path):
    """Length histogram of the LEN_CONC fibrils only; returns the histogram table (the CSV of the figure)."""
    v = F[F.conc_mg_ml == LEN_CONC].length_3d_nm.to_numpy()
    edges = np.arange(0, np.percentile(v, 99) + LEN_BIN_NM, LEN_BIN_NM)
    cnt = np.histogram(v, bins=edges)[0]
    dens = cnt / (len(v) * LEN_BIN_NM)
    med = float(np.median(v))
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize(WIDTH), layout="constrained")
        ax.stairs(dens, edges, fill=True, color=PL.SINGLE[0], alpha=0.6, lw=0)
        ax.stairs(dens, edges, color=PL.SINGLE[1], lw=Z.DATA_LW)
        ax.axvline(med, ymax=0.8, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label=f"Median ({med:.0f} nm)")
        ax.set_xlabel("Fibril length $L$ (nm)")
        ax.set_ylabel("Density $p$ (nm$^{-1}$)")
        ax.set_xlim(0, edges[-1])
        ax.set_ylim(0, 1.2 * dens.max())
        ax.legend(loc="upper right")
        Z.save_plot(fig, path)
    return pd.DataFrame({"bin_low_nm": edges[:-1], "bin_high_nm": edges[1:], "fibrils": cnt, "probability_density_per_nm": dens,
                         "conc_mg_ml": LEN_CONC, "fibrils_total": len(v), "fibrils_beyond_99th_percentile": int((v > edges[-1]).sum()),
                         "median_nm": med, "mean_nm": float(v.mean()), "p90_nm": float(np.percentile(v, 90)),
                         "images": ", ".join(CONCS[LEN_CONC])})


def fig_lp(fits, path):
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize(WIDTH), layout="constrained")
        smax, top = 0.0, 0.0
        for c, (res, _) in fits.items():
            base, dark = K.CONC_COLORS[c]
            for d, (lab, mk, ls) in LP_STYLE.items():
                r = res[d]
                ok = (r["count"] >= C.LP_MIN_PAIRS) & (r["corr"] > 0)
                s = r["ds"][ok]
                smax, top = max(smax, s[-1]), max(top, np.nanmax(r["band"][1][ok]))
                ax.fill_between(s, r["band"][0][ok], r["band"][1][ok], color=base, alpha=0.25, lw=0)
                ax.plot(s, r["corr"][ok], mk, ms=1.8, mew=0.0, color=base)
                f0, f1 = r["fit_range_nm"]
                sf = r["ds"][(r["ds"] >= f0) & (r["ds"] <= f1)]
                ax.plot(sf, PZ.msed_wlc(sf, r["Lp"], d) + r["c"], color=dark, lw=Z.FIT_LW, ls=ls)
        sr = np.linspace(0, np.sqrt(top), 300)                        # straight rod drawn up to the data, below the legend
        ax.plot(sr, sr ** 2, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY)
        ax.set_xlim(0, smax)
        ax.set_ylim(0, 1.55 * top)
        ax.set_xlabel("Contour separation $s$ (nm)")
        ax.set_ylabel(r"$\langle R^2(s)\rangle$ (nm$^2$)")
        conc = [Line2D([], [], color=K.CONC_COLORS[c][1], lw=Z.FIT_LW, label=f"{c} mg mL$^{{-1}}$") for c in fits]
        style = [Line2D([], [], color="black", lw=Z.FIT_LW, ls=LP_STYLE[d][2], label=f"WLC {LP_STYLE[d][0]}") for d in LP_STYLE]
        rod = Line2D([], [], color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label="Straight rod")
        ax.legend(handles=[*conc, rod, *style], loc="upper left", ncol=2, columnspacing=0.8, handlelength=1.6)
        Z.save_plot(fig, path)


def lp_table(fits):
    rows = []
    for c, (res, n) in fits.items():
        for d, (lab, _, _) in LP_STYLE.items():
            r = res[d]
            ok = (r["count"] >= C.LP_MIN_PAIRS) & (r["corr"] > 0)
            f0, f1 = r["fit_range_nm"]
            for i in np.flatnonzero(ok):
                s = float(r["ds"][i])
                rows.append({"conc_mg_ml": c, "dims": lab, "s_nm": s, "R2_mean_nm2": r["corr"][i], "R2_p16_nm2": r["band"][0][i],
                             "R2_p84_nm2": r["band"][1][i], "pairs": int(r["count"][i]),
                             "fit_nm2": PZ.msed_wlc(s, r["Lp"], d) + r["c"] if f0 <= s <= f1 else np.nan, "Lp_nm": r["Lp"],
                             "Lp_sd_nm": r["sd"], "Lp_ci68_low_nm": r["ci68"][0], "Lp_ci68_high_nm": r["ci68"][1], "c_nm2": r["c"],
                             "fit_from_nm": f0, "fit_to_nm": f1, "fibrils": n, "images": ", ".join(lp_images(c)),
                             "excluded_images": ", ".join(im for im in CONCS[c] if im in C.LP_POOL_EXCLUDE)})
    return pd.DataFrame(rows)


def main():
    print("Figures 2x2 (SEM crop, top view, side view, cavities) and 2x1 (fibril length, Lp)", flush=True)
    out = Z.folder(SUB)
    n_old = archive_old(out)
    if n_old:
        print(f"  {n_old} files of the previous version moved to {ALT}/")
    nets = {im: NW.network(im) for c in CONCS for im in CONCS[c]}
    net = nets[CROP["image"]]

    win, px, bar_nm = panel_sem(net, out)
    ratio = win[2] / win[3]
    lines, runs, L, zz = crop_lines(net, win, px)
    cams = {p: panel_3d(lines, L, VIEWS[v], bar_nm, ratio, out / f"{STEM}_{p}") for p, v in PANEL_VIEW.items()}
    for p, (cam, err) in cams.items():                      # CSV of each render: centre lines drawn + box, camera, checks
        Z.write_data(pd.concat([pd.DataFrame({"line": k, "X_nm": P[:, 0], "Y_nm": P[:, 1], "Z_nm": P[:, 2], "depth_nm": -P[:, 2]})
                                for k, P in enumerate(lines)]).assign(
            view=PANEL_VIEW[p], box_x_nm=L[0], box_y_nm=L[1], box_z_nm=L[2], tube_diameter_nm=C.D13_FIBRIL_D_NM,
            pieces_drawn=len(lines), pieces_in_crop=len(runs), depth_min_nm=float(zz.min()), depth_max_nm=float(zz.max()),
            D_ladder_nm=net.meta["D_nm"], scale_bar_nm=bar_nm, camera=json.dumps(cam), projection_check_max_px=err,
            frame="plot frame: x right, y up = -image y, z up = -depth, origin top left corner of the crop at the top layer"),
            out / f"{STEM}_{p}")
    print(f"  crop {win[2]} x {win[3]} px, box {L[0]:.0f} x {L[1]:.0f} x {L[2]:.0f} nm, {len(lines)}/{len(runs)} pieces drawn, "
          f"check {', '.join(f'{e:.2f}' for _, e in cams.values())} px", flush=True)

    v, solid, D = pore_edm(net, win, px)
    cav = fig_pore_edm(v, ratio, out / f"{STEM}_D")
    cav_stats = {"d_edm_nm": float(v.mean()), "median_nm": float(np.median(v)), "p90_nm": float(np.percentile(v, 90)),
                 "max_nm": float(v.max()), "solid_fraction": solid, "pore_voxels": int(v.size), "grid_nm": CAVITY_GRID_NM}
    Z.write_data(cav.assign(**{k: v_ for k, v_ in cav_stats.items() if k not in cav}, image=CROP["image"]), out / f"{STEM}_D")
    print(f"  pore size: d_EDM {cav_stats['d_edm_nm']:.1f}, median {cav_stats['median_nm']:.1f} nm, solid {solid:.3f}", flush=True)

    F = fibril_rows(nets)
    Z.write_data(F, out / f"{STEM}_fibrillenlaenge_einzeln")
    hist = fig_lengths(F, out / f"{STEM}_fibrillenlaenge")
    Z.write_data(hist, out / f"{STEM}_fibrillenlaenge")
    med = {c: float(F[F.conc_mg_ml == c].length_3d_nm.median()) for c in CONCS}
    fits = {c: lp_fit(nets, lp_images(c), F) for c in CONCS}
    fig_lp(fits, out / f"{STEM}_persistenzlaenge")
    Z.write_data(lp_table(fits), out / f"{STEM}_persistenzlaenge")
    for c, (res, n) in fits.items():
        print(f"  {c} mg/mL: length median {med[c]:.0f} nm; Lp 2D {res[2]['Lp']:.1f} ± {res[2]['sd']:.1f}, 3D {res[3]['Lp']:.1f} ± "
              f"{res[3]['sd']:.1f} nm ({n} fibrils)", flush=True)

    per = []
    for im, nt in nets.items():
        f = F[F.image == im]
        row = {"image": im, "conc_mg_ml": int(im.split("mg_")[0]), "pixel_nm": nt.pixel_nm, "D_ladder_nm": nt.meta.get("D_nm"),
               "slab_depth_nm": nt.box[2], "fibrils": len(f), "complete": int(f.complete.sum()), "selected_lp": int(f.selected.sum()),
               "length_median_nm": float(f.length_3d_nm.median()), "length_mean_nm": float(f.length_3d_nm.mean())}
        if row["selected_lp"] >= 5:
            res, _ = lp_fit(nets, [im], F)
            row |= {"Lp_2d_nm": res[2]["Lp"], "Lp_2d_sd_nm": res[2]["sd"], "Lp_3d_nm": res[3]["Lp"], "Lp_3d_sd_nm": res[3]["sd"]}
        per.append(row)
        print(f"    {im}: {row['fibrils']} fibrils, median {row['length_median_nm']:.0f} nm, Lp 2D/3D "
              f"{row.get('Lp_2d_nm', np.nan):.0f}/{row.get('Lp_3d_nm', np.nan):.0f} nm", flush=True)
    Z.write_data(pd.DataFrame(per), out / f"{STEM}_bilder")

    panels = [{"panel": "A", "file": f"{STEM}_A.png", "content": "measured SEM crop"},
              *({"panel": p, "file": f"{STEM}_{p}.png", "content": f"3D reconstruction, {PANEL_VIEW[p]}",
                 "camera": json.dumps(cams[p][0]), "projection_check_max_px": cams[p][1]} for p in PANEL_VIEW),
              {"panel": "D", "file": f"{STEM}_D.pdf", "content": "HyPoPy EDM distribution (d_EDM) of the crop", **cav_stats}]
    Z.write_data(pd.DataFrame(panels), out / f"{STEM}_daten")
    meta = {"crop": CROP, "window_px": dict(zip(("x0", "y0", "w", "h"), win)), "pixel_nm": px, "box_nm": list(L),
            "scale_bar_nm": bar_nm, "rod_pieces": len(runs), "rod_pieces_drawn": len(lines), "depth_min_nm": float(zz.min()),
            "depth_max_nm": float(zz.max()), "cavity": cav_stats, "cameras": {p: c for p, (c, _) in cams.items()},
            "length_median_nm": med, "lp": {c: {"fibrils": n, **{f"{d}d": PZ.summary(res[d]) for d in LP_STYLE}} for c, (res, n) in fits.items()}}
    K.sidecar(out / STEM, meta)
    wn, hn = win[2] * px, win[3] * px
    Z.write_caption(out / STEM, "Reconstructed network of the 20 mg/mL gel: SEM crop, 3D reconstruction, cavities", [
        f"Crop of {CROP['image']}: {win[2]} x {win[3]} px = {wn:.0f} x {hn:.0f} nm (pixel {px:.3f} nm); scale bars {bar_nm:g} nm.",
        "LaTeX: every panel with width=0.5\\linewidth (drawn 7.8 cm wide, printed at 0.83 x; user 2026-12-22).",
        "A: measured SEM image (CPD).",
        f"B, C: 3D reconstruction ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}) of the same window seen from above (B) and from the front "
        f"above (C); {len(lines)} fibril pieces as tubes of {C.D13_FIBRIL_D_NM:g} nm diameter, box {wn:.0f} x {hn:.0f} x {L[2]:.0f} nm; "
        f"colour = depth (viridis reversed, bright at the top layer, dark at {L[2]:.0f} nm). Depth from the brightness along each "
        f"fibril with the visible depth of this image from its crossing fit ({net.meta['D_nm']:.1f} nm for "
        f"{net.meta['thickness_nm']:g} nm fibrils), a bending penalty and the order of the fibrils at crossings from the SEM image. "
        "Scale bar true length in the plane of the top layer (B) or of the box bottom (C).",
        f"D: pore size distribution of the crop over the slab depth {D:.0f} nm (HyPoPy EDM in 3D, 8 x distance to the nearest fibril "
        f"or wall); d_EDM,3D = {cav_stats['d_edm_nm']:.0f} nm (dashed), median {cav_stats['median_nm']:.0f} nm; "
        f"fibril volume fraction {solid:.3f}."])
    lp = meta["lp"]
    Z.write_caption(out / f"{STEM}_fibrillenlaenge", "Fibril length and persistence length of the reconstructed networks", [
        "LaTeX: both panels with width=0.5\\linewidth (drawn 7.8 x 5.5 cm, printed at 0.83 x; user 2026-12-22).",
        f"A (abb_rek1_netzwerk_fibrillenlaenge.pdf): 3D contour length of all fibrils of the {len(CONCS[LEN_CONC])} reconstructions of "
        f"{LEN_CONC} mg/mL ({hist.fibrils_total[0]} fibrils; fibrils cut by the field border included), probability density, "
        f"{LEN_BIN_NM:g} nm bins up to the 99th percentile; median {hist.median_nm[0]:.0f} nm (dashed), mean {hist.mean_nm[0]:.0f} nm, "
        f"90 % below {hist.p90_nm[0]:.0f} nm. 42 mg/mL (not shown): median {med[42]:.0f} nm (abb_rek1_netzwerk_bilder.csv).",
        f"B (abb_rek1_netzwerk_persistenzlaenge.pdf): mean square end-to-end distance <R^2>(s) of the long, top-lying fibrils (xy length "
        f">= {C.LP_MIN_LENGTH_NM:g} nm, not under another fibril), pooled per concentration; worm-like chain fitted on "
        f"{C.LP_TANGENT_NM:g}-{C.LP_FIT_MAX_NM:g} nm, 2D (xy projection, solid) and 3D (dotted); "
        + "; ".join(f"{c} mg/mL ({lp[c]['fibrils']} fibrils): 2D {lp[c]['2d']['Lp_nm']:.0f} ± {lp[c]['2d']['Lp_sd_nm']:.0f} nm, 3D "
                    f"{lp[c]['3d']['Lp_nm']:.0f} ± {lp[c]['3d']['Lp_sd_nm']:.0f} nm" for c in CONCS)
        + " (± SD of the bootstrap over the fibrils, bands 68 %)"
        + (f"; not pooled: {', '.join(C.LP_POOL_EXCLUDE)} (user 2026-12-22, own Lp in abb_rek1_netzwerk_bilder.csv)" if C.LP_POOL_EXCLUDE else "")
        + "; dashed: straight rod s^2. The 3D value is set largely by the bending "
        "penalty of the depth fit."])


if __name__ == "__main__":
    main()
