"""
Dissertation figure 4.24 (file abb_rek1_netzwerk.pdf of scripts/grafiken_data/abb_rek1_netzwerk.py): the reconstructed network.
Changes requested by the user (2026-12-17, list number 4.24): "Nur A; separat: Fibrillenlänge, Persistenzlängen-Fit, SEM-Bild mit Scale
Bar; Ausschnitte quadratisch". Figure rules and 3D perspective of 2026-12-17 (_dez.py).

Crop ("Ausschnitt", square): the simulation window of image D13_IMAGE = the xy window of side D13_WINDOW_NM (300 nm) x full slab depth
that the pores (4.25) and the diffusion (4.27, 4.28) were computed on; read from the dataset network.pkl of the native state
(hydrosim.recon.netzwerke.state_dir(D13_IMAGE, 1); pipeline C.RECON_PIPELINE = Gauss Simulation): the lines of mirror copy 0 (the
unmirrored octant = the original window; fibrils and the straight contact pieces of the junctions, as simulated), window position in
the image from net.stats window_lo_nm / window_hi_nm.
  A    abb_rek1_netzwerk.png           the crop in 3D, user's perspective (_dez.render_figure: az 20, el 12, FOV 35, floor, wall,
                                       shadows, box edges 0.8 pt), closed tubes of diameter D13_FIBRIL_D_NM, half width, square
  SEM  abb_rek1_netzwerk_sem_ausschnitt.png  the same square window of the SEM image (read-only TIFF via HyPoPy, grey values without the data
                                       bar; the Gauss reconstruction uses the same pixel grid, origin (0, 0)), contrast 0.5-99.8 % of
                                       the whole image, scale bar of the figure rules, half width
  L    abb_rek1_netzwerk_fibrillenlaenge.pdf  fibril length = 3D arc length of every fibril of the whole image D13_IMAGE (fibrils cut by the
                                       image border included; as panel B of the original), 10 nm bins, median dashed; half width
  Lp   abb_rek1_netzwerk_persistenzlaenge.pdf  persistence-length fit, the dissertation estimate decided by the user (2026-12-15: Gauss
                                       Simulation, images NET_IMAGES pooled, mean square end-to-end distance, long top-lying fibrils,
                                       hydrosim.persistenz.select / msed, as scripts/grafiken_data/abb_rek6_persistenzlaenge_msed.py):
                                       <R^2>(s) 2D and 3D with 68 % bootstrap band, worm-like-chain fit; half width.
       abb_rek1_netzwerk_persistenzlaenge_013.pdf  the same for D13_IMAGE alone (variant)
File names start with the name of the original figure (LaTeX, user 2026-12-17). Data: abb_rek1_netzwerk_mittellinien.csv (centre lines of the crop in plot coordinates, nm), abb_rek1_netzwerk_fibrillenlaengen.csv,
abb_rek1_netzwerk_persistenzlaenge(_013)_daten.csv, abb_rek1_netzwerk.json (camera, crop), abb_rek1_netzwerk_caption.txt.
Output AUSWERTUNG_DEZ/Rekonstruktion_3D.

Run from file: scripts/auswertung_dez/abb_rek1_netzwerk_einzeln.py
"""
import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim import persistenz as PZ  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

K, C, PL, plt = Z.K, Z.C, Z.PL, Z.plt
SUB = "Rekonstruktion_3D"
LP_SERIES = {2: ("2D", PL.CAT_A), 3: ("3D", PL.CAT_B)}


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


def sem_crop(win):
    img, px, path = K.sem_raw(C.GD_CPD_ZOOM_IMAGE)
    if Path(path).stem != C.D13_IMAGE:
        raise ValueError(f"GD_CPD_ZOOM_IMAGE {path} is not D13_IMAGE {C.D13_IMAGE}")
    net = NW.network(C.D13_IMAGE)
    if abs(net.pixel_nm - px) > 1e-6 or tuple(net.origin) != (0.0, 0.0):
        raise ValueError(f"pixel grid of the reconstruction ({net.pixel_nm}, {net.origin}) differs from the TIFF ({px})")
    c0, r0 = int(round(win["lo"][0] / px)), int(round(win["lo"][1] / px))
    n = int(round((win["hi"][0] - win["lo"][0]) / px))
    lo, hi = np.percentile(img, (0.5, 99.8))
    return img[r0:r0 + n, c0:c0 + n], px, path, (c0, r0, n), (lo, hi)


def fig_lengths(lengths, path):
    med = float(np.median(lengths))
    edges = np.arange(0, np.percentile(lengths, 99) + 10, 10)
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize("half"), layout="constrained")
        ax.hist(lengths, bins=edges, color=PL.SINGLE[0], edgecolor=PL.SINGLE[1], linewidth=0.6)
        ax.axvline(med, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label=f"Median ({med:.0f} nm)")
        ax.set_xlabel("Fibril length $L$ (nm)")
        ax.set_ylabel("Fibrils $N$")
        ax.set_xlim(0, edges[-1])
        ax.set_ylim(0, 1.12 * ax.get_ylim()[1])
        ax.legend(loc="upper right")
        Z.save_plot(fig, path)
    return med


def lp_lines(images):
    lines, rows_all = [], []
    for im in images:
        net = NW.network(im, C.GD_LP_PIPELINE)
        W, H, _ = net.box
        x0, y0 = net.origin
        rows = PZ.select(net.fibrils, (x0, x0 + W, y0, y0 + H))
        lines += [net.fibrils[r["index"]] for r in rows if r["selected"]]
        rows_all += [{"image": im, **r} for r in rows]
    return lines, rows_all


def fig_lp(res, path):
    with Z.style():
        fig, ax = plt.subplots(figsize=Z.figsize("half"), layout="constrained")
        smax, top = 0.0, 0.0
        for d, (lab, (base, dark)) in LP_SERIES.items():
            r = res[d]
            ok = (r["count"] >= C.LP_MIN_PAIRS) & (r["corr"] > 0)
            s = r["ds"][ok]
            smax, top = max(smax, s[-1]), max(top, np.nanmax(r["band"][1][ok]))
            ax.fill_between(s, r["band"][0][ok], r["band"][1][ok], color=base, alpha=0.3, lw=0)
            ax.plot(s, r["corr"][ok], "o", ms=2.0, mew=0.0, color=base)
            f0, f1 = r["fit_range_nm"]
            sf = r["ds"][(r["ds"] >= f0) & (r["ds"] <= f1)]
            ax.plot(sf, PZ.msed_wlc(sf, r["Lp"], d) + r["c"], color=dark, lw=Z.FIT_LW,
                    label=f"{lab} ($L_p$ = {r['Lp']:.0f} ± {r['sd']:.0f} nm)")
        sr = np.linspace(0, smax, 300)
        ax.plot(sr, sr ** 2, color="black", lw=Z.REF_LW, ls=PL.DASH_THEORY, label="Straight rod")
        ax.set_xlim(0, smax)
        ax.set_ylim(0, 1.1 * top)
        ax.set_xlabel("Contour separation $s$ (nm)")
        ax.set_ylabel(r"$\langle R^2(s)\rangle$ (nm$^2$)")
        ax.legend(loc="upper left")
        Z.save_plot(fig, path)


def lp_table(res, n_lines, images):
    rows = []
    for d, (lab, _) in LP_SERIES.items():
        r = res[d]
        ok = (r["count"] >= C.LP_MIN_PAIRS) & (r["corr"] > 0)
        f0, f1 = r["fit_range_nm"]
        for i in np.flatnonzero(ok):
            s = float(r["ds"][i])
            rows.append({"dims": lab, "s_nm": s, "R2_mean_nm2": r["corr"][i], "R2_p16_nm2": r["band"][0][i], "R2_p84_nm2": r["band"][1][i],
                         "pairs": int(r["count"][i]), "fit_nm2": PZ.msed_wlc(s, r["Lp"], d) + r["c"] if f0 <= s <= f1 else np.nan,
                         "Lp_nm": r["Lp"], "Lp_sd_nm": r["sd"], "Lp_ci68_low_nm": r["ci68"][0], "Lp_ci68_high_nm": r["ci68"][1],
                         "c_nm2": r["c"], "fit_from_nm": f0, "fit_to_nm": f1, "fibrils": n_lines, "images": ", ".join(images)})
    return pd.DataFrame(rows)


def main():
    print("Figure 4.24: network crop, SEM crop, fibril length, persistence length (separate files)")
    out = Z.folder(SUB)
    win = window()
    L = win["L"]
    plot_lines = Z.plot_coords(win["lines"], *L)
    cam = Z.render_figure(L, plot_lines, out / "abb_rek1_netzwerk", "half", 1.0)
    Z.write_data(pd.concat([pd.DataFrame({"line": k, "kind": win["kinds"][k], "X_nm": P[:, 0], "Y_nm": P[:, 1], "Z_nm": P[:, 2]})
                            for k, P in enumerate(plot_lines)]), out / "abb_rek1_netzwerk_mittellinien")

    crop, px, path, (c0, r0, n), lohi = sem_crop(win)
    _, _, bar = Z.image_figure(crop, px, None, out / "abb_rek1_netzwerk_sem_ausschnitt", "half", ratio=1.0, lo_hi=(0, 100),
                               draw=lambda ax: ax.images[0].set_clim(*lohi))

    full = NW.network(C.D13_IMAGE)
    lengths = np.array([NW.length3d(np.asarray(q, float)) for q in full.fibrils])
    med = fig_lengths(lengths, out / "abb_rek1_netzwerk_fibrillenlaenge")
    Z.write_data(pd.DataFrame({"fibril": np.arange(len(lengths)), "length_3d_nm": lengths}), out / "abb_rek1_netzwerk_fibrillenlaengen")

    lp = {}
    for tag, images in (("", list(C.NET_IMAGES)), ("_013", [C.D13_IMAGE])):
        lines, _ = lp_lines(images)
        dist = {d: PZ.distances(lines, d) for d in LP_SERIES}
        res = {d: PZ.msed(lines, d, dist=dist[d]) for d in LP_SERIES}
        fig_lp(res, out / f"abb_rek1_netzwerk_persistenzlaenge{tag}")
        Z.write_data(lp_table(res, len(lines), images), out / f"abb_rek1_netzwerk_persistenzlaenge{tag}_daten")
        lp[tag or "_pooled"] = {"fibrils": len(lines), **{f"{d}d": PZ.summary(res[d]) for d in LP_SERIES}}
        print(f"  Lp{tag or ' pooled'}: 2D {res[2]['Lp']:.1f} ± {res[2]['sd']:.1f}, 3D {res[3]['Lp']:.1f} ± {res[3]['sd']:.1f} nm "
              f"({len(lines)} fibrils)")

    meta = {"image": C.D13_IMAGE, "pipeline": C.RECON_PIPELINE, "state": str(win["state_dir"]), "window_lo_nm": win["lo"].tolist(),
            "window_hi_nm": win["hi"].tolist(), "box_nm": L.tolist(), "lines_in_crop": len(win["lines"]),
            "fibril_pieces": sum(k == "fibril" for k in win["kinds"]), "contact_pieces": sum(k == "contact" for k in win["kinds"]),
            "camera": cam, "sem_crop_px": {"col": c0, "row": r0, "size": n, "pixel_nm": px, "file": str(path)},
            "scale_bar_nm": bar["scale_bar_nm"], "fibrils_image": len(lengths), "length_median_nm": float(np.median(lengths)),
            "length_mean_nm": float(lengths.mean()), "length_p90_nm": float(np.percentile(lengths, 90)), "lp": lp}
    K.sidecar(out / "abb_rek1_netzwerk", meta)
    p, q = lp["_pooled"], lp["_013"]
    Z.write_caption(out / "abb_rek1_netzwerk", "Reconstructed network of the 20 mg/mL gel (3D simulation)", [
        f"A (abb_rek1_netzwerk.png): 3D simulation ({C.RECON_PIPELINE_NAMES[C.RECON_PIPELINE]}) of {C.D13_IMAGE}, square crop "
        f"{L[0]:.0f} x {L[1]:.0f} nm x slab depth {L[2]:.0f} nm (the simulation window of pores and diffusion), fibril diameter "
        f"{C.D13_FIBRIL_D_NM:g} nm; {meta['fibril_pieces']} fibril pieces and {meta['contact_pieces']} junction contacts.",
        f"SEM (abb_rek1_netzwerk_sem_ausschnitt.png): the same {L[0]:.0f} x {L[1]:.0f} nm window of the SEM image, scale bar "
        f"{bar['scale_bar_nm']:g} nm.",
        f"Fibril length (abb_rek1_netzwerk_fibrillenlaenge.pdf): 3D contour length of all {len(lengths)} fibrils of the whole image (fibrils cut "
        f"by the image border included); median {med:.0f} nm, mean {lengths.mean():.0f} nm, 90 % below "
        f"{np.percentile(lengths, 90):.0f} nm.",
        f"Persistence length (abb_rek1_netzwerk_persistenzlaenge.pdf): mean square end-to-end distance <R^2>(s) of the long, top-lying fibrils "
        f"(xy length >= {C.LP_MIN_LENGTH_NM:g} nm, not under another fibril) of all {len(C.NET_IMAGES)} reconstructions pooled "
        f"({p['fibrils']} fibrils); worm-like chain fitted on {C.LP_TANGENT_NM:g}-{C.LP_FIT_MAX_NM:g} nm, 2D (xy projection, "
        f"lambda = 2 Lp): Lp = {p['2d']['Lp_nm']:.0f} ± {p['2d']['Lp_sd_nm']:.0f} nm, 3D: Lp = {p['3d']['Lp_nm']:.0f} ± {p['3d']['Lp_sd_nm']:.0f} nm "
        "(± SD of the bootstrap over the fibrils, band 68 %); dashed: straight rod s^2.",
        f"Variant abb_rek1_netzwerk_persistenzlaenge_013.pdf: {C.D13_IMAGE} alone ({q['fibrils']} fibrils): 2D {q['2d']['Lp_nm']:.0f} ± "
        f"{q['2d']['Lp_sd_nm']:.0f} nm, 3D {q['3d']['Lp_nm']:.0f} ± {q['3d']['Lp_sd_nm']:.0f} nm.",
    ])


if __name__ == "__main__":
    main()
