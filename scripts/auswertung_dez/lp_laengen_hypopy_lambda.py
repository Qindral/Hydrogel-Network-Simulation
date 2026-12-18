"""
HyPoPy values, persistence lengths and fibril lengths of every 3D network at lambda 1 and 1.2, saved as tables (user, 2026-12-17:
"Speichere alle HyPoPy (Lambda = 1 und 1.2) Lp und Fibrillenlängen ab").

Networks: C.NET_IMAGES (20 mg/mL, < 2 nm/px), pipeline C.RECON_PIPELINE (Gauss Simulation), LAMS = (1, 1.2). Two sources of the fibrils:
  fenster_pkl   the dataset network.pkl of each state (user: "Starte immer die Daten aus dem Datensatz der pkl datei"): fibril pieces
                (kind "fibril", not the junction contacts) of mirror copy 0 = the D13_WINDOW_NM window x slab depth that pores and
                diffusion were computed on; fibrils are cut at the window faces, so their lengths are lower bounds
  ganzes_bild   the whole reconstruction of the image as bead chains of the expansion graph (hydrosim.recon.netzwerke.graph): lambda 1 =
                the reconstructed configuration X0, lambda 1.2 = the stored expanded configuration expansion/X_lam1.200000.npy of
                scripts/netzwerke/netzwerke_diffusion.py (the configuration from which the lambda-1.2 window was cut); field = the slab
                field scaled by lambda about the graph centre
Fibril lengths: 3D contour length and xy length of every fibril; columns "lang_oben" (long and top-lying, hydrosim.persistenz.select
with the decided thresholds LP_*) and "vollstaendig" (both ends >= LP_EDGE_NM from the field border).
Persistence length: the dissertation estimator (user 2026-12-15: MSED, hydrosim.persistenz.msed, worm-like chain + noise constant,
fit LP_TANGENT_NM-LP_FIT_MAX_NM, 2D = xy projection with lambda = 2 Lp, 3D with lambda = Lp, bootstrap SD over the fibrils) on
  lang_oben  the long top-lying fibrils (dissertation selection), per image and pooled over the images
  alle       all fibrils, pooled over the images only (per image it adds little and costs much time)
HyPoPy: from state.json of each state (hypopy_bridge.cross_sections of the mirror box every D13_CUT_STEP_NM along x, y, z: local thickness
mean and d_EDM per cut and their mean +- SD; pore fraction), the 3D values of the cache of scripts/grafiken_data/abb_rek5_poren_3d_lambda.py
(HyPoPy d_EDM,3D, single pores by EDT watershed, when the cache exists), the 3D cavity local thickness (geometry) and phi.

Output AUSWERTUNG_DEZ/Netzwerke_3D/Lp_Laengen_HyPoPy: fibrillenlaengen_lambda.csv (every fibril), fibrillenlaengen_lambda_statistik.csv,
persistenzlaengen_lambda.csv, hypopy_lambda.csv (per state), hypopy_schnitte_lambda.csv (per cut), liesmich.txt.

Run from file: scripts/auswertung_dez/lp_laengen_hypopy_lambda.py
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

K, C = Z.K, Z.C
LAMS = (1.0, 1.2)                     # user, 2026-12-17


def window_fibrils(image, lam):
    d = NW.state_dir(image, lam)
    net, copy = pickle.load(open(d / "network.pkl", "rb"))
    L = 0.5 * np.asarray(net.box, float)
    lines = [np.asarray(q, float) for q, c, k in zip(net.lines, copy, net.kinds) if c == 0 and k == "fibril"]
    return lines, (0.0, L[0], 0.0, L[1])


def image_fibrils(image, lam, cache):
    if image not in cache:
        cache.clear()
        cache[image] = NW.graph(NW.network(image))
    G, bounds = cache[image]
    if lam == 1.0:
        X = G.X0
    else:
        p = NW.state_dir(image, 1.0).parent / "expansion" / f"X_lam{lam:.6f}.npy"
        X = np.load(p)
        if X.shape != G.X0.shape:
            raise ValueError(f"{p}: {X.shape} beads, graph {G.X0.shape}")
    c = G.centre
    f = (c[0] + lam * (bounds[0, 0] - c[0]), c[0] + lam * (bounds[0, 1] - c[0]),
         c[1] + lam * (bounds[1, 0] - c[1]), c[1] + lam * (bounds[1, 1] - c[1]))
    return [np.asarray(q, float) for q in G.chains(X)], f


def lp_rows(lines, label):
    out = []
    for d in (2, 3):
        r = PZ.msed(lines, d)
        out.append(label | {"dims": f"{d}D", "Lp_nm": r["Lp"], "Lp_sd_nm": r["sd"], "Lp_ci68_low_nm": r["ci68"][0],
                            "Lp_ci68_high_nm": r["ci68"][1], "c_nm2": r["c"], "fit_from_nm": r["fit_range_nm"][0],
                            "fit_to_nm": r["fit_range_nm"][1], "fibrils": len(lines)})
    return out


def hypopy(image, lam):
    d = NW.state_dir(image, lam)
    st = json.loads((d / "state.json").read_text(encoding="utf-8"))
    hp, g = st["hypopy"], st["geometry"]
    row = {"image": image, "lambda": lam, "phi": st["phi"], "hypopy_2d_cuts_lt_mean_nm": hp["lt_mean_nm"][0],
           "hypopy_2d_cuts_lt_sd_nm": hp["lt_mean_nm"][1], "hypopy_2d_cuts_edm_nm": hp["edm_nm"][0], "hypopy_2d_cuts_edm_sd_nm": hp["edm_nm"][1],
           "hypopy_2d_cuts_pore_fraction": hp["pore_fraction"], "cuts": len(hp["cuts"]), "cavity_lt_mean_nm": g["cavity_lt_mean_nm"],
           "cavity_lt_median_nm": g["cavity_lt_median_nm"], "percolation_throat_nm": st["throat_nm"], "box_nm": " x ".join(f"{v:.1f}" for v in st["box_nm"])}
    cache = K.FOLDERS["recon"] / "_cache" / f"pores3d_{NW.state_pipeline(image)}_{image}_lam{lam:g}_h{C.GD_PORE_GRID_NM:g}.npz"
    if cache.exists():
        z = np.load(cache)
        row |= {"hypopy_3d_edm_nm": float(z["edm"][0]), "hypopy_3d_edm_sd_nm": float(z["edm"][1]),
                "hypopy_3d_single_pores_n": int(len(z["pore_d"])), "hypopy_3d_single_pores_mean_nm": float(np.mean(z["pore_d"])),
                "hypopy_3d_single_pores_median_nm": float(np.median(z["pore_d"]))}
    cuts = [{"image": image, "lambda": lam, **c} for c in hp["cuts"]]
    return row, cuts


def main():
    out = Z.folder("Netzwerke_3D") / "Lp_Laengen_HyPoPy"
    out.mkdir(parents=True, exist_ok=True)
    lengths, lps, hrows, cuts = [], [], [], []
    pooled = {}
    gcache = {}
    for im in C.NET_IMAGES:
        for lam in LAMS:
            h, c = hypopy(im, lam)
            hrows.append(h)
            cuts += c
            for src, (lines, field) in (("fenster_pkl", window_fibrils(im, lam)), ("ganzes_bild", image_fibrils(im, lam, gcache))):
                sel = PZ.select(lines, field)
                for r in sel:
                    lengths.append({"source": src, "image": im, "lambda": lam, "fibril": r["index"], "length_3d_nm": r["length_3d_nm"],
                                    "length_xy_nm": r["length_xy_nm"], "lang_oben": r["selected"], "vollstaendig": r["complete"]})
                top = [lines[r["index"]] for r in sel if r["selected"]]
                pooled.setdefault((src, lam), {"lang_oben": [], "alle": []})
                pooled[(src, lam)]["lang_oben"] += top
                pooled[(src, lam)]["alle"] += [q for q in lines if len(q) >= 2]
                if len(top) >= 3:
                    lps += lp_rows(top, {"source": src, "image": im, "lambda": lam, "selection": "lang_oben"})
                print(f"  {im} lambda {lam:g} {src}: {len(lines)} fibrils, {len(top)} long top-lying", flush=True)
    for (src, lam), sets in pooled.items():
        for name, lines in sets.items():
            lps += lp_rows(lines, {"source": src, "image": "gepoolt", "lambda": lam, "selection": name})
            print(f"  pooled {src} lambda {lam:g} {name}: {lps[-2]['Lp_nm']:.1f} (2D) / {lps[-1]['Lp_nm']:.1f} nm (3D), "
                  f"{len(lines)} fibrils", flush=True)
    L = pd.DataFrame(lengths)
    stat = (L.groupby(["source", "image", "lambda"]).agg(fibrils=("length_3d_nm", "size"), median_3d_nm=("length_3d_nm", "median"),
                                                        mean_3d_nm=("length_3d_nm", "mean"), p90_3d_nm=("length_3d_nm", lambda v: np.percentile(v, 90)),
                                                        median_xy_nm=("length_xy_nm", "median"), lang_oben=("lang_oben", "sum"))
            .reset_index())
    Lc = L[L["lang_oben"] & L["vollstaendig"]]
    stat2 = (Lc.groupby(["source", "image", "lambda"]).agg(lang_oben_vollstaendig=("length_3d_nm", "size"),
                                                         lang_oben_vollstaendig_median_3d_nm=("length_3d_nm", "median"),
                                                         lang_oben_vollstaendig_mean_3d_nm=("length_3d_nm", "mean")).reset_index())
    stat = stat.merge(stat2, on=["source", "image", "lambda"], how="left")
    Z.write_data(L, out / "fibrillenlaengen_lambda")
    Z.write_data(stat, out / "fibrillenlaengen_lambda_statistik")
    Z.write_data(pd.DataFrame(lps), out / "persistenzlaengen_lambda")
    Z.write_data(pd.DataFrame(hrows), out / "hypopy_lambda")
    Z.write_data(pd.DataFrame(cuts), out / "hypopy_schnitte_lambda")
    (out / "liesmich.txt").write_text(
        "HyPoPy-Werte, Persistenzlängen und Fibrillenlängen der 3D-Netze (Gauss Simulation, 20 mg/mL, Bilder < 2 nm/px) bei lambda 1 "
        "und 1.2.\nQuellen: fenster_pkl = network.pkl des Zustands (300-nm-Fenster, an den Fensterflächen abgeschnitten); "
        "ganzes_bild = ganze Rekonstruktion (lambda 1.2: gespeicherte Expansion X_lam1.200000.npy).\n"
        "lang_oben = lange, obenliegende Fibrillen (Dissertationsauswahl, LP_MIN_LENGTH_NM, LP_TOP_MAX_UNDER); vollstaendig = beide "
        "Enden >= LP_EDGE_NM vom Feldrand.\nLp: MSED (Wurmkette + Rauschkonstante c), 2D mit lambda = 2 Lp, 3D mit lambda = Lp; "
        "Lp_sd = SD des Bootstraps über die Fibrillen.\nHyPoPy: 2D-Schnitte der Spiegelbox (LT, d_EDM; die z-Schnitte laufen durch "
        "die dünne Mitte der Spiegelbox), 3D: d_EDM,3D und Einzelporen (abb_rek5-Cache), Kavität = 3D Local Thickness.\n"
        "Skript: scripts/auswertung_dez/lp_laengen_hypopy_lambda.py\n", encoding="utf-8")
    print(pd.DataFrame(lps).query("image == 'gepoolt'")[["source", "lambda", "selection", "dims", "Lp_nm", "Lp_sd_nm", "fibrils"]]
          .round(1).to_string(index=False))


if __name__ == "__main__":
    main()
