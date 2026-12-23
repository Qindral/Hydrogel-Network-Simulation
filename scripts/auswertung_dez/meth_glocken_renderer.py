"""
Methods figure 3.38 (glocken_renderer.pdf) at its printed size 13.0 x 5.8 cm (user, 2026-12-21: fonts, line, axis and tick
widths of all methods figures by the rules at their scale; before 16.0 x 7.1 cm).
Drawing and data: scripts/grafiken_methoden/glocken_renderer.py (figure_main, not changed); only the size and the output folder
are set here. Same check of the renderer (known_answer) runs first.
Writes to Auswertung_Dez/Methodenteil/Rekonstruktion: glocken_renderer.pdf (and the PNG preview of the original function).
Run from file: scripts/auswertung_dez/meth_glocken_renderer.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "grafiken_methoden"))

import matplotlib.pyplot as plt  # noqa: E402

import glocken_renderer as R  # noqa: E402

SIZE_CM = (13.0, 5.8)              # user's size table of chapter 3, 2026-12-21
OUT = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder\Experiments and Results - Data"
           r"\Auswertung_Dez\Methodenteil\Rekonstruktion")

if __name__ == "__main__":
    R.known_answer()
    OUT.mkdir(parents=True, exist_ok=True)
    R.OUT_DIR = OUT
    size = (SIZE_CM[0] / 2.54, SIZE_CM[1] / 2.54)
    subplots = plt.subplots
    R.plt.subplots = lambda *a, **k: subplots(*a, **{**k, "figsize": size})
    data = R.load()
    try:
        out, _ = R.figure_main(data["d_nm"], data["profiles"], R.s_of_peak(data["table"]["peak"].to_numpy(float)))
    finally:
        R.plt.subplots = subplots
    print(out, len(data["profiles"]), "profiles")
