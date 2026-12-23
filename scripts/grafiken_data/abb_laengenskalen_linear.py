"""
Length-scale figures on a linear, broken x axis (user, 2026-12-10: "das Bild über die Längenskalen und Längenskalen_streckung nochmal
neu machen mit der X-Achse in dem linearen Bereich ... unterbreche die x Achse so, dass sie von 0 - 200 nm und übernehme die Ratio,
sodass das Längenskalen_streckung im gleichen Verhältnis ist. die Lyo-Werte sollen somit rechts angehängt werden").

Same rows, markers, ranges, colours and group bands as abb_laengenskalen (tab_laengenskalen.scale_plot) and abb_laengenskalen_streckung,
only the x axis differs: a linear segment 0-200 nm (XLIM_MAIN_NM) and, after an axis break, a linear segment XLIM_LYO_NM for the Lyo pores.
Both figures use the same axes geometry in inches (LEFT_IN, MAIN_W_IN, GAP_IN, LYO_W_IN), so 1 nm has the same printed length in both;
the stretching figure has no Lyo values and leaves the place of the Lyo segment free.

Reads only (nothing is recomputed): GD_OUT/03_Laengenskalen/tab_laengenskalen.csv (tab_laengenskalen.py) and
abb_laengenskalen_streckung.csv (abb_laengenskalen_streckung.py); run those first. The ratio Lyo / native median in the note is the
one of tab_laengenskalen.plot (mean of the Lyo rows over the median of the native values).
Output GD_OUT/03_Laengenskalen: abb_laengenskalen_linear.pdf (full width, height as abb_laengenskalen),
abb_laengenskalen_streckung_linear.pdf (full width, height as abb_laengenskalen_streckung), plot data as CSV
(abb_laengenskalen_linear.csv, abb_laengenskalen_streckung_linear.csv, same stem as the figures; tables only as CSV, user 2026-12-10).

FRAP rows are left out of the figures (LEFT_OUT, user 2026-12-23); tab_laengenskalen.csv keeps them.

Run from file: scripts/grafiken_data/abb_laengenskalen_linear.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

import _common as K  # noqa: E402
import tab_laengenskalen as TL  # noqa: E402

PL, plt = K.PL, K.plt

# ── Configuration ──
XLIM_MAIN_NM = (0.0, 200.0)          # decided by user, 2026-12-10 ("von 0 - 200 nm")
XLIM_LYO_NM = (4000.0, 10000.0)      # PROPOSED, not approved: holds the Lyo range 4.8-9.3 µm of tab_laengenskalen.csv
MAIN_MAJOR_NM, MAIN_MINOR_NM = 50.0, 25.0
LYO_MAJOR_NM, LYO_MINOR_NM = 3000.0, 1000.0   # labels 6000 and 9000, clear of the 200 at the break
LEFT_IN, MAIN_W_IN, GAP_IN, LYO_W_IN = 1.50, 3.60, 0.10, 0.85   # axes geometry, identical in both figures (left 1.50 in since 2026-12-22: FRAP label was clipped)
BOTTOM_IN, TOP_IN = 0.45, 0.34       # space for the x label and for the legend above the axes
HEIGHT_MAIN_IN, HEIGHT_STRETCH_IN = TL.HEIGHT_IN, 3.6   # as abb_laengenskalen and abb_laengenskalen_streckung
GROUP_LABEL_X_NM = 197.0             # group names right-aligned at the right end of the 0-200 nm segment
BREAK_SIZE = 0.012                   # size of the break marks (figure fraction)
LEFT_OUT = ("FRAP",)                 # decided by user, 2026-12-23 ("FRAP aus der Längenskala rauslassen"): rows whose Method starts so are not drawn


def stretch_rows(df):
    """Row label and marker kind of the rows of abb_laengenskalen_streckung.csv, as abb_laengenskalen_streckung builds them."""
    df = df.copy()
    rows, kinds = [], []
    for r in df.itertuples(index=False):
        if r.Method.startswith("SPT"):
            rows.append(r"SPT (Amsden $\xi$)")
        else:
            lam = float(r.State.rsplit("x", 1)[1]) if "expanded" in r.State else 1.0
            state = "native" if lam == 1 else f"+{100 * (lam - 1):.0f} %"
            rows.append(f"3D, {int(r[5])} mg/mL, {TL.signal_of(r.Method)}, {state}")
        kinds.append("mesh" if r.Kind in ("mesh size", "Amsden xi") else "cavity")
    df["Row"], df["kind"] = rows, kinds
    return df


def row_positions(df):
    keys = list(dict.fromkeys(zip(df["Group"], df["Row"])))
    pos, gap, prev = {}, 0.0, None
    for i, (g, lab) in enumerate(keys):
        if prev is not None and g != prev:
            gap += 0.6
        pos[(g, lab)] = -(i + gap)
        prev = g
    return keys, pos


def break_marks(fig, ax_left, ax_right):
    """Diagonal marks on the top and bottom spines at both sides of the break."""
    d = BREAK_SIZE
    for ax, x in ((ax_left, 1.0), (ax_right, 0.0)):
        for y in (0.0, 1.0):
            xf, yf = fig.transFigure.inverted().transform(ax.transAxes.transform((x, y)))
            fig.add_artist(Line2D([xf - d / 2, xf + d / 2], [yf - d, yf + d], color="black", lw=0.8, clip_on=False))


def broken_plot(df, path, height, with_lyo, ref=None, note=None):
    """df needs Group, Row, kind, Value (nm), Range low (nm), Range high (nm). Rows, markers and colours as TL.scale_plot."""
    keys, pos = row_positions(df)
    ys = np.array(list(pos.values()))
    W = PL.WIDTH["full"]
    with PL.style():
        fig = plt.figure(figsize=(W, height), layout="none")   # explicit axes positions in inches
        b, h = BOTTOM_IN / height, (height - BOTTOM_IN - TOP_IN) / height
        ax = fig.add_axes((LEFT_IN / W, b, MAIN_W_IN / W, h))
        axes = [ax]
        if with_lyo:
            axr = fig.add_axes(((LEFT_IN + MAIN_W_IN + GAP_IN) / W, b, LYO_W_IN / W, h), sharey=ax)
            axes.append(axr)
        plotted = []
        for a in axes:
            if ref is not None:
                a.axvline(ref[0], color=K.NATIVE[1], lw=0.8, ls=":", zorder=0)
            for g in dict.fromkeys(df["Group"]):
                yy = np.array([pos[k] for k in keys if k[0] == g])
                a.axhspan(yy.min() - 0.5, yy.max() + 0.5, color=TL.GROUP_COLOR[g][0], alpha=0.07, lw=0)
        for r in df.itertuples(index=False):
            v, lo, hi = getattr(r, "_6"), getattr(r, "_7"), getattr(r, "_8")
            on_lyo = v > XLIM_MAIN_NM[1]
            if on_lyo and not with_lyo:
                raise ValueError(f"{r.Row}: {v:.0f} nm lies outside {XLIM_MAIN_NM} nm and the figure has no Lyo segment")
            a = axes[1] if on_lyo else axes[0]
            lim = XLIM_LYO_NM if on_lyo else XLIM_MAIN_NM
            if not (lim[0] <= v <= lim[1]) or (np.isfinite(lo) and not (lim[0] <= lo and hi <= lim[1])):
                raise ValueError(f"{r.Row}, {r.Quantity}: value {v:.1f} or range {lo:.1f}-{hi:.1f} nm outside the axis {lim} nm")
            col = TL.GROUP_COLOR[r.Group]
            yi = pos[(r.Group, r.Row)] + TL.KIND_OFFSET[r.kind]
            if np.isfinite(lo):
                a.plot([lo, hi], [yi, yi], color=col[1], lw=1.1, solid_capstyle="butt", zorder=2)
            a.plot(v, yi, TL.KIND_MARKER[r.kind], ms=5, color=col[0], mec=col[1], mew=0.8, zorder=3)
            plotted.append({"Group": r.Group, "Row": r.Row, "Quantity": r.Quantity, "kind": r.kind, "marker": TL.KIND_MARKER[r.kind],
                            "y": yi, "Value (nm)": v, "Range low (nm)": lo, "Range high (nm)": hi,
                            "segment": "Lyo" if on_lyo else "0-200 nm"})
        ax.set_yticks(ys, [lab for _, lab in keys], fontsize=7)
        ax.set_ylim(ys.min() - 0.7, ys.max() + 0.7)
        ax.set_xlim(*XLIM_MAIN_NM)
        ax.xaxis.set_major_locator(MultipleLocator(MAIN_MAJOR_NM))
        ax.xaxis.set_minor_locator(MultipleLocator(MAIN_MINOR_NM))
        ax.tick_params(axis="y", which="both", length=0)
        if with_lyo:
            axr = axes[1]
            axr.set_xlim(*XLIM_LYO_NM)
            axr.xaxis.set_major_locator(MultipleLocator(LYO_MAJOR_NM))
            axr.xaxis.set_minor_locator(MultipleLocator(LYO_MINOR_NM))
            axr.tick_params(axis="y", which="both", length=0, labelleft=False, labelright=False)
            ax.spines["right"].set_visible(False)
            axr.spines["left"].set_visible(False)
            break_marks(fig, ax, axr)
        for g in dict.fromkeys(df["Group"]):
            yy = np.array([pos[k] for k in keys if k[0] == g])
            ax.text(GROUP_LABEL_X_NM, yy.mean(), TL.GROUP_TEXT[g], ha="right", va="center", fontsize=8, color=TL.GROUP_COLOR[g][1],
                    fontweight="bold")
        if note is not None:
            ax.text(note[0], pos[note[1]], note[2], ha="left", va="center", fontsize=7, color="0.35")
        x_right = (LEFT_IN + MAIN_W_IN + (GAP_IN + LYO_W_IN if with_lyo else 0)) / W
        fig.text((LEFT_IN / W + x_right) / 2, 0.08 / height, "Length (nm)", ha="center", va="bottom", fontsize=9)
        hs = [Line2D([], [], ls="", marker=TL.KIND_MARKER[k], color="0.55", mec="0.3", ms=5, label=TL.KIND_LABEL[k])
              for k in TL.KIND_MARKER if k in set(df["kind"])]
        hs.append(Line2D([], [], color="0.4", lw=1.1, label="range (see table)"))
        if ref is not None:
            hs.append(Line2D([], [], color=K.NATIVE[1], lw=0.8, ls=":", label=ref[1]))
        fig.legend(handles=hs, loc="upper center", bbox_to_anchor=((LEFT_IN / W + x_right) / 2, 1.0), ncol=len(hs), fontsize=7,
                   handlelength=1.4, frameon=False, borderaxespad=0.2, columnspacing=1.2)
        K.save_plot(fig, path)
    return pd.DataFrame(plotted)


def main():
    print("Length-scale figures on a linear, broken x axis")
    f = K.folder("scales")
    tab = pd.read_csv(f / "tab_laengenskalen.csv", encoding="utf-8-sig")
    tab = tab[~tab["Method"].str.startswith(LEFT_OUT)].reset_index(drop=True)   # user 2026-12-23: no FRAP in the figures
    d = TL.with_rows(tab)
    nat = tab.loc[tab["Group"] == "Native", "Value (nm)"]
    lyo = d[d["Group"] == "Lyo"]
    fac = lyo["Value (nm)"].mean() / nat.median()
    p1 = broken_plot(d, f / "abb_laengenskalen_linear", HEIGHT_MAIN_IN, True,
                     note=(4.0, ("Lyo", lyo["Row"].iloc[0]), rf"×{fac:.0f} vs. native median $\rightarrow$"))
    p1.to_csv(f / "abb_laengenskalen_linear.csv", index=False, encoding="utf-8-sig")

    st = stretch_rows(pd.read_csv(f / "abb_laengenskalen_streckung.csv", encoding="utf-8-sig"))
    spt = st[st["Method"].str.startswith("SPT")].iloc[0]
    p2 = broken_plot(st, f / "abb_laengenskalen_streckung_linear", HEIGHT_STRETCH_IN, False,
                     ref=(float(spt["Value (nm)"]), r"SPT Amsden $\xi$"))
    p2.to_csv(f / "abb_laengenskalen_streckung_linear.csv", index=False, encoding="utf-8-sig")
    print(f"  rows: {len(p1)} (main, {int((p1['segment'] == 'Lyo').sum())} on the Lyo segment), {len(p2)} (stretching)")
    print(f"  Lyo / native median: {fac:.0f}x; SPT xi in the stretching figure: {spt['Value (nm)']:.1f} nm")


if __name__ == "__main__":
    main()
