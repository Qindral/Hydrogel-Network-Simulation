"""
Depth of the fibrils in V1 (Torch) against V3 (Gauss Simulation), per depth point of every fibril (user, 2026-12-21: "Pro Fibrillen
Stuetzstelle - der Unterschied zwischen V1 und V3 ist verglichen mit |t1-t2| ... nicht nur die Tiefe schwankt sondern die gesamte
Fibrille anders in der Tiefe liegt, dh ob sie gerade oder schraeg ist und wie sie ueber anderen Fibrillen liegt").

Networks (nothing recomputed): t2 = V3, netzwerke.gauss_network with the current depth law; t1 = V1, netzwerke.torch_network, depths
  scaled from RECON_FIBRIL_THICKNESS_NM to NET_DEPTH_THICKNESS_NM (both then hold for 10 nm fibrils). Images C.NET_IMAGES.
Match: a point of a V3 line belongs to the nearest V1 point within C.NET_MATCH_NM in xy whose direction differs by less than MAX_ANGLE
  (so that at a crossing it is not matched to the other fibril). Every V3 line is sampled every 0.5 nm and at its depth points
  (Stuetzstellen, netzwerke.knots_for_length, equally spaced along the line).
Per depth point: |t1 - t2|.
Per fibril (matched length >= MIN_LENGTH_NM and one V1 rod only, longest matched part): dt(s) = t2 - t1 is split by a least-squares line into
  offset (mean), tilt (slope) and shape (rest); the three are orthogonal, mean(dt^2) = offset^2 + tilt^2 + shape^2 (split_dt).
  Inclination = atan(slope of t over the xy arc length), signed along the V3 line.
Per crossing (V3 lines that cross or touch in the image, both matched to different V1 rods there): dz = depth difference of the two fibrils;
  same order = same sign of dz in V1 and V3.
V1 is not the truth: the numbers are the difference of two reconstructions of the same image.

Output AUSWERTUNG_DEZ/Tiefe_V1_V3: stuetzstellen / fibrillen / kreuzungen / uebersicht as CSV; figures (_dez rules)
  karte_<image>.png      SEM image with the V3 lines, depth points coloured by |t1 - t2|
  profile_<image>.pdf    depth along the 9 longest matched fibrils, V1 and V3
  stuetzstellen.pdf      distribution of |t1 - t2|;  zerlegung.pdf  shares of offset, tilt, shape per image
  neigung.pdf            inclination V3 against V1;  reihenfolge.pdf  same order at crossings against |dz| in V1
Test: test_tiefe_v1_v3_known_answer. Run from file: scripts/auswertung_dez/tiefe_v1_v3_stuetzstellen.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import _dez as Z  # noqa: E402
from hydrosim.recon import netzwerke as NW  # noqa: E402

C, plt = Z.C, Z.plt
STEP = 0.5
MAX_ANGLE = 30.0            # deg, set by Claude: V1 and V3 direction of the same fibril
MIN_LENGTH_NM = 30.0        # set by Claude: shorter parts give no reliable inclination
CROSS_NM, CROSS_ANGLE = 1.0, 20.0        # set by Claude: lines of a crossing closer than this in xy, at more than this angle
V1_COLOR, V3_COLOR = "#A6672D", "#2C7070"
DZ_BINS = (0, 5, 10, 20, 40, np.inf)


def arc_xy(q):
    return np.r_[0.0, np.cumsum(np.hypot(*np.diff(np.asarray(q)[:, :2], axis=0).T))]


def tangent(q):
    d = np.gradient(q[:, :2], axis=0)
    return d / np.maximum(np.linalg.norm(d, axis=1), 1e-12)[:, None]


def sample(lines):
    """Lines every STEP nm: points (x, y, t), line index, unit tangent, arc length."""
    Q = [NW.resample(q, STEP) for q in lines]
    Q = [q for q in Q if len(q) >= 3]
    return {"P": np.vstack(Q), "line": np.concatenate([np.full(len(q), i) for i, q in enumerate(Q)]),
            "u": np.vstack([tangent(q) for q in Q]), "s": np.concatenate([arc_xy(q) for q in Q])}


def match(V1, V3, max_nm=None, k=40):
    """Index of the V1 point of every V3 point (-1: none)."""
    d, i = cKDTree(V1["P"][:, :2]).query(V3["P"][:, :2], k=min(k, len(V1["P"])), distance_upper_bound=C.NET_MATCH_NM if max_nm is None else max_nm)
    ok = np.isfinite(d)
    j = np.where(ok, i, 0)
    ok &= np.abs(np.einsum("nkd,nd->nk", V1["u"][j], V3["u"])) >= np.cos(np.radians(MAX_ANGLE))
    first = np.argmax(ok, axis=1)
    return np.where(ok.any(1), j[np.arange(len(j)), first], -1)


def split_dt(s, t1, t2):
    """Offset, tilt and shape part (nm, RMS) of t2 - t1 over the arc length s, and both inclinations (deg)."""
    dt, x = t2 - t1, s - s.mean()
    slope = np.sum(x * dt) / np.sum(x * x)
    line = slope * x
    inc = [np.degrees(np.arctan(np.polyfit(s, t, 1)[0])) for t in (t1, t2)]
    return {"dt_rms_nm": np.sqrt(np.mean(dt ** 2)), "offset_nm": dt.mean(), "tilt_nm": np.sqrt(np.mean(line ** 2)),
            "shape_nm": np.sqrt(np.mean((dt - dt.mean() - line) ** 2)), "incl_v1_deg": inc[0], "incl_v3_deg": inc[1]}


def crossings(V1, V3, m):
    """Crossings of V3 lines: per pair of lines and place the depth difference (line a minus line b) in V3 and V1."""
    P, L = V3["P"], V3["line"]
    pairs = cKDTree(P[:, :2]).query_pairs(CROSS_NM, output_type="ndarray")
    a, b = pairs.T
    keep = (L[a] != L[b]) & (np.abs(np.einsum("nd,nd->n", V3["u"][a], V3["u"][b])) < np.cos(np.radians(CROSS_ANGLE)))
    a, b = a[keep], b[keep]
    swap = L[a] > L[b]
    a, b = np.where(swap, b, a), np.where(swap, a, b)
    rows, seen = [], {}
    for i in np.argsort(np.linalg.norm(P[a, :2] - P[b, :2], axis=1), kind="stable"):
        ia, ib = a[i], b[i]
        old = seen.setdefault((L[ia], L[ib]), [])
        if any(np.hypot(*(P[ia, :2] - p)) < 2 * C.OCC_TUBE_RADIUS_NM for p in old):
            continue
        old.append(P[ia, :2])
        if min(m[ia], m[ib]) < 0 or V1["line"][m[ia]] == V1["line"][m[ib]]:
            continue
        rows.append({"x_nm": P[ia, 0], "y_nm": P[ia, 1], "line_a": L[ia], "line_b": L[ib], "dz_v3_nm": P[ia, 2] - P[ib, 2],
                     "dz_v1_nm": V1["P"][m[ia], 2] - V1["P"][m[ib], 2]})
    return pd.DataFrame(rows)


def analyse(image):
    G, T = NW.gauss_network(image), NW.torch_network(image)
    f = C.NET_DEPTH_THICKNESS_NM / C.RECON_FIBRIL_THICKNESS_NM
    V1, V3 = sample([q * np.array([1.0, 1.0, f]) for q in T.rods]), sample(G.rods)
    m = match(V1, V3)
    knots, fibs, curves = [], [], []
    for i in np.unique(V3["line"]):
        idx = np.flatnonzero(V3["line"] == i)
        s, P, mi = V3["s"][idx], V3["P"][idx], m[idx]
        for k, sk in enumerate(np.linspace(0, s[-1], NW.knots_for_length(s[-1]))):
            j = int(np.argmin(np.abs(s - sk)))
            t1 = V1["P"][mi[j], 2] if mi[j] >= 0 else np.nan
            knots.append({"image": image, "fibril": i, "point": k, "x_nm": P[j, 0], "y_nm": P[j, 1], "t1_v1_nm": t1, "t2_v3_nm": P[j, 2],
                          "abs_dt_nm": abs(P[j, 2] - t1)})
        own = np.where(mi >= 0, V1["line"][mi], -1)
        cut = np.flatnonzero(np.diff(own)) + 1
        part = max((p for p in np.split(np.arange(len(own)), cut) if own[p[0]] >= 0), key=len, default=[])
        if len(part) and s[part[-1]] - s[part[0]] >= MIN_LENGTH_NM:
            a, t1, t2 = s[part], V1["P"][mi[part], 2], P[part, 2]
            fibs.append({"image": image, "fibril": i, "length_nm": a[-1] - a[0], **split_dt(a, t1, t2), "t1_mean_nm": t1.mean()})
            curves.append((a - a[0], t1, t2))
    X = crossings(V1, V3, m)
    X.insert(0, "image", image)
    return G, pd.DataFrame(knots), pd.DataFrame(fibs), X, curves


def order_table(X):
    d = X.dz_v1_nm.abs()
    same = np.sign(X.dz_v1_nm) == np.sign(X.dz_v3_nm)
    return pd.DataFrame([{"dz_from": a, "dz_to": b, "n": int(k.sum()), "same_order": same[k].mean()}
                         for a, b in zip(DZ_BINS[:-1], DZ_BINS[1:]) for k in [(d >= a) & (d < b)]])


def fig_map(G, K, out):
    from matplotlib.collections import LineCollection
    obs = np.load(NW.gauss_dir(G.image) / "observed.npy")
    W, H, _ = G.box
    x0, y0 = G.origin
    with Z.style():
        w = Z.width_in("full")
        fig = plt.figure(figsize=(w, w * 0.86 * H / W))
        ax = fig.add_axes([0, 0, 0.86, 1])
        ax.imshow(obs, cmap="gray", vmin=np.percentile(obs, 0.5), vmax=np.percentile(obs, 99.5) * 1.6)
        ax.add_collection(LineCollection([(q[:, :2] - (x0, y0)) / G.pixel_nm - 0.5 for q in G.rods], colors="white", lw=0.5, alpha=0.6))
        n, x, y = K.abs_dt_nm.isna(), (K.x_nm - x0) / G.pixel_nm - 0.5, (K.y_nm - y0) / G.pixel_nm - 0.5
        ax.scatter(x[n], y[n], s=4, facecolors="none", edgecolors="0.7", lw=0.5)
        sc = ax.scatter(x[~n], y[~n], c=K.abs_dt_nm[~n], s=7, cmap="plasma", vmin=0, vmax=30, lw=0)
        ax.set(xlim=(-0.5, obs.shape[1] - 0.5), ylim=(obs.shape[0] - 0.5, -0.5))
        ax.set_axis_off()
        Z.scalebar_box(ax, G.pixel_nm, obs.shape, Z.nice_length(W))
        cax = fig.add_axes([0.875, 0.1, 0.02, 0.8])
        fig.colorbar(sc, cax=cax, extend="max").set_label(r"$|t_1 - t_2|$ (nm)")
        Z.save_png(fig, out)


def fig_profiles(curves, out):
    best = sorted(curves, key=lambda c: -c[0][-1])[:9]
    with Z.style():
        fig, axs = plt.subplots(3, 3, figsize=(Z.width_in("full"), Z.width_in("full") / 1.2), sharey=True)
        for ax, (s, t1, t2) in zip(axs.flat, best):
            ax.plot(s, t1, color=V1_COLOR, label="V1")
            ax.plot(s, t2, color=V3_COLOR, label="V3")
            ax.set_xlim(0, s[-1])
        axs[0, 0].invert_yaxis()
        axs[0, 0].legend(loc="best")
        fig.supxlabel("Arc length $s$ (nm)", fontsize=9)
        fig.supylabel("Depth $t$ (nm)", fontsize=9)
        Z.save_plot(fig, out)


def figures(K, F, X, out):
    names = list(dict.fromkeys(K.image))
    short = [n.replace("20mg_", "") for n in names]
    size = (Z.width_in("half"), Z.width_in("half") / Z.RATIO)
    with Z.style():
        fig, ax = plt.subplots(figsize=size)
        v = K.abs_dt_nm.dropna()
        ax.hist(v, bins=np.arange(0, 62, 2), color=V3_COLOR, weights=np.full(len(v), 100 / len(v)))
        ax.set(xlabel=r"Difference $|t_1 - t_2|$ (nm)", ylabel="Depth points (%)", xlim=(0, 60))
        Z.save_plot(fig, out / "stuetzstellen")

        fig, ax = plt.subplots(figsize=(Z.width_in("full"), Z.width_in("full") / 2.2))
        P = pd.DataFrame({k: (F[k] ** 2 * F.length_nm).groupby(F.image).sum() for k in ("offset_nm", "tilt_nm", "shape_nm")}).loc[names]
        P = 100 * P.div(P.sum(axis=1), axis=0)
        left = np.zeros(len(P))
        for k, c, lab in (("offset_nm", "#2C7070", "Offset"), ("tilt_nm", "#A6672D", "Tilt"), ("shape_nm", "0.7", "Shape")):
            ax.barh(short, P[k], left=left, color=c, height=0.7, label=lab)
            left += P[k].to_numpy()
        ax.set(xlabel=r"Share of the mean $(t_1 - t_2)^2$ (%)", xlim=(0, 100))
        ax.invert_yaxis()
        ax.tick_params(axis="y", length=0)
        ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0))
        Z.save_plot(fig, out / "zerlegung")

        fig, ax = plt.subplots(figsize=(size[0], size[0]))
        ax.plot([-90, 90], [-90, 90], color="k", ls=(0, (4, 3)), lw=1.2)
        ax.plot(F.incl_v1_deg, F.incl_v3_deg, "o", ms=2.5, mew=0, alpha=0.5, color=V3_COLOR)
        ax.set(xlabel="Inclination V1 (°)", ylabel="Inclination V3 (°)", xlim=(-75, 75), ylim=(-75, 75))
        Z.save_plot(fig, out / "neigung")

        fig, ax = plt.subplots(figsize=size)
        O = order_table(X)
        ax.bar(range(len(O)), 100 * O.same_order, color=V3_COLOR, width=0.7)
        ax.axhline(50, color="k", ls=(0, (4, 3)), lw=1.2)
        ax.set_xticks(range(len(O)), [f"{a:g}–{b:g}" if np.isfinite(b) else f"> {a:g}" for a, b in zip(O.dz_from, O.dz_to)])
        ax.set(xlabel=r"Separation $|\Delta t_1|$ in V1 (nm)", ylabel="Same order (%)", ylim=(0, 100))
        Z.save_plot(fig, out / "reihenfolge")


def summary(K, F, X):
    """One row per image and one for all."""
    rows = []
    for name in [*dict.fromkeys(K.image), "alle"]:
        k, f, x = (d if name == "alle" else d[d.image == name] for d in (K, F, X))
        v, w = k.abs_dt_nm.dropna(), f.length_nm
        part = {c: float(np.average(f[c + "_nm"] ** 2, weights=w)) for c in ("offset", "tilt", "shape")}
        tot = sum(part.values())
        same = np.sign(x.dz_v1_nm) == np.sign(x.dz_v3_nm)
        clear = x.dz_v1_nm.abs() >= C.NET_DEPTH_THICKNESS_NM
        rows.append({"image": name, "points": len(k), "matched": len(v) / len(k), "dt_median_nm": v.median(), "dt_mean_nm": v.mean(),
                     "dt_p90_nm": v.quantile(0.9), "fibrils": len(f), **{f"share_{c}": p / tot for c, p in part.items()},
                     "incl_v1_abs_median": f.incl_v1_deg.abs().median(), "incl_v3_abs_median": f.incl_v3_deg.abs().median(),
                     "dincl_abs_median": (f.incl_v3_deg - f.incl_v1_deg).abs().median(), "dincl_over_20deg": ((f.incl_v3_deg - f.incl_v1_deg).abs() > 20).mean(),
                     "incl_r": np.corrcoef(f.incl_v1_deg, f.incl_v3_deg)[0, 1], "crossings": len(x), "same_order": same.mean(),
                     "crossings_ge_10nm": int(clear.sum()), "same_order_ge_10nm": same[clear].mean()})
    return pd.DataFrame(rows)


def main():
    out = Z.folder("Tiefe_V1_V3")
    res = []
    for im in C.NET_IMAGES:
        G, K, F, X, curves = analyse(im)
        fig_map(G, K, out / f"karte_{im}")
        fig_profiles(curves, out / f"profile_{im}")
        res.append((K, F, X))
        print(f"  {im}: {len(K)} depth points, {len(F)} fibrils, {len(X)} crossings", flush=True)
    K, F, X = (pd.concat(v, ignore_index=True) for v in zip(*res))
    figures(K, F, X, out)
    S = summary(K, F, X)
    for name, d in (("stuetzstellen", K), ("fibrillen", F), ("kreuzungen", X), ("uebersicht", S), ("reihenfolge", order_table(X))):
        d.to_csv(out / f"{name}.csv", index=False)
    print(S.set_index("image").T.round(2).to_string())
    print(order_table(X).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
