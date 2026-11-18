"""
Interactive tool for one SEM image (user, 2026-10-26): open an image and reconstruct it in 3D (the method of
sem_rod_batch.py, cached), or open a finished reconstruction; then with sliders fibril thickness, fibril length
(joining distance, minimum and maximum length) and depth scale, 3D view, and the 3D pore size of the current setting.
Post-processing without refit: hydrosim/recon/interactive.py.

Resolution profiles: "CPT (nm)" and "Lyo (µm)" (lyophilised samples: strands instead of fibrils, reconstructed in model
units with unit scale LYO_STRAND_THICKNESS_NM / RECON_FIBRIL_THICKNESS_NM, lengths LYO_LENGTH_RANGE_NM allowed). The
profile is chosen from the pixel size (LYO_PIXEL_MIN_NM) and can be changed before reconstructing.

Runs from the file (window, no console arguments). The image is only read. Output OUTPUT_ROOT/single_image/<image>
(Lyo: <image>_lyo): cache of the reconstruction and, after "Speichern", interactive/pore_runs.csv|json and the figures.
"""

# Workflow: SEM reconstruction and renderer calibration.
# Run from file: scripts/reconstruction/sem_interactive.py (no command-line arguments).
# Model parameters and result/cache locations remain in hydrosim.config.
from __future__ import annotations

import json
import queue
import sys
import threading
import time
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d.art3d import Line3DCollection

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hydrosim import config as C  # noqa: E402
from hydrosim.recon import interactive as IA  # noqa: E402

OUT_ROOT = C.OUTPUT_ROOT / "single_image"
LINK_PIPELINE_NM = C.RECON_BATCH_PX_FROM_NM["RECON_FIB_LINK_PX"][0]
CMAP = "viridis"
# slider (from, to, step, default) in display units; u = nm per display unit, k = unit scale of the reconstruction
PROFILES = {
    "CPT (nm)": {"unit": "nm", "u": 1.0, "k": 1.0, "suffix": "",
                 "d": (4, 20, 0.5, C.RECON_FIBRIL_THICKNESS_NM), "link": (0, 120, 1, 0.0),
                 "min": (0, 400, 5, 0.0), "max": (50, 1000, 10, C.FIBRE_MAX_NM)},
    "Lyo (µm)": {"unit": "µm", "u": 1000.0, "k": C.LYO_STRAND_THICKNESS_NM / C.RECON_FIBRIL_THICKNESS_NM, "suffix": "_lyo",
                 "d": (0.1, 5, 0.05, C.LYO_STRAND_THICKNESS_NM / 1000), "link": (0, 60, 0.5, 0.0),
                 "min": (0, 300, 1, C.LYO_LENGTH_RANGE_NM[0] / 1000), "max": (10, 400, 5, C.LYO_LENGTH_RANGE_NM[1] / 1000)},
}
LABELS = {"d": "Faserdicke d", "link": "Verbindungsabstand", "min": "Mindestlänge Fibrille", "max": "Höchstlänge Fibrille"}


def segments(lines, cols=(0, 1), scale=1.0):
    """Segments of all polylines for a LineCollection and the mean depth of every segment."""
    seg = [np.stack([p[:-1][:, cols], p[1:][:, cols]], axis=1) * scale for p in lines]
    dep = [0.5 * (p[:-1, 2] + p[1:, 2]) for p in lines]
    return (np.concatenate(seg), np.concatenate(dep)) if seg else (np.zeros((0, 2, len(cols))), np.zeros(0))


class App:
    def __init__(self, root):
        self.root = root
        root.title("SEM → 3D → Poren")
        self.q = queue.Queue()
        self.image, self.rec, self.out_dir, self.name, self.path, self.pixel_manual = None, None, None, None, None, None
        self.fib_cache, self.lines, self.lengths, self.dropped, self.runs = {}, [], np.zeros(0), np.zeros(0), []
        self.busy, self._after = False, None

        top = ttk.Frame(root, padding=4)
        top.pack(side="top", fill="x")
        ttk.Button(top, text="SEM-Bild öffnen…", command=self.open_image).pack(side="left")
        ttk.Label(top, text="Auflösung").pack(side="left", padx=(8, 2))
        self.v_prof = tk.StringVar(value="CPT (nm)")
        cb = ttk.Combobox(top, textvariable=self.v_prof, state="readonly", width=10, values=list(PROFILES))
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda _e: self.apply_profile(reload=True))
        self.b_recon = ttk.Button(top, text="Rekonstruieren", command=self.reconstruct, state="disabled")
        self.b_recon.pack(side="left", padx=4)
        ttk.Button(top, text="Fertige Rekonstruktion öffnen…", command=self.open_result).pack(side="left")
        self.status = ttk.Label(top, text="Zuerst „SEM-Bild öffnen…“ – dann wird „Rekonstruieren“ aktiv.")
        self.status.pack(side="left", padx=10)

        body = ttk.Frame(root)
        body.pack(side="top", fill="both", expand=True)
        left = ttk.Frame(body, padding=6, width=340)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        self.sl = {}
        self.slider(left, "d", "Tiefenskala ∝ d; Röhrendurchmesser im 3D-Modell")
        ttk.Separator(left).pack(fill="x", pady=4)
        self.slider(left, "link", "")
        self.slider(left, "min", "kürzere Fibrillen weglassen")
        self.slider(left, "max", "längere Ketten beim Verbinden teilen (ein einzelner Stab wird nie geschnitten)")
        self.l_fib = ttk.Label(left, text="", justify="left")
        self.l_fib.pack(anchor="w", pady=(2, 0))
        ttk.Separator(left).pack(fill="x", pady=4)
        ttk.Label(left, text="z-Skalierung (Faktor)").pack(anchor="w")
        self.v_z = tk.DoubleVar(value=1.0)
        tk.Scale(left, from_=0.25, to=3.0, resolution=0.05, orient="horizontal", variable=self.v_z,
                 command=lambda _v: self.schedule()).pack(fill="x")
        ttk.Label(left, text="1 = Tiefenskala aus den X-Kreuzungen bzw. die festgelegte Tiefe", foreground="grey").pack(anchor="w")
        row = ttk.Frame(left)
        row.pack(fill="x", pady=(2, 0))
        ttk.Label(row, text="sichtbare Tiefe").pack(side="left")
        self.v_dset = tk.StringVar()
        ttk.Entry(row, textvariable=self.v_dset, width=7).pack(side="left", padx=2)
        self.l_dunit = ttk.Label(row, text="nm")
        self.l_dunit.pack(side="left")
        ttk.Button(row, text="festlegen", command=self.set_dvis, width=9).pack(side="left", padx=2)
        ttk.Button(row, text="Kreuzungen", command=self.clear_dvis, width=10).pack(side="left")
        self.D_override = None
        self.l_z = ttk.Label(left, text="", justify="left")
        self.l_z.pack(anchor="w", pady=(2, 0))
        ttk.Separator(left).pack(fill="x", pady=4)
        row = ttk.Frame(left)
        row.pack(fill="x")
        ttk.Label(row, text="Gitter").pack(side="left")
        self.v_h = tk.StringVar(value="fein (genau, ~1 min)")
        ttk.Combobox(row, textvariable=self.v_h, state="readonly", width=20,
                     values=["fein (genau, ~1 min)", "grob (schnell)"]).pack(side="left", padx=4)
        self.b_pores = ttk.Button(left, text="Porengröße auswerten", command=self.run_pores, state="disabled")
        self.b_pores.pack(fill="x", pady=(4, 2))
        self.b_3d = ttk.Button(left, text="3D-Fenster (Röhren)", command=self.open_3d, state="disabled")
        self.b_3d.pack(fill="x", pady=2)
        self.b_save = ttk.Button(left, text="Speichern", command=self.save, state="disabled")
        self.b_save.pack(fill="x", pady=2)
        self.l_pores = ttk.Label(left, text="", justify="left")
        self.l_pores.pack(anchor="w", pady=4)

        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True)
        nb = ttk.Notebook(right)
        nb.pack(fill="both", expand=True)
        self.fig, self.canvas = {}, {}
        for key, title in [("img", "Bild"), ("3d", "3D-Modell"), ("len", "Fibrillenlängen"), ("pores", "Poren")]:
            fr = ttk.Frame(nb)
            nb.add(fr, text=title)
            fig = Figure(figsize=(8, 6), dpi=100)
            cv = FigureCanvasTkAgg(fig, master=fr)
            cv.get_tk_widget().pack(fill="both", expand=True)
            self.fig[key], self.canvas[key] = fig, cv
        self.ax3d = self.fig["3d"].add_subplot(projection="3d")
        self.cols = ("d", "link", "min", "max", "z", "D_vis", "mean", "median", "p90", "largest", "porosity")
        self.tree = ttk.Treeview(right, columns=self.cols, show="headings", height=4)
        for c in self.cols:
            self.tree.column(c, width=74, anchor="e")
        self.tree.pack(fill="x")
        self.log = tk.Text(root, height=6, state="disabled")
        self.log.pack(side="bottom", fill="x")
        self.apply_profile(reload=False)
        root.after(100, self.poll)

    # ---------- widgets, profile and messages
    def slider(self, parent, key, hint):
        var = tk.DoubleVar()
        lab = ttk.Label(parent)
        lab.pack(anchor="w")
        sc = tk.Scale(parent, orient="horizontal", variable=var, command=lambda _v: self.schedule())
        sc.pack(fill="x")
        h = ttk.Label(parent, text=hint, foreground="grey", wraplength=320, justify="left")
        h.pack(anchor="w")
        self.sl[key] = (var, sc, lab, h)

    @property
    def P(self):
        return PROFILES[self.v_prof.get()]

    def val_nm(self, key):
        return self.sl[key][0].get() * self.P["u"]

    def apply_profile(self, reload):
        P = self.P
        for key, (var, sc, lab, _h) in self.sl.items():
            lo, hi, step, default = P[key]
            sc.configure(from_=lo, to=hi, resolution=step)
            var.set(default)
            lab.configure(text=f"{LABELS[key]} ({P['unit']})")
        self.sl["link"][3].configure(text=f"Enden über Lücken verbinden → längere Fibrillen (0 = Stäbe wie rekonstruiert, "
                                          f"Pipeline {LINK_PIPELINE_NM * P['k'] / P['u']:.3g} {P['unit']})")
        self.v_z.set(1.0)
        self.D_override = None
        self.v_dset.set(f"{C.SEM_VISIBLE_DEPTH_NM:g}" if P["k"] == 1.0 else "")     # 105 nm is a CPT decision
        self.l_dunit.configure(text=P["unit"])
        heads = ["d", "Verb.", "min L", "max L", "z-Faktor", "D_vis", "Mittel", "Median", "p90", "größte Kugel", "Porosität"]
        for c, t in zip(self.cols, heads):
            self.tree.heading(c, text=t if c in ("z", "porosity") else f"{t} {P['unit']}")
        if not reload:
            return
        self.tree.delete(*self.tree.get_children())
        self.runs = []
        if self.name:
            self.out_dir = OUT_ROOT / f"{self.name}{P['suffix']}"
            if (self.out_dir / "summary.json").exists():
                self.load_rec(self.out_dir)
            else:
                self.rec, self.lines, self.lengths, self.dropped = None, [], np.zeros(0), np.zeros(0)
                self.status.configure(text=f"{self.name}: {self.v_prof.get()} – noch nicht rekonstruiert")
                self.redraw()
        self.buttons()

    def say(self, msg):
        self.q.put(("log", msg))

    def poll(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "log":
                    self.log.configure(state="normal")
                    self.log.insert("end", f"[{time.strftime('%H:%M:%S')}] {val}\n")
                    self.log.see("end")
                    self.log.configure(state="disabled")
                elif kind == "recon_done":
                    self.busy = False
                    self.load_rec(val)
                elif kind == "pores_done":
                    self.busy = False
                    self.show_pores(val)
                elif kind == "error":
                    self.busy = False
                    self.status.configure(text="Fehler, siehe Protokoll.")
                    messagebox.showerror("Fehler", val.splitlines()[-1])
                self.buttons()
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    def buttons(self):
        ok = self.rec is not None and not self.busy
        for b in (self.b_pores, self.b_3d):
            b.configure(state="normal" if ok else "disabled")
        self.b_save.configure(state="normal" if ok and self.runs else "disabled")
        self.b_recon.configure(state="normal" if self.image is not None and not self.busy else "disabled")

    # ---------- loading and reconstruction
    def open_image(self):
        p = filedialog.askopenfilename(title="SEM-Bild (FEI-TIFF)", filetypes=[("TIFF", "*.tif *.tiff"), ("alle", "*.*")])
        if not p:
            return
        from hydrosim.recon import pipeline
        self.pixel_manual = None
        try:
            try:
                self.image, meta = pipeline.load_image(p)
            except ValueError:
                v = simpledialog.askfloat("Pixelgröße", f"{Path(p).name} hat keine Kalibrierung (keine FEI-Metadaten,\n"
                                                        "keine Auflösungs-Tags). Pixelgröße in nm pro Pixel:",
                                          minvalue=1e-3, parent=self.root)
                if v is None:
                    return
                self.image, meta = pipeline.load_image(p, pixel_nm=v)
                self.pixel_manual = v
        except Exception as e:
            messagebox.showerror("Bild nicht lesbar", str(e))
            return
        self.path, self.name = Path(p), Path(p).stem
        if meta["pixel_source"] != "FEI":
            self.say(f"Pixelgröße {meta['pixel_nm']:.4g} nm aus {'Eingabe' if self.pixel_manual else 'TIFF-Auflösung'} "
                     "(keine FEI-Metadaten).")
        self.v_prof.set("Lyo (µm)" if meta["pixel_nm"] > C.LYO_PIXEL_MIN_NM else "CPT (nm)")
        self.say(f"{self.name}: {meta['pixel_nm']:.3f} nm/px, {meta['detector'] or '–'} ({meta['signal'] or 'Signal unbekannt'}), "
                 f"Bild {meta['shape'][1]} × {meta['shape'][0]} px → Auflösung {self.v_prof.get()}")
        if meta["signal"] != "BSE":
            self.say("Hinweis: das Helligkeitsgesetz (Tiefe aus der Helligkeit) ist nur an BSE-Bildern (T1) geprüft.")
        if self.P["k"] != 1.0:
            self.say(f"Lyo: Bezugs-Strangdicke {C.LYO_STRAND_THICKNESS_NM / 1000:g} µm (VORSCHLAG), Parameter der "
                     f"CPT-Methode × {self.P['k']:.0f}.")
        self.apply_profile(reload=True)

    def reconstruct(self):
        self.busy = True
        self.buttons()
        self.status.configure(text=f"{self.name}: Rekonstruktion läuft (GPU, neues Bild: Minuten bis ~½ h) …")
        path, out, k, px = self.path, self.out_dir, self.P["k"], self.pixel_manual
        self.say(f"Rekonstruktion {self.name} ({self.v_prof.get()}) → {out}")

        def work():
            try:
                IA.reconstruct(path, out, k, log=self.say, pixel_nm=px)
                self.q.put(("recon_done", out))
            except Exception:
                self.say(traceback.format_exc())
                self.q.put(("error", traceback.format_exc()))
        threading.Thread(target=work, daemon=True).start()

    def open_result(self):
        p = filedialog.askdirectory(title="Ordner einer Rekonstruktion (mit summary.json und cache/)")
        if not p:
            return
        p = Path(p)
        if not ((p / "summary.json").exists() and (p / "cache" / "refit.pkl").exists()):
            messagebox.showerror("Kein Ergebnisordner", "summary.json oder cache/refit.pkl fehlt.")
            return
        s = json.loads((p / "summary.json").read_text(encoding="utf-8"))
        f = Path(s.get("file", ""))
        self.name = f.stem if f.stem else p.name
        self.out_dir = p if p.parent == OUT_ROOT else OUT_ROOT / p.name
        if not f.exists() and messagebox.askyesno("Originalbild", f"{f.name} nicht am gespeicherten Ort gefunden.\n"
                                                                   "Originalbild für die Anzeige suchen?"):
            f = Path(filedialog.askopenfilename(title=f.name, filetypes=[("TIFF", "*.tif *.tiff")]) or "-")
        self.image, self.pixel_manual = None, None
        if f.exists():
            from hydrosim.recon import pipeline
            prof = p / "profile.json"
            px = json.loads(prof.read_text(encoding="utf-8")).get("pixel_nm_real") if prof.exists() else None
            self.image, meta = pipeline.load_image(f, pixel_nm=px)
            self.path = f
            if meta["pixel_source"] == "manual":
                self.pixel_manual = px
        else:
            self.say(f"Originalbild nicht gefunden ({f}); Anzeige ohne Bild, Rekonstruieren gesperrt.")
        self.load_rec(p)
        self.buttons()

    def load_rec(self, folder):
        rec = IA.Recon.load(folder)
        prof = next((n for n, P in PROFILES.items() if abs(P["k"] / rec.unit_scale - 1) < 1e-9), None)
        if prof is None:
            messagebox.showerror("Unbekannte Auflösung", f"Einheiten-Skala {rec.unit_scale:g} passt zu keinem Profil.")
            return
        if prof != self.v_prof.get():
            self.v_prof.set(prof)
            self.apply_profile(reload=False)
        self.rec, self.fib_cache, self.runs = rec, {}, []
        self.tree.delete(*self.tree.get_children())
        s, u = rec.summary, self.P["u"]
        self.status.configure(text=f"{self.name}: {len(rec.lines_px)} Stäbe, D_vis {rec.D_vis_nm / u:.3g} {self.P['unit']} "
                                   f"({s.get('n_crossings')} X-Kreuzungen), S = {s.get('S', float('nan')):.1f}")
        self.say(f"Rekonstruktion geladen: {folder}")
        self.update_model()

    # ---------- post-processing and views
    def schedule(self):
        if self._after:
            self.root.after_cancel(self._after)
        self._after = self.root.after(200, self.update_model)

    def factor(self):
        """Depth factor: from the X crossings (proportional to d) or so that D_vis equals the fixed visible depth."""
        if self.D_override:
            return self.D_override / self.rec.D_vis_nm * self.v_z.get()
        return IA.depth_factor(self.val_nm("d"), self.v_z.get(), self.rec.d_ref_nm)

    def set_dvis(self):
        try:
            v = float(self.v_dset.get().replace(",", ".")) * self.P["u"]
        except ValueError:
            messagebox.showerror("Sichtbare Tiefe", "Bitte eine Zahl eingeben.")
            return
        self.D_override = v if v > 0 else None
        self.v_z.set(1.0)
        self.update_model()

    def clear_dvis(self):
        self.D_override = None
        self.v_z.set(1.0)
        self.update_model()

    def crossings_ci(self):
        """95 % range of D_vis from the X crossings at the current d (None if not fitted)."""
        s = self.rec.summary
        ci = s.get("visible_depth_ci95_nm")
        if not ci:
            return None
        f = self.rec.D_vis_nm / s["visible_depth_nm"] * self.val_nm("d") / self.rec.d_ref_nm
        return ci[0] * f, ci[1] * f

    def update_model(self):
        self._after = None
        if self.rec is None:
            return
        link = self.val_nm("link")
        if link not in self.fib_cache:
            self.fib_cache[link] = IA.fibrils(self.rec, link)
        fac = self.factor()
        pl, L = IA.polylines(self.rec, self.fib_cache[link], fac, max_len_nm=self.val_nm("max"))
        keep = L >= self.val_nm("min")
        self.lines, self.lengths, self.dropped = [p for p, k in zip(pl, keep) if k], L[keep], L[~keep]
        u, unit, n = self.P["u"], self.P["unit"], len(self.lengths)
        self.l_fib.configure(text=f"{n} Fibrillen ({len(self.dropped)} weggelassen)\n"
                                  + (f"Länge Median {np.median(self.lengths) / u:.3g} {unit}, p90 "
                                     f"{np.percentile(self.lengths, 90) / u:.3g} {unit}, max {self.lengths.max() / u:.3g} {unit}" if n else ""))
        ci = self.crossings_ci()
        cross = self.rec.D_vis_nm * self.val_nm("d") / self.rec.d_ref_nm / u
        txt = (f"sichtbare Tiefe D_vis = {self.rec.D_vis_nm * fac / u:.3g} {unit} "
               f"({'festgelegt' if self.D_override else 'aus Kreuzungen'})\nKreuzungen bei d = {self.sl['d'][0].get():g} "
               f"{unit}: {cross:.3g} {unit}" + (f", 95 %: {ci[0] / u:.3g}–{ci[1] / u:.3g}" if ci else ""))
        if ci and ci[1] / ci[0] > 3:
            txt += "\n⚠ Tiefenskala aus Kreuzungen unbestimmt – Tiefe festlegen"
        self.l_z.configure(text=txt)
        self.redraw()

    def redraw(self):
        self.draw_image()
        self.draw_3d()
        self.draw_lengths()

    def draw_image(self):
        fig = self.fig["img"]
        fig.clear()
        ax = fig.add_axes([0.02, 0.02, 0.86, 0.96])
        if self.image is not None:
            lo, hi = np.percentile(self.image, [1, 99.5])
            ax.imshow(self.image, cmap="gray", vmin=lo, vmax=hi)
        if self.rec is not None and self.lines:
            seg, dep = segments(self.lines, scale=1.0 / self.rec.pixel_nm)
            lc = LineCollection(seg, array=dep / self.P["u"], cmap=CMAP, linewidths=1.2)
            ax.add_collection(lc)
            ax.set_xlim(0, self.rec.shape[1])
            ax.set_ylim(self.rec.shape[0], 0)
            fig.colorbar(lc, cax=fig.add_axes([0.9, 0.1, 0.025, 0.8]), label=f"Tiefe ({self.P['unit']})")
        ax.set_axis_off()
        self.canvas["img"].draw_idle()

    def draw_3d(self):
        ax = self.ax3d
        ax.clear()
        if self.lines:
            u, unit = self.P["u"], self.P["unit"]
            seg, dep = segments(self.lines, cols=(0, 1, 2), scale=1.0 / u)
            seg = seg * [1, 1, -1]
            ax.add_collection3d(Line3DCollection(seg, array=dep / u, cmap=CMAP, linewidths=0.8))
            W, H = (v / u for v in self.rec.size_nm)
            D = max(self.rec.D_vis_nm * self.factor(), dep.max()) / u
            ax.set_xlim(0, W)
            ax.set_ylim(H, 0)
            ax.set_zlim(-1.1 * D, 0.1 * D)
            ax.set_box_aspect((W, H, 1.2 * D))
            ax.set_xlabel(f"x ({unit})")
            ax.set_ylabel(f"y ({unit})")
            ax.set_zlabel(f"−Tiefe ({unit})")
        self.canvas["3d"].draw_idle()

    def draw_lengths(self):
        fig = self.fig["len"]
        fig.clear()
        ax = fig.add_subplot()
        u, unit = self.P["u"], self.P["unit"]
        allL = np.concatenate([self.lengths, self.dropped]) / u
        if len(allL):
            bins = np.linspace(0, max(allL.max(), self.sl["min"][0].get() * 1.2, 1e-9), 50)
            ax.hist([self.lengths / u, self.dropped / u], bins=bins, stacked=True, color=["#3B8C8C", "#bbbbbb"],
                    label=["im Modell", "weggelassen"])
            ax.axvline(self.sl["min"][0].get(), color="k", lw=0.8, ls="--")
            ax.set_xlabel(f"Fibrillenlänge 3D ({unit})")
            ax.set_ylabel("Anzahl")
            ax.legend(frameon=False)
        self.canvas["len"].draw_idle()

    # ---------- pores
    def settings(self):
        return {"unit": self.P["unit"], "d": self.sl["d"][0].get(), "link": self.sl["link"][0].get(),
                "min_L": self.sl["min"][0].get(), "max_L": self.sl["max"][0].get(), "z": self.v_z.get(),
                "D_vis_fixed": self.D_override / self.P["u"] if self.D_override else None}

    def run_pores(self):
        D, window = self.rec.D_vis_nm * self.factor(), C.RECON_PORES_WINDOW_NM * self.rec.unit_scale
        if D > 5 * window:
            messagebox.showerror("Tiefe zu groß", f"D_vis = {D / self.P['u']:.3g} {self.P['unit']} ist mehr als 5× das "
                                                  f"Auswertefenster ({window / self.P['u']:.3g} {self.P['unit']}).\n"
                                                  "Bitte die sichtbare Tiefe festlegen.")
            return
        self.busy = True
        self.buttons()
        st, lines, fac, d = self.settings(), list(self.lines), self.factor(), self.val_nm("d")
        h = C.RECON_PORES_H_NM * (1.0 if self.v_h.get().startswith("fein") else 2.0)
        self.say(f"Porenanalyse: d {st['d']:g}, Verbindung {st['link']:g}, Länge {st['min_L']:g}–{st['max_L']:g} {st['unit']}, "
                 f"z-Faktor {st['z']:g} …")

        def work():
            try:
                t0 = time.time()
                r = IA.pores(self.rec, lines, fac, d, h=h)
                r.update({"settings": st, "n_fibrils": len(lines), "seconds": time.time() - t0})
                self.q.put(("pores_done", r))
            except Exception:
                self.say(traceback.format_exc())
                self.q.put(("error", traceback.format_exc()))
        threading.Thread(target=work, daemon=True).start()

    def show_pores(self, r):
        self.runs.append(r)
        st, u, unit = r["settings"], self.P["u"], self.P["unit"]
        g = lambda key: f"{r[key] / u:.3g}"
        self.tree.insert("", "end", values=[f"{st['d']:g}", f"{st['link']:g}", f"{st['min_L']:g}", f"{st['max_L']:g}",
                                            f"{st['z']:g}", g("D_vis_nm"), g("lt_mean_nm"), g("lt_median_nm"),
                                            g("lt_p90_nm"), g("largest_sphere_nm"), f"{r['porosity_core']:.3f}"])
        self.l_pores.configure(text=f"3D-Poren (Kern 0,25–0,75 D_vis, Fenster {r['window_nm'][0] / u:.3g} {unit}):\n"
                                    f"Mittel {g('lt_mean_nm')} {unit}, Median {g('lt_median_nm')} {unit}\n"
                                    f"p10–p90 {g('lt_p10_nm')}–{g('lt_p90_nm')} {unit}, größte Kugel {g('largest_sphere_nm')} {unit}\n"
                                    f"Porosität {r['porosity_core']:.3f} ({r['seconds']:.0f} s)")
        self.say(f"Poren: Mittel {g('lt_mean_nm')}, Median {g('lt_median_nm')}, p90 {g('lt_p90_nm')} {unit}")
        fig = self.fig["pores"]
        fig.clear()
        ax = fig.add_subplot()
        for q in self.runs[-5:]:
            e, hv = np.asarray(q["hist_edges"]) / u, np.asarray(q["hist_volume"])
            s = q["settings"]
            ax.plot(0.5 * (e[1:] + e[:-1]), hv / np.diff(e), lw=1.6 if q is r else 0.8, alpha=1 if q is r else 0.6,
                    label=f"d {s['d']:g}, Verb. {s['link']:g}, L {s['min_L']:g}–{s['max_L']:g}, z {s['z']:g}: "
                          f"Mittel {q['lt_mean_nm'] / u:.3g} {unit}")
        ax.set_xlabel(f"3D-Porendurchmesser (local thickness, {unit})")
        ax.set_ylabel(f"Volumenanteil pro {unit}")
        ax.legend(frameon=False, fontsize=8)
        self.canvas["pores"].draw_idle()

    def open_3d(self):
        import pyvista as pv
        if not self.lines:
            return
        u, unit = self.P["u"], self.P["unit"]
        pts, cells, dep, n0 = [], [], [], 0
        for p in self.lines:
            pts.append(p / u * [1, 1, -1])
            cells.append(np.concatenate([[len(p)], np.arange(n0, n0 + len(p))]))
            dep.append(p[:, 2] / u)
            n0 += len(p)
        poly = pv.PolyData(np.vstack(pts), lines=np.concatenate(cells))
        poly[f"Tiefe ({unit})"] = np.concatenate(dep)
        pl = pv.Plotter(title=f"{self.name}: d {self.sl['d'][0].get():g} {unit}, z-Faktor {self.v_z.get():g}")
        pl.add_mesh(poly.tube(radius=0.5 * self.val_nm("d") / u, n_sides=10), scalars=f"Tiefe ({unit})", cmap=CMAP)
        pl.show_grid(xtitle=f"x ({unit})", ytitle=f"y ({unit})", ztitle=f"-Tiefe ({unit})")
        self.say("3D-Fenster offen (dieses Fenster reagiert erst nach dem Schließen wieder).")
        pl.show()

    def save(self):
        d = self.out_dir / "interactive"
        d.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        rows = [{**r["settings"], **{k: r[k] for k in ("D_vis_nm", "lt_mean_nm", "lt_median_nm", "lt_p10_nm", "lt_p90_nm",
                                                      "largest_sphere_nm", "porosity_core", "n_fibrils", "h_nm")}} for r in self.runs]
        import pandas as pd
        pd.DataFrame(rows).to_csv(d / f"pore_runs_{stamp}.csv", sep=";", index=False)
        (d / f"pore_runs_{stamp}.json").write_text(json.dumps({"image": self.name, "profile": self.v_prof.get(),
                                                               "runs": self.runs}, indent=1, default=float), encoding="utf-8")
        for key in ("img", "3d", "len", "pores"):
            self.fig[key].savefig(d / f"{key}_{stamp}.png", dpi=200)
        self.say(f"Gespeichert: {d}")


def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    root.geometry("1450x950")
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
