# scripts/grafiken_methoden

Figures and text of the Methods chapter (cleaned up 2026-12-10; before: `examples/Methodenteil_Bilder`, whose exploration scripts
are now in `obsolete/methoden_exploration`). Outputs go to `OUTPUT_ROOT/Methodenteil_Bilder`, HTML pages to `OUTPUT_ROOT/HTML_Seiten`.
Run everything with `alle_grafiken.py`.

| Script | Content |
|---|---|
| `profile_glocken_daten.py` | reader of the 400 measured cross-section profiles of image 013 (used by the others) |
| `glocken_renderer.py` | measured bells and the renderer function of the Gauss Simulation (`OCC_GLOCKE_*`) |
| `glocke_v1_angleichen.py` | the bell of V3 fitted to V1 (origin of `OCC_GLOCKE_*`), before / after |
| `verdeckung_demo.py` | occlusion instead of addition, with the bell of the Gauss Simulation |
| `tiefenmodell_empirisch.py` | depth law of the Gauss Simulation `NET_DEPTH_LAW` (Gaussian), fitted to V1; 013 in 3D (page 40) |
| `methode_rekonstruktion.tex`, `methode_diffusion.tex`, `glocke_v3_formel.tex` | chapter text; methode_rekonstruktion.tex describes the Gauss Simulation (glocke renderer, Gaussian depth law, 4 points per fibril; rewritten 2026-12-10, former text in obsolete/methoden_exploration/) |

Renderer: `hydrosim.recon.occlusion_full` (Gauss Simulation), `hydrosim.recon.model` / `renderer` (Torch Simulation, V1).
Depth law and networks: `hydrosim.recon.netzwerke`.
