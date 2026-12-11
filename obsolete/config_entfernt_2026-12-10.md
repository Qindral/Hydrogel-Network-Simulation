# Config-Einträge, entfernt am 2026-12-10

Nutzer, 2026-12-10, auf die Frage nach den Config-Einträgen der ausgemusterten Skripte: "entfernen".
Entfernt wurden die Einträge aus `src/hydrosim/config.py`, die nur noch Code unter `obsolete/` gelesen hat
(Stäbchen-Renderer-Varianten ROD_*, Transparenz-Varianten OCC_*, Würfelansichten CUBEVIEW_*, alte Data-Kapitel-Skripte GD_*).
Der Wortlaut samt Herkunft und Nutzer-Entscheidungen steht unten. Wer ein Skript aus `obsolete/` wieder ausführen will,
muss die benötigten Zeilen zurück in die Config kopieren.

```python
ROD_IMAGE = RECON_ORIGINAL                   # decided by user, 2026-11-24 ("wende nur auf dem sem013 an")
ROD_LINES = "automatic"                      # decided by user, 2026-11-25 ("es sollen immer die automatisch detektierten Fibrillen benutzt
                                             # werden, nicht mehr die vorsegmentierten"): RECON_BATCH_OUT/<image>/cache/centrelines.pkl,
                                             # unlinked (RECON_AUTO_LINK), rods >= RECON_FULL_MIN_LENGTH_NM, on the whole image
ROD_BIN = RECON_IMG_BIN                      # decided by user, 2026-11-11 (binning of the whole-image renderer fit, renderer_calibration_image)
ROD_BETA = 1.0                               # PROPOSED, not approved (plan section 7: "beta frei oder fest auf 1"): fixed at 1 (projected
                                             # thickness / volume emission), the status-quo comparison value
ROD_SEED = 0                                 # from the plan (YAML example "seed: 0"): draw of the control group of rods
ROD_THREADS = 8                              # PROPOSED, torch CPU threads per run (CPU parts; the fit itself runs on ROD_DEVICE)
ROD_OPTIMIZER = {"name": "lbfgs", "max_iter": 400, "alternations": 3}   # from sem_rod_calibration_iter1.shape_comparison (status-quo
                                             # recipe: 3 x (renderer step, z step) + joint step, L-BFGS strong Wolfe, 400 iterations each);
                                             # the plan's example names adam: L-BFGS kept (deterministic, identical to the status quo)
ROD_DZ_LIMIT_NM = 1.0                        # PROPOSED, not approved ("|dz| <= wenige nm"); criterion per rod |dz| <= max(ROD_DZ_LIMIT_NM,
                                             # z sd of Referenz+) (Programmierauftrag section 7)
ROD_HYBRID_RHO = 0.7                         # from the plan (B4: cylinder only for rods with rho = r / sigma above this)
ROD_K_SELECT = 5                             # from the Programmierauftrag (k rods per selection rule of the diagnostic figures, default 5)
ROD_REFIT = {"add_rod_min_dbic": 10.0,       # PROPOSED, not approved (the plan's example threshold): dBIC of a new rod
             "add_rod_min_contrast": 1.0,    # PROPOSED, not approved: median net signal of the new rod on its axis / detector sd (as
                                             # RECON_FULL_PRUNE_SD of the whole-image fit)
             "max_new_rods": 30,             # PROPOSED, not approved (whole image, 773 rods; 10 on the crops)
             "max_candidates": 60,           # PROPOSED, candidates tested at most (accepted + rejected)
             "scales_sigma0": [1.0, 1.5, 2.0, 3.0],   # PROPOSED, ridge-filter scales x sigma0 (broad weak structures included)
             "snr_min": 5.0,                 # PROPOSED, ridge peak (noise-normalised) for a candidate (white noise maxima reach ~4.5)
             "stop_frac": 0.4,               # PROPOSED, a ridge is traced while its response exceeds this fraction of its peak
             "min_length_nm": RECON_FULL_MIN_LENGTH_NM,   # from the whole-image fit (shorter rods dropped)
             "z_max_nm": 40.0,               # PROPOSED, upper limit of the estimated start depth of a candidate
             "parallel_dist_nm": 10.0,       # PROPOSED, C2: a new rod closer than this (median) to an existing one ...
             "parallel_deg": 15.0}           # PROPOSED, ... and within this angle is flagged as a suspected model error
ROD_RUN_C3 = True                            # PROPOSED (plan: optional): repeat the phase-C loop with Referenz+ (cylinder)
OCC_CUT_NM = 9.0                             # decided by user, 2026-12-02 (profile cut off at |d| = 9 nm; also the occlusion footprint)
OCC_MODEL = "alpha"                          # decided by user, 2026-12-02 ("Die Ränder werden nicht dunkler, sondern transparenter ... es ist
                                             # beides"): "alpha" = darker AND transparent edges, over-compositing with a background below;
                                             # "cut" = the hard cut of the first version (topmost rod only, no background)
OCC_UNIFORM_DEPTH_NM = 50.0                  # PROPOSED: depth Z of the comparison law z = Z (1 - F(s)) (fibres evenly over 0..Z; user,
                                             # 2026-12-02: "Gesetz, das die Fasern etwas gleicher verteilt"); 50 nm = z99 of the log law (013)
OCC_V1_REACH_SIGMA = 3.5                     # PROPOSED: the V1 stroke is evaluated up to 3.5 sigma (g = 0.002) from the centre line
CUBEVIEW_FIELD_NM = 300.0                    # PROPOSED: image field of every face view = one period of the cube (CUBE_L_NM), no repeat
CUBEVIEW_DEPTH_MAX_NM = 150.0                # PROPOSED: fibres rendered down to 150 nm below the face (cube 300 nm deep; s < 1e-3 there)
CUBEVIEW_KINDS = ("fibril", "end")           # PROPOSED: rendered line kinds of the cube; the short straight contact bridges between touching
                                             # fibrils (7052 of ~9 nm) lie inside the fibril pair and are left out
CUBEVIEW_TRUTH_KNOT_NM = 1.0                 # PROPOSED: knot spacing of the true s along the projected centre lines (forward image)
CUBEVIEW_BACKGROUND = 0.0                    # PROPOSED: background of the forward image (counts); the depth below 150 nm is dark
CUBEVIEW_FORWARD_LAWS = {"exp": {"kind": "exp", "a_nm": 0.0, "lam_nm": 15.355},       # PROPOSED: s = exp(-(d - a) / lam), the law
                                                                                       # of OCC_Z_MAP (crossing steps of 013)
                         "stretched": {"kind": "stretched", "z0_nm": 36.0, "beta": 1.38}}   # PROPOSED: s = exp(-(d / z0)^beta), the
                                             # law implied by the uniform depth law on 013 (obsolete/methoden_exploration/tiefenprofil_v1_vergleich.py)
CUBEVIEW_MATCH_NM = 3.0                      # PROPOSED: a reconstructed point belongs to a true fibre within 3 nm in the image plane ...
CUBEVIEW_MATCH_ANGLE_DEG = 30.0              # PROPOSED: ... whose direction differs by at most 30 deg
CUBEVIEW_MATCH_WINDOW_NM = 10.0              # PROPOSED: the true fibre of a point is the one most often matched within +-10 nm along its rod
CUBEVIEW_S_MIN = 0.02                        # from occlusion_batch.z_of_s (s clipped at 0.02 for the log law)
CUBEVIEW_HIDDEN_EXT_NM = (0.0, 4.0, 8.0, 12.0)   # PROPOSED: tested extensions of the hidden spans before interpolating s across them
CUBEVIEW_JOIN_MAX_GAP_NM = 40.0              # PROPOSED: end pairs up to 40 nm apart are evaluated for the gap rule
CUBEVIEW_CROSS_ANGLE_DEG = 30.0              # PROPOSED: a point counts as hidden under a brighter reconstructed rod only where that rod crosses
                                             # at >= 30 deg (as the X crossings of 013, obsolete/methoden_exploration/tiefe_gleichverteilt_poren.py)
CUBEVIEW_LINK_NM = 1.5                       # PROPOSED: true pieces closer than 1.5 nm in 3D are connected (periodic cuts every 0.5 nm,
                                             # attachment of the end bridges)
CUBEVIEW_END_NEAR_NM = 8.0                   # PROPOSED: the true fibre under a rod end may lie up to 8 nm from it (ends at the rim of a profile)
CUBEVIEW_SAME_PATH = (2.0, 10.0)             # PROPOSED: two rod ends belong to the same fibre if the true path between them <= 2 gap + 10 nm
CUBEVIEW_DARK_DEPTH_NM = 30.0                # PROPOSED: a true gap path deeper than 30 nm (s < 0.14 for the exp law) counts as "dark"
CUBEVIEW_NOISE_SEED = 7                      # PROPOSED
CUBEVIEW_OUT = OCC_OUT / "cube_views"        # PROPOSED
GD_FREE_DIST_BIN_NM = 1.0                    # PROPOSED: bin width of the free-distance (Ogston) histograms
GD_SWELL_RANGE = (1.0, 1.4)                  # decided by user, 2026-12-07 ("Aufblähfaktor der 3D-Struktur (1,0 bis 1,4)")
GD_SWELL_EXTRA_LAMBDA = (1.1, 1.2, 1.3, 1.34375, 1.4)   # PROPOSED: states added to the bisection points of D13_OUT for a dense curve
GD_RECON_IMAGES = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_009", "20mg_50nm_350kx_007", "20mg_50nm_350kx_011",
                   "20mg_100nm_80kx_007", "20mg_100nm_80kx_011", "20mg_350nm_80kx_005",
                   "20mg_100nm_80kx_004", "20mg_100nm_80kx_006", "20mg_50nm_80kx_016", "20mg_100nm_50kx_014")
                                             # decided by user, 2026-12-08 ("nehme alle CPT SEM Bilder der Auswahl: E:\Daten Promotion
                                             # Sicherung\SEM Hydrogel\Quantitative Auswertung\CPT"; before the same day: "013 und alle anderen
                                             # Rekonstruktionen" = EXPAND_IMAGES): every .tif of OCC_BATCH_DIR with OCC_BATCH_PREFIX (20 mg/mL only,
                                             # user 2026-10-13), not _Excample/_Ladder (as occlusion_batch.py). Not used: 20mg_100nm_80kx_009.png
                                             # (RGB export without metadata; its .tif lies in obsolete/), the 42 mg/mL images.
                                             # Reconstruction: Rekonstruktion_Batch (RECON_BATCH_OUT); 50kx_014 is not in that batch and is
                                             # reconstructed with the same pipeline (recon/pipeline.run_image) into GD_RECON_CACHE/rekonstruktion/<image>
GD_PARTICLES_NM = tuple(sorted(set(range(10, 51, 2)) | {17, 35}))  # decided by user, 2026-12-08 ("mit 10 - 50 nm durchmesser mit
                                             # jeweils 2 nm abstand"; before the same day 2-50 nm), plus the FRAP probe (17 nm, user) and the
                                             # SPT particle 35 nm (D13_TARGETS) so that the measured sizes need no interpolation (PROPOSED)
GD_DIFFUSION_QUANTITY = "long_time"          # decided by user, 2026-12-08 ("Keine 2D-Trajektorien, EMSD und Fit. Auch ohne Motion Blur oder
                                             # Lokalisierungsfehler"): D/D0 = long-time BD (steric) x F_hydro, no SPT-like tracks
GD_LONG_PARTICLES_NM = {lam: (3.0, 6.0, 10.0, 13.0, 17.0, 20.0, 27.0, 35.0, 42.0, 50.0, 56.0, 62.0, 70.0) for lam in (1.0, 1.3)}
                                             # 3 and 6 nm added: user, 2026-12-09 ("Zudem simuliere noch für 3 und 6 nm die Diffusion")
                                             # decided by user, 2026-12-09 ("mache das gleiche nochmal mit den 20mg SEM Bildern und den
                                             # weiteren Partikeln ... Partikel Größen von 10, 13, 17, 20, 27, 35, 42, 50, 56, 62, 70 nm"),
                                             # particle diameters per lambda of GD_RECON_LAMBDAS, run from small to large. Before that
                                             # (same day): native 10, 14 nm, +30 % 35, 50 nm ("erstmal nur 10 14 für nativ und 35 und 50")
GD_LONG_IMAGES = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_009", "20mg_50nm_350kx_007", "20mg_50nm_350kx_011", "20mg_100nm_80kx_007")
                                             # decided by user, 2026-12-09 ("rechne nur 5 Netzwerke"; choice "die 5 höchstaufgelösten"):
                                             # networks of rechne_diffusion_lang.py and of the Amsden mesh size (all BSE, 0.54-0.77 nm/px)
GD_LONG_STOP_WHEN_STUCK = True               # decided by user, 2026-12-09 ("Breche das vorgehen ab, wenn die Partikel stecken bleiben"):
                                             # rechne_diffusion_lang.py stops the size series of a network and lambda at the first particle
                                             # that is stuck; larger particles are not simulated and count as stuck. "Stuck" = PROPOSED, not
                                             # approved: the pore space open to the particle centre (F > radius) has no periodically
                                             # percolating cluster (hydrosim.mobility.wrapping_components), or no tracer starts in one
GD_LONG_STUCK_RATIO = 0.0                    # PROPOSED, not approved (2026-12-09): D_eff/D0 of a stuck network in the mean over the
                                             # networks (all tracers, user "Alle Teilchen": a trapped tracer has no long-time diffusion);
                                             # sizes where every network is stuck are left out of the Amsden fit
# ── six face views of the fibril cube, reconstruction and depth-law calibration (user, 2026-12-03: "Erst wird ein Stäbchenwürfel erzeugt.
#    Dann werden von allen Seiten mit dem Renderer Bilder gemacht ... sechsmal der Tiefenrenderer angepasst bis der Würfel optimal passt";
#    obsolete/scripts/reconstruction/occlusion_cube_views.py, recon/cube_views.py) ──
```
