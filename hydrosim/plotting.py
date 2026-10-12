"""
Figure helpers following Styleguide_Figures_Dissertation.md (v2) of Hydrogel-Data-Analysis:
rcParams from its thesis.mplstyle, width classes, particle-size colours imported from
Correlations.SIZE_COLORS (never copied), DLS labels from core.io.get_dls_labels().
Plots are saved as PDF, images as PNG at 600 dpi, never with bbox_inches="tight".
"""
from __future__ import annotations

import sys
from contextlib import contextmanager

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import LogLocator, NullFormatter  # noqa: E402

from . import config as C  # noqa: E402

if str(C.HYDRO_ANALYSIS_ROOT) not in sys.path:
    sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
from hydro_analysis.MSD_Trackmate.Validation_Claude.Correlations import SIZE_COLORS  # noqa: E402

WIDTH = {"full": 6.30, "narrow": 4.72, "half": 3.07, "third": 2.01}
RATIO = 1.42
DASH_THEORY = (0, (4, 3))
CAT_A = ("#3B8C8C", "#2A6666")          # muted category A
CAT_B = ("#D98C3D", "#A6672D")          # muted category B
SINGLE = ("#3B6E8C", "#2A4F66")         # single series
REFERENCE = ("#da00bd", "#9b5191")      # reference (measured) highlight, style guide "DLS reference" role
LOOSE_CONTOUR = "#ffd700"               # HyPoPy convention: loose threshold yellow
STRICT_CONTOUR = "#00c4ff"              # HyPoPy convention: restrictive threshold blue
STATE_COLORS = {"wet": CAT_A, "sem_fit": CAT_B}
STATE_LABELS = {"wet": "Hydrated (φ = 1.48 %)", "sem_fit": "SEM fit"}


@contextmanager
def style():
    with plt.style.context(str(C.THESIS_STYLE)):
        yield


def size_color(dls_label_nm, dls_map):
    """(base, dark) for a DLS diameter via its nominal size."""
    nominal = next(k for k, v in dls_map.items() if v == dls_label_nm)
    return SIZE_COLORS[nominal]


def add_log_minor_ticks(ax, axis="both"):
    for a in ([ax.xaxis, ax.yaxis] if axis == "both" else [getattr(ax, f"{axis}axis")]):
        if a.get_scale() == "log":
            a.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=100))
            a.set_minor_formatter(NullFormatter())


def panel_label(ax, text, x=0.03, y=0.97, color="black"):
    ax.text(x, y, text, transform=ax.transAxes, fontsize=10, fontweight="bold", va="top", ha="left", color=color)


def scalebar(ax, length_px, label, color="white", pad=0.04, height_frac=0.012):
    h, w = ax.images[0].get_array().shape[:2]
    x1 = w * (1 - pad)
    x0 = x1 - length_px
    y = h * (1 - pad)
    ax.add_patch(plt.Rectangle((x0, y - h * height_frac), length_px, h * height_frac, color=color, lw=0))
    ax.text(0.5 * (x0 + x1), y - h * height_frac - h * 0.015, label, color=color, fontsize=8,
            ha="center", va="bottom")


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=600)
    plt.close(fig)
    return path
