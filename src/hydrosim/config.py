"""
Configuration of the hydrogel network simulation: paths, physical parameters and
model parameters. Every value states who decided it:
  # decided by user, YYYY-MM-DD      fixed by the user in the conversation
  # from <source>                    taken from a measurement or another repository
  # PROPOSED, not approved           set by Claude, open for the user to change
Units: nm, s, K, Pa s unless the name says otherwise.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

# ── Paths ──
REPO_ROOT = Path(os.environ["HYDROSIM_REPO_ROOT"]).resolve() if "HYDROSIM_REPO_ROOT" in os.environ else Path(__file__).resolve().parents[2]
GITHUB_ROOT = REPO_ROOT.parent
HYPOPY_SOFTWARE = GITHUB_ROOT / "HyPoPy" / "software"              # read-only import, never modified
HYDRO_ANALYSIS_ROOT = GITHUB_ROOT / "Hydrogel-Data-Analysis"        # read-only import, never modified
THESIS_STYLE = HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "thesis.mplstyle"
OUTPUT_ROOT = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder"
                   r"\Experiments and Results - Data\Hydrogel_Simulation")
CACHE_DIR = OUTPUT_ROOT / "cache"

# Measured reference: HyPoPy run chosen by the user (2026-10-12)
REFERENCE_RUN = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder"
                     r"\Experiments and Results - Data\HyPoPy Results"
                     r"\Porenanalyse_Auswertungsbilder_20261008_205336")
# Raw SEM folders searched (read-only) for the reference images, in this order
SEM_DATA_ROOT = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT")   # from user: data moved here (found 2026-11-10;
                                             # before E:\...\SEM\Auswertungsbilder\CPT and E:\...\SEM\CPT), read-only
REFERENCE_IMAGE_ROOTS = (SEM_DATA_ROOT,
                         Path(r"H:\Daten Promotion Sicherung\SEM\CPT"))
REFERENCE_CONCENTRATION_PREFIX = "20mg_"     # decided by user, 2026-10-12 (20 mg/mL gel)
REFERENCE_GROUP = "CPT"                      # decided by user, 2026-10-12 (CPT 350k x class)
REFERENCE_PIXEL_NM = 0.770833                # decided by user, 2026-10-12 (0.77 nm/px class)

# ── Physical parameters ──
CONCENTRATION_MG_PER_ML = 20.0               # decided by user, 2026-10-12
POLYMER_DENSITY_G_PER_CM3 = 1.35             # decided by user, 2026-10-12 (peptide/protein)
FIBRIL_DIAMETER_MEAN_NM = 12.5               # decided by user, 2026-10-12 ("11-14 nm, Gaussian")
FIBRIL_DIAMETER_SD_NM = 0.75                 # decided by user, 2026-10-12 (11-14 nm = +-2 SD, first start)
TEMPERATURE_K = 293.15                       # decided by user, 2026-10-12
VISCOSITY_PA_S = 1.002e-3                    # decided by user, 2026-10-12 (water, 20 degC)
BOLTZMANN_J_PER_K = 1.380649e-23             # exact SI value


def polymer_volume_fraction(concentration_mg_per_ml: float = CONCENTRATION_MG_PER_ML,
                            density_g_per_cm3: float = POLYMER_DENSITY_G_PER_CM3) -> float:
    """Dry polymer volume fraction phi = c / rho (mg/mL = kg/m^3, g/cm^3 = 1000 kg/m^3)."""
    return concentration_mg_per_ml / (1000.0 * density_g_per_cm3)


PHI_WET = polymer_volume_fraction()          # 0.01481 for 20 mg/mL and 1.35 g/cm^3

# ── Network generator (port of Hydrogel-Data-Analysis/hydro_analysis/3D_Visualisation/3D_Print_Hydrogel) ──
# Lengths of the printed model were in mm for a 4 mm thick fibril; here they are in nm
# and relative quantities (gap, avoidance band, contact spacing) are scaled with the radius.
PERSISTENCE_LENGTH_NM = 300.0                # PROPOSED, not approved (fitted against SEM, see fit script)
FIBRIL_CONTOUR_LENGTH_NM = 600.0             # PROPOSED, not approved
STEP_NM = 2.0                                # PROPOSED, centre-line step of the chain growth
MIN_GAP_NM = 2.5                             # PROPOSED, gaps narrower than this become junctions (0.4 r, as print)
CONTACT_SPACING_NM = 3.0                     # PROPOSED, spacing of junctions along a parallel run (0.5 r)
PARALLEL_COS = 0.7                           # from 3D_Print_Hydrogel (|cos| > 0.7 counts as parallel)
AVOID_EXTRA_NM = 3.0                         # PROPOSED, avoidance acts up to 2 r + MIN_GAP + this (0.5 r)
AVOID_STRENGTH = 0.8                         # from 3D_Print_Hydrogel
MAX_END_BRIDGE_NM = 300.0                    # PROPOSED, search radius for the partner of a free end (~3 meshes at 20 mg/mL)
SPHERE_SPACING_NM = 0.5                      # tube = union of spheres; ripple <= s^2/(8 r) = 0.005 nm
PHI_TOLERANCE = 0.01                         # PROPOSED, relative tolerance of the volume-fraction iteration
# Adhesion at crossings (user, 2026-10-12: contact rules may be changed for more contacts and connected ends):
# two non-parallel fibrils whose surfaces pass closer than ADHESION_GAP_NM are bent towards each other until
# they touch, each by half the gap, with a Gaussian profile of sd ADHESION_WIDTH_NM along the fibril.
ADHESION_GAP_NM = 0.0                        # PROPOSED, 0 = no adhesion (generator as before)
ADHESION_WIDTH_NM = 9.0                      # PROPOSED, bending length ~ one fibril thickness

# ── SEM model (CPT, 350k x class) ──
SEM_PIXEL_NM = REFERENCE_PIXEL_NM            # from the reference images
SEM_SHAPE = (1024, 1536)                     # from the reference images (FEI data bar removed)
SEM_VISIBLE_DEPTH_NM = 105.0                 # decided by user, 2026-10-15 ("dann auf 105nm festlegen": D_vis of the joint BSE + SE
                                             # fit of 013/014); before: 60 nm (2026-10-13, "ca 3 Faserschichten"), 85 nm
                                             # (2026-10-12), 33 nm earlier; results computed with 60 nm carry D60 in their names
SEM_TOP_LAYER_DEPTH_NM = 5.5                 # PROPOSED, best of 5.5 / 8 / 11 nm in sem_parameter_refine.py (grid edge)
SEM_DEPTH_EXPONENT = 1.0                     # PROPOSED, brightness (1 - depth / visible depth)^exponent
SEM_EDGE_SEC_MAX = 3.0                       # PROPOSED, cap of the 1/cos(tilt) edge (topography) contrast
SEM_BOX_NM = (1200.0, 800.0, 200.0)          # PROPOSED, periodic block for one SEM field (>= field of view)
SEM_CUT_PLANES_NM = (50.0, 150.0)            # PROPOSED, two cuts per block, 100 nm apart (> visible depth + 2 r)

# ── SEM densification (CPT state) ──
# phi_SEM = q * phi_wet. At q = 1 a 33 nm slab covers only ~5 % of the image (see README),
# the measured images show ~85 %; q is therefore fitted against the reference.
SWEEP_Q = (1, 2, 4, 8, 12, 16, 20, 24, 28, 32, 40)        # PROPOSED, sweep of the fit
# Chosen state "sem_fit" (PROPOSED, open decision): top-5 of the size score with and without
# reference preprocessing, score over all 12 targets 1.97 with reference preprocessing.
SEM_FIT_Q = 30.0
SEM_FIT_PERSISTENCE_NM = 500.0
SWEEP_PERSISTENCE_NM = (50.0, 150.0, 500.0)               # PROPOSED, sweep of the fit
FIT_TARGETS = ("Porenanteil_lose", "Porenanteil_restriktiv",            # pore fraction
               "lt_mean_lose_nm", "lt_mean_restriktiv_nm",              # pore size (local thickness)
               "edm_lose_nm", "edm_restriktiv_nm",                      # pore size (HyPoPy EDM)
               "circularity_lose", "circularity_restriktiv",            # shape
               "aspect_ratio_lose", "aspect_ratio_restriktiv",
               "solidity_lose", "solidity_restriktiv")                  # PROPOSED, equal weights

# ── Geometry / diffusion block ──
CUBE_NM = 600.0                              # PROPOSED, periodic cube for 3D pore sizes and diffusion
FIELD_H_NM = 1.0                             # PROPOSED, grid of the distance field used by BD and throat
FIELD_H_COARSE_NM = 2.0                      # PROPOSED, grid of the 3D local-thickness distribution
PRINT_SCALE_MM_PER_NM = 0.2                  # PROPOSED, 600 nm cube -> 120 mm printed block (as BOX_MM)

# ── Brownian dynamics ──
BD_SIGMA_NM = 0.2                            # PROPOSED, rms step per axis near walls (convergence tested)
BD_SAFETY = 6.0                              # PROPOSED, free jumps only if wall distance > 6 x jump rms
BD_N_PARTICLES = 16384                       # PROPOSED
BD_MAX_FREE_SUBSTEPS = 4096                  # PROPOSED, cap of combined free steps

SEEDS = (11, 12, 13)                         # PROPOSED, network realisations per parameter set

# ── SEM rod renderer, iteration 1 (task docs/task_sem_rod_renderer_iteration1.md) ──
RECON_CROP_DIR = SEM_DATA_ROOT / "Ausschnitte_Segmentiert"   # from user, read-only (segmentation corrected by the user 2026-11-11)
# -- check of the automatic centre lines against hand-drawn polylines (user, 2026-11-11: "ich habe sowohl die markierten als auch den
#    'ersten Test' verbessert ... wie läuft der Test nun auf dem neuen Bild? Wieviele Fasern werden gefunden");
#    scripts/validation/detection_vs_manual.py --
MANUAL_TEST_DIRS = (RECON_CROP_DIR, SEM_DATA_ROOT / "erster Test")   # from user, read-only: crops <image>[-n].tif with ImageJ polylines
DETECT_TOL_NM = 4.5                          # PROPOSED: a hand line counts as found where an automatic line is closer than half a fibril
                                             # thickness (RECON_FIBRIL_THICKNESS_NM / 2)
DETECT_FOUND_SHARE = 0.5                     # PROPOSED: a hand-drawn fibril counts as found if at least half of its length is covered
# -- renderer calibration on the automatic centre lines (user, 2026-11-11: "anhand des Blauen den rendrer optimieren");
#    scripts/reconstruction/renderer_calibration_auto.py --
RECON_AUTO_OUT = SEM_DATA_ROOT / "Rekonstruktion_Iteration1_Auto"   # PROPOSED (next to RECON_ITER1_OUT)
RECON_AUTO_MIN_PIECE_NM = 2.0                # PROPOSED, automatic line pieces inside a crop shorter than this are dropped (the hand
                                             # segmentation has border pieces down to 1.6 nm)
RECON_AUTO_MARGIN_NM = 15.0                  # PROPOSED, automatic lines up to this distance outside a crop are rendered as well (~3 sigma0)
RECON_AUTO_FIX_K = True                      # decided by user, 2026-11-11 ("okay dann breitenzunahme auf 0"): the width growth k is not fitted.
                                             # With the margin lines and k free the fit left the physical range (sigma0 -> 0, k 0.35,
                                             # backgrounds -46 000 .. +113 000 counts); every other fit gave k ~ 0
RECON_AUTO_K_FIXED = 1e-6                    # PROPOSED, value of k while RECON_AUTO_FIX_K (0 is not representable: k is fitted as log k)
RECON_AUTO_GAUGE_MIN_NM = 10.0               # PROPOSED, a rod defines the reference z = 0 only with at least this length of its axis inside
                                             # the crop (decided by user, 2026-11-11: reference only from rods with a visible axis)
# calibration rods: the renderer step counts only the surroundings of bright, long rods (decided by user, 2026-11-11: "ja dann machen
# wir das" - deep, fragmented rods out of the renderer calibration; artefacts of overlapping rods behind are uncertain). Thresholds:
RECON_AUTO_CAL_MIN_NM = 15.0                 # PROPOSED value; user, 2026-11-11: "schwellen können lockerer sein" (first run 25 nm: 5 rods)
RECON_AUTO_CAL_MIN_BRIGHT = 0.10             # PROPOSED value (first run 0.25); on-axis brightness above the background at least this
                                             # share of the brightest rod with a visible axis
RECON_AUTO_WIDTH_PER_ROD = False             # decided by user, 2026-11-11 ("nein die Breite soll nicht geändert werden"): one width sigma0
                                             # for all rods (record of the decision; the dense renderer has no per-rod width)
RECON_AUTO_LINK = False                      # decided by user, 2026-11-13 ("ja weglassen"): the lines are NOT linked for the renderer calibration
                                             # (no gain in the image: chi2/px 11.31 unlinked vs 12.06 linked on the whole image). The linking
                                             # itself (2026-11-11/12: bright bridges <= 15 nm, depth rule) stays for contour / persistence length
RECON_AUTO_LINK_DEPTH = True                 # decided by user, 2026-11-11 ("würde ich vor allem die fasern verbinden, die zu der Tiefe passen"):
                                             # the depth steps of FIBRE_LINK_SCHEDULE apply (773 -> 589 fibres; without them 415, with wrong bridges)
RECON_AUTO_ROUNDS = 80                       # PROPOSED, most rounds of z step / renderer step (no joint polish: it would let the deep rods in
                                             # again; 5 rounds were not converged, F still fell 5 % per round)
RECON_AUTO_STOP_REL = 1e-3                   # PROPOSED, stop when the objective of the whole crops changes less than this in a round
RECON_AUTO_BRIDGE_MAX_NM = 15.0              # decided by user, 2026-11-12 ("als distanz würde ich 15 nm machen"): longest gap that is bridged
RECON_AUTO_BRIDGE_BRIGHT = True              # decided by user, 2026-11-12 ("ich finde 2 sehr gut"): a gap is bridged only where the image along
                                             # the bridge is bright (the fibril lies under another one), printing/fibres_iter.bright_bridge
RECON_AUTO_BRIDGE_REL = 0.9                  # PROPOSED, 'bright' = the 10 % quantile of the smoothed image along the bridge is at least this
                                             # share of the darker of the two fibril ends
# -- the same calibration on the whole image (user, 2026-11-13: "evtl ändert sich das mit einer Eichung auf größerer Fläche");
#    scripts/reconstruction/renderer_calibration_image.py, sparse renderer on the GPU --
RECON_IMG_OUT = SEM_DATA_ROOT / "Rekonstruktion_Renderer_Bild"   # PROPOSED (next to RECON_AUTO_OUT)
RECON_IMG_BIN = 4                            # decided by user, 2026-11-11 ("binning is good - could be even more"); crops: depth change
                                             # median 0.25-0.65 nm at 4 x 4, up to 2 nm at 8 x 8 (pixel reaches the apparent width)
RECON_IMG_Z_ITER = 300                       # PROPOSED, L-BFGS iterations of a z step (depths + background grid)
RECON_IMG_R_ITER = 100                       # PROPOSED, L-BFGS iterations of a renderer step (A0, sigma0)
RECON_IMG_TOP_QUANTILE = 0.01                # PROPOSED, reference z = 0 = this length-weighted quantile of the depth of all rods (as the
                                             # batch pipeline; the minimum of ~700 rods would be set by one outlier)
# -- renderer adopted by the user, 2026-11-13 ("ja renderer so übernehmen"): calibrated on the whole image 013 with the unlinked
#    automatic lines (scripts/reconstruction/renderer_calibration_image.py, RECON_IMG_OUT/calibration.json, 4 x 4 binned) --
RECON_RENDERER_LAW = "exp"                   # decided by user, 2026-11-11 ("nur Exp"); depth scale RECON_LAMBDA_NM (fit frame, not physical)
RECON_RENDERER_K = 0.0                       # decided by user, 2026-11-11: no width growth with depth
RECON_RENDERER_SIGMA0_NM = 5.84              # from renderer_calibration_image.py (image 013, 562 calibration rods), adopted by user 2026-11-13
RECON_RENDERER_A0_TOP_013 = 65771.0          # from the same run: counts of a rod at the reference depth (1 % quantile of all depths). Holds for
                                             # image 013 only: A0 depends on the detector contrast / brightness of each image
# -- position of the centre lines (user, 2026-11-11: "before changing the renderer we must improve the position of the rods");
#    recon/position.fit_position, scripts/validation/position_refinement_test.py. Not used by the pipeline yet. --
POS_FIT_MIN_LENGTH_NM = 15.0                 # PROPOSED, shorter rods (border pieces) keep their position: their shift is not determined
POS_FIT_MAX_SHIFT_NM = 8.0                   # PROPOSED, largest lateral shift of a rod (~ 1 fibril thickness)
POS_FIT_MAX_NFEV = 40                        # PROPOSED, evaluations of the outer least-squares search (width + shifts)
# dummy example: the whole reconstruction chain on one small real crop (user, 2026-11-11: "bevor also hier weiter schlecht simmuliert
# wird, machen wir doch als dummy beispiel ein kleinen Testausschnitt eines Bildes"; choice "Echter kleiner Ausschnitt",
# "20mg_50nm_350kx_012"); scripts/validation/dummy_crop.py
DUMMY_CROP = SEM_DATA_ROOT / "erster Test" / "20mg_50nm_350kx_012.tif"   # decided by user, 2026-11-11 (168 x 135 px, 17 hand lines)
RECON_ORIGINAL = SEM_DATA_ROOT / "20mg_50nm_500kx_013.tif"  # read-only
RECON_OUT = SEM_DATA_ROOT / "Rekonstruktion_Iteration1"       # decided by user, 2026-10-12
RECON_ITER1_OUT = SEM_DATA_ROOT / "Rekonstruktion_Iteration1_Seg2"   # PROPOSED: rerun of iteration 1 with the segmentation corrected
                                             # by the user (2026-11-11); RECON_OUT keeps the run of 2026-10-12 that the later steps use
RECON_PIXEL_NM = 0.539583                    # from FEI metadata of RECON_ORIGINAL (PixelWidth 5.39583e-10 m)
# Position (x, y) of each crop in the original, from template matching (NCC = 1.0)
RECON_CROP_ORIGIN = {1: (1138, 224), 2: (1029, 30), 3: (1404, 820), 4: (768, 180)}   # crops re-cut by the user 2026-11-11
RECON_CROP_ORIGIN_2026_10_12 = {1: (1137, 223), 2: (1029, 30), 3: (1404, 816), 4: (768, 180)}   # crops of the first run (record)
RECON_TRAIN_CROPS = (1, 2, 3)                # decided by user, 2026-10-12 (crop 4 only after calibration)
RECON_TEST_CROP = 4                          # decided by user, 2026-10-12 (4a: 2 rods, rest masked; 4b: all rods)
RECON_SELECT_MIN_KNOTS = 3                   # PROPOSED, stage 4a picks among rods with >= 3 knots (>= 25 nm)
RECON_MASK_OTHER_NM = 9.0                    # PROPOSED, stage 4a masks pixels closer than this to a rod not fitted (~2.5 sigma0)
RECON_RESAMPLE_PX = 0.25                     # PROPOSED, centre-line resampling for the pixel geometry
RECON_BORDER_PX = 8.0                        # PROPOSED, a polyline end closer than this to the border leaves the crop
RECON_EXTEND_PX = 16.0                       # PROPOSED, such ends are extended outwards so no end taper shows
RECON_KNOTS_BY_LENGTH_NM = ((25.0, 2), (50.0, 3), (np.inf, 4))   # PROPOSED, z knots: L < 25 nm -> 2 (offset, slope)
RECON_PRIOR_LP_NM = SEM_FIT_PERSISTENCE_NM   # PROPOSED, worm-like-chain prior (Lp / 2) * int z''^2 ds
RECON_ORDER_TAU_NM = 1.0                     # PROPOSED, softness of the depth order at crossings
RECON_QUAD_NODES = 32                        # PROPOSED, Gauss-Legendre nodes of the cross-section integral
RECON_PROFILE_HALF_NM = 12.5                 # PROPOSED, half width of the perpendicular profiles (2 r)
RECON_PROFILE_BIN_S_NM = 4.0                 # PROPOSED, profile bin along the axis (averages the beading)
RECON_PROFILE_BIN_D_PX = 1.0                 # PROPOSED, profile bin across the axis
RECON_WINDOW_NM = 16.5                       # PROPOSED, score window: pixels closer than this to a fitted rod
RECON_SMOOTH_PX = 1.5                        # PROPOSED, Gaussian smoothing before NCC and gradient similarity
RECON_W_NCC = 10.0                           # PROPOSED, weight of (1 - NCC) in the score
RECON_W_GRAD = 5.0                           # PROPOSED, weight of (1 - gradient similarity) in the score
RECON_MAX_ROUNDS = 5                         # decided by user, 2026-10-12 (task stop condition)
RECON_STOP_REL = 0.01                        # decided by user, 2026-10-12 (< 1 % over 2 rounds)
RECON_Z_HOPS_NM = (-8.0, 8.0)                # PROPOSED, per-rod depth hops against the bright/sharp vs dark/blurred ambiguity
RECON_K_STARTS = (0.01, 0.1, 0.3)            # PROPOSED, multi-start of the width growth k (bright/sharp vs dark/blurred)
# Depth scale of the exp law. Brightness and width fix only z / lam (exact symmetry, see
# recon/model.py), so lam is a fixed unit: the rod signal falls to 10 % (about 3 noise sd at
# A0 ~ 30 000 counts) at the visible depth of the user (33 nm): lam = 33 nm / ln 10.
# The fit runs in an internal depth frame in which the lin law reaches zero at RECON_FIT_DEPTH_NM; the physical
# depth follows from the scale c of every image (recon/scale.py). Value of the former SEM_VISIBLE_DEPTH_NM, kept so
# that all fits and caches stay valid (exact scale symmetry).
RECON_FIT_DEPTH_NM = 33.0                    # internal unit of the renderer fit (not a physical depth)
RECON_LAMBDA_NM = RECON_FIT_DEPTH_NM / np.log(10.0)     # PROPOSED, not approved (scale of all z in nm)
RECON_STERIC_DIAMETER_NM = FIBRIL_DIAMETER_MEAN_NM      # from the user's fibril diameter: crossing rods are >= 1 diameter apart in z
RECON_START = {"sigma0": 3.0, "k": 0.05, "r": 0.5 * FIBRIL_DIAMETER_MEAN_NM,
               "beta": 0.5}                  # PROPOSED, start values of the renderer fit (nm, -, nm, -)
RECON_BETA_MIN = -0.9                        # PROPOSED, profile exponent > -1 keeps the edge term integrable
RECON_PROFILE_LIK_POINTS = 9                 # PROPOSED, grid points of each profile likelihood
RECON_RENDERER_SAMPLES = 24                  # PROPOSED, renderer draws for the z uncertainty of test crops
RECON_SHIFT_PRIOR_NM = 2.0                   # PROPOSED, sd of the perpendicular centre-line shift (sensitivity check only)

# ── SEM rod renderer on the whole image (task docs/task_sem_rod_full_image.md) ──
RECON_FULL_OUT = SEM_DATA_ROOT / "Rekonstruktion_Gesamtbild"   # PROPOSED (analogous to RECON_OUT)
RECON_FULL_LAW = "lin"                       # from iteration 1 (cross-validation), renderer held fixed
RECON_FULL_RIDGE_SCALE_PX = 6.0              # PROPOSED, Hessian scale ~ apparent fibril sd (sigma0 = 4.2 nm = 7.8 px)
RECON_FULL_RIDGE_LOW = 2.0                   # PROPOSED, hysteresis low = this x noise sd of the ridge response
RECON_FULL_RIDGE_HIGH = 4.0                  # PROPOSED, hysteresis high
RECON_FULL_SPUR_PX = 16                      # PROPOSED, skeleton spurs shorter than this are removed
RECON_FULL_JUNCTION_MERGE_PX = 12            # PROPOSED, junctions joined by a shorter branch are one crossing
RECON_FULL_GAP_PX = 40                       # PROPOSED, free ends facing each other closer than this are joined (~2 fibril FWHM)
RECON_FULL_GAP_COS = 0.9                     # PROPOSED, the two ends must be anti-parallel within ~25 deg
RECON_FULL_KINK_HALF_PX = 8                  # PROPOSED, chains are split at kinks measured over +-8 px (4.3 nm)
RECON_FULL_KINK_DEG = 40.0                   # PROPOSED, ... turning by more than this
RECON_FULL_LATERAL_PX = 4.0                  # PROPOSED, lateral offset allowed when joining ends across a gap
RECON_FULL_REFINE_STEP_PX = 2.0              # PROPOSED, vertex spacing of the refined centre lines
RECON_FULL_REFINE_SMOOTH_PX = 6.0            # PROPOSED, smoothing window of the refined centre lines
RECON_FULL_CROSS_COS = 0.85                  # PROPOSED, branches continuing within ~32 deg through a junction are one rod
RECON_FULL_MAX_SHIFT_PX = 4.0                # PROPOSED, sub-pixel refinement of the centre line across the rod
RECON_FULL_MIN_LENGTH_NM = 10.0              # PROPOSED, shorter rods are dropped
RECON_FULL_ENTRY_NM = 22.0                   # PROPOSED, a rod affects pixels up to this distance (exp(-d^2/2 sigma0^2) < 1e-6)
RECON_FULL_PAIR_NM = 15.0                    # PROPOSED, occlusion pairs only where both entries are closer (alpha < 0.0017 beyond, <= 83 counts)
RECON_FULL_BG_SPACING_PX = 96                # PROPOSED, background field on a grid with this node spacing (52 nm)
RECON_FULL_BG_SMOOTH = 1.0                   # PROPOSED, weight of the second-difference prior of the background grid
RECON_FULL_TILE_PX = 256                     # decided by user, 2026-10-12 ("25 or 40 tiles per image"): 6 x 4 = 24 tiles of 138 nm
RECON_FULL_TILE_HALO_PX = 64                 # PROPOSED, halo rendered around each tile (35 nm > entry reach 22 nm)
RECON_FULL_TILE_SWEEPS = 2                   # PROPOSED, Jacobi sweeps over all tiles
RECON_FULL_POLISH_ITER = 300                 # PROPOSED, L-BFGS iterations of the global polish after the tiles
RECON_FULL_GLOBAL_FIT_S = 1289.0             # from the first run (2026-10-12): wall time of the global fit, for the comparison

# ── Whole image, recalibration (user answers 2026-10-12, docs/task_sem_rod_full_image.md) ──
RECON_FULL_VIS_MARGIN_NM = 2.0               # PROPOSED, opacity fades out between D - 2 nm and D (decided by user: rods below D invisible)
RECON_FULL_VIS_SOFT_NM = 0.5                 # PROPOSED, softness of that fade
RECON_FULL_WIDTH_PRIOR = 0.25                # PROPOSED, sd of the per-rod log width offset eta
RECON_FULL_WIDTH_MAX_LOG = 0.6931            # PROPOSED, sigma_k = sigma0 exp(W tanh(eta / W)), W = ln 2: width within x0.5 .. x2
RECON_FULL_PRUNE_SD = 1.0                    # PROPOSED, a rod is dropped if its peak is less than this x noise sd above the local background
RECON_FULL_RECAL_DIR = "recalibration"       # sub-folder of RECON_FULL_OUT
RECON_FULL_RECAL_ITER = 1000                 # PROPOSED, L-BFGS iterations of a calibration fit (renderer + widths + z)
RECON_FULL_TEST_ITER = 500                   # PROPOSED, L-BFGS iterations of a test / refit (widths + z)
RECON_FIBRIL_THICKNESS_NM = 9.0              # decided by user, 2026-10-12 (true fibril thickness for the depth scale; the
                                             # apparent width ~14-23 nm contains blur, "rods eigentlich ca 6-8 nm", then "9 nm dicke annehmen")
RECON_FULL_SYS_SD_NM = 1.5                   # from the comparison with iteration 1 (RMS 0.3-2.4 nm): systematic depth error per rod
RECON_FIB_LINK_PX = 40                       # PROPOSED, segment ends closer than this can be joined into one fibril
RECON_FIB_COS = 0.8                          # PROPOSED, ... if anti-parallel within ~37 deg
RECON_FIB_DZ_NM = 3.0                        # PROPOSED, ... and the depth step is at most max(this, 2 sd)
RECON_FIB_FIT_NM = 40.0                      # PROPOSED, persistence fit on contour separations up to this
RECON_FIB_DIR_NM = 5.4                       # PROPOSED, end direction measured over this length (40 samples at 013)

# ── All CPT evaluation images (task docs/task_sem_rod_batch.md) ──
RECON_BATCH_IN = SEM_DATA_ROOT      # from user, read-only
RECON_BATCH_OUT = SEM_DATA_ROOT / "Rekonstruktion_Batch"  # PROPOSED (next to the other results)
# Parameters given in px at the 013 pixel size (0.5396 nm), as lengths in nm, with a lower limit in px;
# recon/pipeline.py sets the px values for every image from its own pixel size.
RECON_BATCH_PX_FROM_NM = {"RECON_FULL_RIDGE_SCALE_PX": (3.24, 1.5), "RECON_FULL_SPUR_PX": (8.6, 4),
                          "RECON_FULL_JUNCTION_MERGE_PX": (6.5, 3), "RECON_FULL_GAP_PX": (21.6, 6),
                          "RECON_FULL_KINK_HALF_PX": (4.3, 3), "RECON_FULL_MAX_SHIFT_PX": (2.2, 1.0),
                          "RECON_FULL_BG_SPACING_PX": (52.0, 16), "RECON_BORDER_PX": (4.3, 2),
                          "RECON_EXTEND_PX": (8.6, 3), "RECON_FIB_LINK_PX": (21.6, 6),
                          "RECON_FULL_LATERAL_PX": (2.16, 1.5), "RECON_FULL_REFINE_STEP_PX": (1.08, 1.0),
                          "RECON_FULL_REFINE_SMOOTH_PX": (3.24, 3.0)}   # PROPOSED
RECON_BATCH_INT_KEYS = ("RECON_FULL_SPUR_PX", "RECON_FULL_JUNCTION_MERGE_PX", "RECON_FULL_KINK_HALF_PX",
                        "RECON_FULL_BG_SPACING_PX")
RECON_BATCH_START_SIGMA0_NM = 4.2            # from iteration 1 (start value of the per-image calibration)
RECON_JOINT_OUT = RECON_BATCH_OUT.parent / "Rekonstruktion_BSE_SE"   # PROPOSED (next to the other reconstructions)
RECON_JOINT_PAIRS = [("20mg_50nm_500kx_013", "20mg_50nm_500kx_014"),   # joint fit on further pairs: decided by user, 2026-10-15
                     ("20mg_50nm_500kx_009", "20mg_50nm_500kx_010"),   # ("ja tue das"); selection PROPOSED: every 20 mg image of
                     ("20mg_50nm_350kx_007", "20mg_50nm_350kx_008"),   # the batch that is T1 (BSE) with a T2 (SE) image of the
                     ("20mg_50nm_350kx_011", "20mg_50nm_350kx_012"),   # same scan time (FEI metadata); 013 again on the crop as
                     ("20mg_100nm_80kx_007", "20mg_100nm_80kx_008"),   # the check against its whole-image fit
                     ("20mg_100nm_80kx_011", "20mg_100nm_80kx_012"),
                     ("20mg_350nm_80kx_005", "20mg_350nm_80kx_006")]
RECON_JOINT_PAIRS_SWAPPED = [("20mg_100nm_80kx_004", "20mg_100nm_80kx_003"),   # decided by user, 2026-10-16 ("ja"): images the
                             ("20mg_100nm_80kx_006", "20mg_100nm_80kx_005"),   # batch reconstructed from the SE signal (T2), with
                             ("20mg_50nm_80kx_016", "20mg_50nm_80kx_015")]     # the BSE image (T1) of the same scan time as partner
RECON_JOINT_CROP = (512, 768)                # user 2026-10-15: subset of the image ("sodass die Berechnung weniger Zeit dauert"); size PROPOSED: central quarter (rows, columns)
RECON_JOINT_MIN_NM = 5.0                     # PROPOSED, shortest piece of a centre line kept after cutting it to the crop
# Iterative fibre reconstruction (user, 2026-10-15: 4 iterations, as few fibres as possible, length 70-800 nm)
FIBRE_ITERATIONS = 4                         # decided by user, 2026-10-15
FIBRE_MIN_NM = 70.0                          # decided by user, 2026-10-15
FIBRE_MAX_NM = 800.0                         # decided by user, 2026-10-15
FIBRE_KNOT_NM = 25.0                         # PROPOSED, one depth knot per 25 nm of fibre
FIBRE_MAX_KNOTS = 33                         # PROPOSED (800 nm / 25 nm + 1)
FIBRE_LINK_SCHEDULE = [(1.0, 0.80, 3.0), (1.5, 0.75, 4.0), (2.0, 0.70, 5.0), (2.5, 0.65, 6.0)]   # decided by user, 2026-10-15 ("ja"): (link distance x RECON_FIB_LINK_PX, min cos, depth step nm) per iteration
FIBRE_FIT_ITER = 300                         # PROPOSED, L-BFGS iterations per fit
FIBRE_READING = "tails"                      # decided by user, 2026-10-15 ("unsichtbare Verlängerung"): a piece < FIBRE_MIN_NM is the visible part of a fibre of at least FIBRE_MIN_NM
FIBRE_VARIANTS = ("literal", "tails")        # PROPOSED: both readings computed for the comparison; literal = pieces < FIBRE_MIN_NM wait in the reservoir
FIBRE_CONV_BLOCKS = (7, 100)                 # PROPOSED, convergence check of the last iteration: blocks x L-BFGS iterations
FIBRE_TAIL_DEEP = 1.1                       # PROPOSED, start depth at the end of a prolongation: this x the visible limit of the fit frame
FIBRE_OUT = RECON_JOINT_OUT / "fibres_iterative"
RECON_PORES_H_NM = 1.0                       # PROPOSED, grid of the 3D pore analysis (centre-line voxelisation error <= h/2)
RECON_PORES_CORE_MARGIN_NM = 40.0            # PROPOSED, the 3D pore analysis ignores this border of the window
RECON_PORES_WINDOW_NM = 600.0                # PROPOSED, central window of every image for the 3D pore analysis

# ── Interactive tool, resolution profiles (scripts/reconstruction/sem_interactive.py, recon/interactive.py) ──
# Lyophilised samples (SE, 27-180 nm/px): strands of ~0.5-2 µm instead of 9 nm fibrils. The reconstruction runs in
# model units in which a strand of LYO_STRAND_THICKNESS_NM looks like a fibril of RECON_FIBRIL_THICKNESS_NM (pixel size
# divided by the unit scale), so every length parameter of the CPT method scales with the strand; results are scaled back.
LYO_STRAND_THICKNESS_NM = 1000.0             # PROPOSED, not approved (strands 0.5-2 µm in the 1500x-8kx images)
LYO_LENGTH_RANGE_NM = (12000.0, 300000.0)    # decided by user, 2026-10-26 ("unter der Auflösung Lyo sollen auch 12 µm und
                                             # 300 µm Länge zugelassen werden"; read as minimum and maximum fibril length)
LYO_PIXEL_MIN_NM = 10.0                      # PROPOSED, images with larger pixels open in the Lyo profile (CPT <= 3.4 nm/px)

# ── 3D cube with the measured 20 mg/mL network (docs/task_network_from_sem.md; user: no swelling or shrinking) ──
CUBE_STATE = "measured_20mg_D105"            # fourth cube: visible depth 105 nm (user 2026-10-16: cube results again with 105 nm; before:
                                             # "measured_20mg_D60" phi 0.115, "measured_20mg_cal" phi 0.10 at 85 nm, "measured_20mg" phi 0.08)
CUBE_PHI = 0.12                              # from calibration at the visible depth 105 nm (block_D105, user 2026-10-12: as the dry measured
                                             # sample): lowest score of the means over 2 seeds, 1.21 at 0.12 (0.10: 1.33, 0.14: 1.60, 0.08: 1.61);
                                             # the reconstructed core density falls with phi at 105 nm (1324 / 1119 / 1082 / 945) and no longer
                                             # fixes phi alone (at 60 nm: 0.115 from the density and the score; at 85 nm: 0.10)
CUBE_D_MEAN_NM = RECON_FIBRIL_THICKNESS_NM   # decided by user, 2026-10-12 (9 nm)
CUBE_D_SD_NM = 0.75                          # PROPOSED (sd of the wet diameter decided earlier, kept)
CUBE_PERSISTENCE_NM = 450.0                  # decided by user, 2026-10-13 (calibration: reconstructed Lp3d 53 / 59 / 67 nm at true 300 / 600 / 1000 nm
                                             # (block calibration), measured 57.5 nm -> ~450 nm (range ~200-900 nm)
CUBE_CONTOUR_NM = FIBRIL_CONTOUR_LENGTH_NM    # PROPOSED, 600 nm
CUBE_ADHESION_GAP_NM = 0.0                   # PROPOSED, adhesion at crossings off in the first cube
CUBE_L_NM = 300.0                            # PROPOSED, cube edge (~10 mesh sizes of ~30 nm)
CUBE_SEED = 21                               # PROPOSED
CUBE_PRINT_MM = 120.0                        # from 3D_Print_Hydrogel (BOX_MM = 120 mm printed block)
PRINT_ROD_DIAMETER_MM = 4.0                  # decided by user, 2026-10-13 (rod diameter of the printed model)
PRINT_EDGE_MM = 200.0                        # decided by user, 2026-10-13 (printed cube 20 x 20 x 20 cm)
PRINT_SEED = 31                              # PROPOSED, network realisation of the printed cube
# ── Printed model of the reconstructed SEM image (user, 2026-10-16: STL, base plate with the image, label
# "20 mg/ml C16 Hydrogel" + file name + scale bar, the 3D network above joined to the plate, no floating part,
# floating rods get a pillar) ──
PRINT_SEM_PAIR = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_014")   # PROPOSED (the image of the iterative fibre reconstruction)
PRINT_SEM_SOURCE = ("tails", 4)              # decided by user, 2026-10-16: iterative fibres B incl. the prolongations, last iteration
PRINT_SEM_LONG_SIDE_MM = 160.0               # decided by user, 2026-10-16 ("Längste Seite 16 cm"): longest side of the printed field
PRINT_SEM_ROD_DIAMETER_MM = 5.0              # decided by user, 2026-10-16 ("reingezoomt ... rods 5 mm im Durchmesser"): scale 5 mm / 9 nm;
                                             # the field is then a crop of the image (160 mm / 0.556 mm/nm = 288 nm wide)
PRINT_SEM_CROP_CENTRE = (0.5, 0.5)           # PROPOSED, centre of the crop as fraction of the image (x, y)
PRINT_SEM_Z_FACTOR = 0.5                     # decided by user, 2026-10-16 ("z Faktor Streckung auf 1/2"): depth drawn at half the xy scale
PRINT_SEM_GROUND_GROUPS = 8                  # decided by user, 2026-10-16: first "ca 40 Gruppen Kontakt mit der Bodenplatte" (47 groups at
                                             # 0.19 mm/nm); with 5 mm rods the crop has 12 groups (one network of 86 pieces + 10 single
                                             # short rods) -> "Mäßig absenken + Säulen": sunk 11 mm, 8 groups stand, the rest gets pillars
PRINT_SEM_MIN_PIECE_NM = 9.0                 # PROPOSED, fibre pieces shorter than one fibril diameter after cutting to the crop are dropped
PRINT_SEM_ENGRAVE_MM = 1.0                   # decided by user, 2026-10-16 ("Nur graviert, binär": fibre pixels 1 mm deep;
                                             # threshold = the user's loose threshold of the image, THRESH_USER_THRESHOLDS)
PRINT_SEM_LABEL_MARGIN_MM = 20.0             # decided by user, 2026-10-16 (label and scale bar on a ~2 cm margin below the image)
PRINT_SEM_LABEL = ("20 mg/ml C16 Hydrogel", "20mg_50nm_500kx_013/014")   # user text; second line PROPOSED (file names BSE/SE)
PRINT_SEM_SCALEBAR_NM = 50.0                 # PROPOSED (28 mm at 5 mm per 9 nm)
PRINT_SEM_PLATE_MM = 4.0                     # PROPOSED, plate thickness
PRINT_SEM_BORDER_MM = 3.0                    # PROPOSED, plate border around the image
PRINT_SEM_RAISE_MM = 1.0                     # PROPOSED, height of the raised text and scale bar
PRINT_SEM_OVERLAP_MM = 0.3                   # PROPOSED, minimum overlap of two tubes / tube and plate to count as joined
PRINT_SEM_PILLAR_MM = None                   # PROPOSED: None = pillar diameter = fibre diameter
PRINT_SEM_MIN_SPECK_MM2 = 0.5                # PROPOSED, engraved specks smaller than this are dropped
# ── Printed cubes of the SEM-calibrated network (user, 2026-10-16: rods 5 mm, cube 12 x 12 x 12 cm; and scaled to a mean
# pore of 2 cm, the smallest throat between pores reported) ──
PRINT_CUBE_STATE = "measured_20mg_D105"      # decided by user, 2026-10-16 ("SEM-Würfel 105 nm")
PRINT_CUBE_EDGE_MM = 120.0                   # decided by user, 2026-10-16
PRINT_CUBE_VARIANTS = (("rod5mm", "rod", 5.0), ("pore20mm", "pore", 20.0))   # decided by user, 2026-10-16: scale from the mean
                                             # rod diameter (5 mm) / from the mean 3D pore (cavity local thickness, 20 mm)
PRINT_CUBE_ORIGIN_NM = (0.0, 0.0, 0.0)       # PROPOSED, corner of the cut-out in the periodic cube
PRINT_CUBE_GRID_MM = 0.25                    # PROPOSED
PRINT_SEM_GRID_MM = 0.25                    # PROPOSED, grid of the distance field (20 points per rod diameter)

# ── Comparison with the measured particle diffusion (SPT, 20 mg/mL; read-only result of Hydrogel-Data-Analysis) ──
SPT_RESULT_FILE = HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate" / "cache" / "msd_20mg_result.pkl"   # from Hydrogel-Data-Analysis (MSD_FromTrackmate_20mg.py)
SPT_SCAN_PHI = (0.015, 0.03, 0.05, 0.07, 0.10)   # PROPOSED, diagnostic: volume fraction that reproduces the SPT D/D0
SPT_SCAN_SEED = 41                           # PROPOSED

# ── Uncertainty of pores and diffusion of the cube (seeds, phi and Lp ranges of the calibration) ──
UNC_SEEDS = (21, 22, 23)                     # PROPOSED, network realisations at the cube parameters
UNC_PHI = (0.10, 0.14)                       # PROPOSED, neighbouring calibration points at 105 nm (D60 cube: 0.105 / 0.125)
UNC_LP_NM = (250.0, 900.0)                   # PROPOSED, range of the Lp calibration (~200-900 nm)
UNC_DIAMETERS_NM = (5.0, 10.0, 20.0, 34.8, 50.5)   # PROPOSED; 34.8 / 50.5 nm = DLS sizes of the SPT particles

# -- Complete run on the calibrated cube (user, 2026-10-13): cross-sections -> HyPoPy, 3D pores, SPT-like diffusion --
CUT_POSITIONS_NM = (30.0, 90.0, 150.0, 210.0, 270.0)   # PROPOSED, planes per axis (x, y, z) through the 300 nm cube
SPT_FPS = 60.0                               # from the 20 mg SPT files (all 60 fps)
SPT_MPP_UM = 0.3                             # from the 20 mg SPT files (0.3 um per pixel)
SPT_SIM_FRAMES = 15                          # PROPOSED, ~ median measured track length (14 / 7 frames, minimum 10)
SPT_SIM_PARTICLES = 2048                     # PROPOSED
SPT_SIM_GROUPS = 12                          # PROPOSED, simulated tracks split into this many 'files' (measured: 12-21 per size)
SPT_FILES_GEL = HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate" / "cache" / "msd_20mg_files.pkl"    # from Hydrogel-Data-Analysis, read-only
SPT_FILES_WATER = HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate" / "cache" / "msd_d0_results.pkl"  # from Hydrogel-Data-Analysis, read-only
AMSDEN_RF_NM = 4.0                           # from Hydrogel-Data-Analysis MSD_Normalize_Hydrogel_vs_Water.py (RF_NM)
AMSDEN_IMMOBILE_NOMINAL_NM = 99.0            # from the same script: nominal sizes above this enter with D/D0 = 0

# -- Dynamic network (docs/task_dynamic_network.md, user 2026-10-13): Monte-Carlo jitter of fibril beads and spheres,
#    contacts are bonds that open only with probability DYN_P_OPEN per breaking move, new partners may bind --
DYN_BEAD_NM = 3.0                            # PROPOSED, bead spacing along the fibrils (tube = union of beads, r = 4.5 nm)
DYN_TETHER = (0.8, 1.2)                      # PROPOSED, allowed bead distance along a chain in units of DYN_BEAD_NM
DYN_BOND_GAP_NM = MIN_GAP_NM                 # contact = bond when the surfaces are closer than this (generator junction rule)
DYN_P_FORM = 1.0                             # decided by user, 2026-10-13 ("neue Partner möglich": every new contact binds)
DYN_MAX_BONDS = 8                            # PROPOSED, bonds per bead
DYN_SPHERE_STEP_NM = 1.0                     # PROPOSED, MC step of the spheres (uniform in [-s, s]^3; free MSD = s^2 per sweep)
DYN_P_OPEN = (0.01, 0.1, 1.0)                # decided by user, 2026-10-13 (small scan; 1 = as without bond)
DYN_JITTER_NM = (0.25, 0.5, 1.0)             # decided by user, 2026-10-13 (small scan, MC step of the fibril beads)
DYN_SPHERES = {34.8: 8, 50.5: 8}             # PROPOSED, spheres per box (DLS diameters of the SPT particles)
DYN_SWEEPS = 20000                           # PROPOSED, MC sweeps per run
DYN_RECORD_EVERY = 50                        # PROPOSED
DYN_SEED = 51                                # PROPOSED

# -- Network matched to the measured diffusion (user, 2026-10-13: "Netz z.B. durch Fibrillenlänge und Dichte verändern, bis die
#    Ergebnisse mit den gemessenen übereinstimmen"); rigid network, BD + SPT-like evaluation as amsden_fit.py --
MATCH_POINTS = [(phi, lc) for phi in (0.03, 0.04, 0.05) for lc in (200.0, 600.0, 2000.0)] + [(0.025, 200.0), (0.0275, 200.0)]   # PROPOSED, (phi, contour nm); refinement after the loc-error check
MATCH_L_NM = 300.0                           # PROPOSED, cube edge (as the calibrated cube)
MATCH_SEED = 61                              # PROPOSED
SPT_EXPOSURE_MS = 16.666                     # from the 20 mg SPT .rec files (exposure_ms of every file in msd_20mg_files.pkl, = 1 / fps)
SPT_BLUR_SUBSTEPS = 32                       # PROPOSED, positions averaged per exposure (user's synthetic pipeline test: 40-50; 10 biased K -4 %)
SPT_DRIFT_MIN_TRACKS_PER_FRAME = 30.0        # from Hydrogel-Data-Analysis msd_pipeline.py (DRIFT_MIN_TRACKS_PER_FRAME, E009 B)

# -- Network matched to the data chapter (user, 2026-10-27: "statt 12nm fibrillen radius 10 nm ausprobieren und mit den informationen
#    des Datachapter die entsprechende simmulation so anpassen, dass du möglichst gut an meine Werte des Amsden fit kommst");
#    rigid network, SPT-like tracks with motion blur + measured sigma, evaluated with the user's current pipeline (E046 B) --
CHAPTER_D_NM = (10.0, 20.0)                  # decided by user, 2026-10-27 ("10 nm"); read as fibril DIAMETER 10 nm (the "12 nm" = the documented
                                             # 12.5 nm diameter); 20 nm = the literal reading "radius 10 nm", run as a variant
CHAPTER_D_SD_NM = CUBE_D_SD_NM               # PROPOSED (0.75 nm as the cubes)
CHAPTER_PHI = {10.0: (0.030, 0.035, 0.040, 0.045, 0.050, 0.055),
               20.0: (0.10, 0.13, 0.16, 0.19, 0.22, 0.25)}   # PROPOSED scan (d 9 nm matched at phi ~0.03; phi ~ d^2 at equal length density)
CHAPTER_CONTOUR_NM = CUBE_CONTOUR_NM         # PROPOSED (600 nm; fibril length had no effect in diffusion_match)
CHAPTER_L_NM = 300.0                         # PROPOSED, cube edge of the scan (as diffusion_match)
CHAPTER_FINAL_L_NM = 600.0                   # PROPOSED, cube edge of the final network at the matched phi
CHAPTER_SEED = 71                            # PROPOSED
CHAPTER_CUT_STEP_NM = 60.0                   # PROPOSED, HyPoPy cross-sections every 60 nm per axis (as CUT_POSITIONS_NM)
CHAPTER_FRAP = (9.0, 0.90, 0.04)             # from the user's data chapter (FRAP wet, RT, Section 4.6): d (nm), D_eff/D0, SD
CHAPTER_XI_RANGE_NM = (22.0, 24.0)           # from the user's data chapter (Table 5.2, SPT + Amsden, r_f = 1.5 nm)
CHAPTER_REFERENCE = {                        # from the user's data chapter (message 2026-10-27), shown beside the values recomputed from the caches
    "Deff/D0 35 nm": "0.18 (0.13)", "Deff/D0 50 nm": "0.09 (0.07)", "n 35 nm": "0.80 ± 0.06", "n 50 nm": "0.31 ± 0.06",
    "dH >= 100 nm": "immobile", "xi Amsden (r_f 1.5 nm)": "22-24 nm", "FRAP Deff/D0, d = 9 nm": "0.90 ± 0.04"}

# -- Cube defined by parameters, chosen particle sizes simulated through it (user, 2026-10-28: "ein neues Skript, dass einen Cube
#    festlegt anhand von Parametern und dann ausgewählte Partikelgrößen hindurchsimuliert"), scripts/diffusion/cube_particles.py.
#    The defaults are the final d = 10 nm network of diffusion_match_chapter (same seed: identical network, a check of the script). --
SIM_CUBE_NAME = "chapter_d10"                # PROPOSED, name of the output folder OUTPUT_ROOT/cube_particles/<name>
SIM_CUBE_D_NM = 10.0                         # decided by user, 2026-10-27 (fibril diameter, CHAPTER_D_NM)
SIM_CUBE_D_SD_NM = CHAPTER_D_SD_NM           # PROPOSED (0.75 nm)
SIM_CUBE_PHI = 0.0429                        # from diffusion_match_chapter (phi* of d = 10 nm, matched to the Amsden fit; PROPOSED as default)
SIM_CUBE_PERSISTENCE_NM = CUBE_PERSISTENCE_NM   # decided by user, 2026-10-13 (450 nm)
SIM_CUBE_CONTOUR_NM = CHAPTER_CONTOUR_NM     # PROPOSED (600 nm)
SIM_CUBE_ADHESION_GAP_NM = 0.0               # PROPOSED, adhesion at crossings off (as all cubes)
SIM_CUBE_L_NM = CHAPTER_FINAL_L_NM           # PROPOSED, periodic cube edge (600 nm)
SIM_CUBE_SEED = CHAPTER_SEED                 # PROPOSED (71)
SIM_CUBE_HYDRO = "brinkman"                  # PROPOSED, "brinkman" (Phillips/Brinkman, fibril radius d / 2) or "none" (steric only, F_hydro = 1)
SIM_CUBE_PARTICLES = ((9.0, 0.0), (20.0, 0.0), (34.8, "measured"), (50.5, "measured"), (70.0, 0.0), (102.5, 0.0))
                                             # PROPOSED, (diameter nm, localisation sigma nm of the SPT tracks); "measured" = sigma of the
                                             # 20 mg SPT fit of the DLS size within 0.5 nm (SPT_RESULT_FILE), 0 = ideal tracks.
                                             # 9 nm = FRAP probe, 34.8 / 50.5 / 102.5 nm = DLS sizes of the SPT particles (35 / 50 / 100 nm)
SIM_CUBE_CUT_STEP_NM = CHAPTER_CUT_STEP_NM   # PROPOSED, HyPoPy cross-sections every 60 nm per axis

# -- Fibril diameter comparison (user, 2026-11-10: "der running fibril diameter von 10nm soll im vergleich mit 3nm 7nm und 14 nm ergänzt
#    werden -> ... nur um die Porendurchschnittsgröße und das Xi aus dem Amsden Fit der Simmulation. Für die Porengröße soll Hypopy also
#    nicht local Thickness verwendet werden"); scripts/analysis/diameter_comparison.py, cube_particles.run per diameter --
DIAM_CMP_D_NM = (10.0, 14.0, 7.0, 3.0)       # decided by user, 2026-11-10 (10 nm = running diameter SIM_CUBE_D_NM, first: cached check)
DIAM_CMP_SD_REL = 0.075                      # PROPOSED: diameter sd relative to d as SIM_CUBE_D_SD_NM / SIM_CUBE_D_NM (0.75 nm at 3 nm would
                                             # draw d <= 0 with p ~ 3e-5 per fibril); at 10 nm the cube is identical to chapter_d10
DIAM_CMP_PHI = SIM_CUBE_PHI                  # phi of the d = 10 nm skeleton (chapter_d10, 4.29 %); the other diameters follow phi ~ d^2
DIAM_CMP_MODE = "same skeleton"              # decided by user, 2026-11-11 ("Die Faserdicken sollen beim gleichen Skelett berechnet werden"):
                                             # the centre lines of chapter_d10 are kept, only the radii are scaled by d / 10 nm.
                                             # The first run at equal phi (2026-11-10) is kept as diameter_comparison_same_phi.json.
DIAM_CMP_PORE = "hypopy_edm"                 # decided by user, 2026-11-10: pore size = HyPoPy d_EDM (not local thickness)

# -- Artificial expansion of the network (user, 2026-11-10, docs/task_data_chapter_expansion.md: experimental geometry, fibrils and
#    junctions, lengths, curvature, topology, expansion keeping lengths, curvature and junction distances as far as possible, check of
#    contradictions, no interaction model, resulting phi vs 20 mg/mL); hydrosim/expand.py, scripts/expansion/expansion_network.py --
EXPAND_IMAGES = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_009", "20mg_50nm_350kx_007", "20mg_50nm_350kx_011",
                 "20mg_100nm_80kx_007", "20mg_100nm_80kx_011", "20mg_350nm_80kx_005")   # from the batch: the 7 BSE 20 mg/mL images
                                             # (pixel <= 0.77 nm class and 80kx BSE, as network_statistics_20mg.json)
EXPAND_DETAIL_IMAGE = "20mg_50nm_350kx_011"  # from the user's crops (2026-11-10: ladder and example crop lie in this image): image of the
                                             # expanded crop and of the full weighting scan
EXPAND_STEP_NM = 2.0                         # PROPOSED, bead spacing along the fibrils (as STEP_NM of the generator)
EXPAND_CONTACT_FACTOR = 1.5                  # from recon/report_batch.network_statistics (contact = axes closer than 1.5 d in 3D)
EXPAND_CURV_SCALES_NM = (2.0, 8.0, 32.0)     # PROPOSED, curvature kept on these arc separations (one bond, ~a fibril thickness, ~a mesh)
EXPAND_ANCHOR_MARGIN_NM = 10.0               # PROPOSED, open slab: beads closer than this to a face of field of view x visible depth follow
                                             # the affine map (the network continues outside the reconstructed volume)
EXPAND_LAMBDA_STEP = 0.1                     # PROPOSED, continuation step of the expansion factor (= spacing of the reported grid)
EXPAND_MAX_ITER = 2000                       # PROPOSED, L-BFGS-B iterations per step (013, lambda 1.1: E within 0.2 % of 8000 iterations)
EXPAND_PROCESSES = 12                        # PROPOSED, parallel processes (one network x weighting variant each; 16 cores, the GPU runs
                                             # of diameter_comparison.py need some CPU)
# weighting variants (dimensionless squared residuals, see expand.py); "balanced" is the main result, the others show which
# boundary condition gives way when another one is held; "contacts released" keeps every fibril and drops the topology.
EXPAND_WEIGHTS = {"balanced": {"length": 1.0, "curvature": 1.0, "junction_distance": 1.0, "contact": 100.0},
                  "length+curvature held": {"length": 100.0, "curvature": 100.0, "junction_distance": 1.0, "contact": 100.0},
                  "junction distances held": {"length": 1.0, "curvature": 1.0, "junction_distance": 100.0, "contact": 100.0},
                  "only junctions held": {"length": 0.01, "curvature": 0.01, "junction_distance": 0.01, "contact": 100.0},
                  "contacts released": {"length": 1.0, "curvature": 1.0, "junction_distance": 0.0, "contact": 0.0}}   # PROPOSED
EXPAND_FIGURE_VARIANT = "only junctions held"   # user, 2026-11-10 ("aufgebläht, sodass nur die Verknüpfungspunkte erhalten bleiben"):
                                                # reading = only the contacts are held, lengths / curvature / distances follow
EXPAND_PHI_TARGET = PHI_WET                  # decided by user, 2026-11-10 ("Vergleich mit der erwarteten Porosität bei 20 mg/mL"): 1.48 %
EXPAND_CUBE_STATE = CUBE_STATE               # PROPOSED: the periodic SEM cube (phi 0.12, d 9 nm) as the 3D stand-in of the experimental
                                             # network for the diffusion through the expanded gel
EXPAND_CUBE_PHI = (0.12, 0.06, 0.0429, 0.03, PHI_WET)   # PROPOSED, expanded states: start, half, phi* of the chapter network (d 10),
                                             # diffusion match of d 9 (2.5-3 %), 20 mg/mL; lambda = (phi_cube / phi)^(1/3)
EXPAND_CUBE_VARIANTS = ("balanced", "contacts released")   # PROPOSED, expanded cubes used for diffusion: the two limits found in the
                                             # consistency check (topology kept with stretched fibrils / fibrils kept with the contacts given up)
# expansion along z only (user, 2026-11-11: "eine Version, in der nur z aufgebläht wird ... Länge zwischen den Kreuzungen und Kurvigkeit
# [aus dem SEM-Bild] sollen erhalten bleiben"; "eher Kontakterhalt als Längenerhalt"): x, y fixed, contacts kept, bonds follow the
# affine z map as far as the contacts allow (hydrosim/expand.expand_z, no model weights); scripts/expansion/expansion_z.py
EXPAND_Z_PHI_TARGET = PHI_WET                # decided by user, 2026-11-10 (expected volume fraction at 20 mg/mL, 1.48 %)
EXPAND_Z_CUBE_PHI = (0.06, 0.0429, 0.03, PHI_WET)   # PROPOSED, z-expanded SEM cubes for the diffusion (as EXPAND_CUBE_PHI without the start)
EXPAND_Z_GRID_N = 12                         # PROPOSED, lambda_z values reported per network between 1 and the 20 mg/mL value

# -- Crops of the data chapter (user, 2026-11-10: hand-drawn fibril / one crossing ("Ladder") / crop with ~10 crossings ("Example") / the
#    same crop expanded, each as measured SEM, simulated SEM and 3D model, "möglichst quadratisch"); scripts/analysis/data_chapter_crops.py.
#    The crops are pixel-identical copies of the originals (template matching, NCC = 1); their position is found by the script. --
DATA_CHAPTER_CROPS = {"demo": RECON_CROP_DIR / "20mg_50nm_500kx_013-2.tif",               # decided by user, 2026-11-10 ("DemonstrationsAusschnitt")
                      "ladder": SEM_DATA_ROOT / "20mg_50nm_350kx_011_Ladder.tif",         # decided by user, 2026-11-10 ("Ausschnitt Ladder")
                      "example": SEM_DATA_ROOT / "20mg_50nm_350kx_011_Excample.tif"}      # decided by user, 2026-11-10 ("Ausschnitt Example")
DATA_CHAPTER_IMAGE = EXPAND_DETAIL_IMAGE     # original of the ladder and example crops (batch reconstruction of this image)

# -- Dummy cube: an apartment of rooms connected by doors instead of fibrils (user, 2026-10-28: "Zimmergrößen von 3 - 17 m^2,
#    Zimmerhöhe 2.60 m, Partikelgrößen 1 cm 50 cm 80 cm 1 m, geometrische Porenverteilung und Meshsize, Dummy-Simulation mit frei
#    gewählten Diffusionskonstanten, Schrittweite ca. 10 cm, D/D0 vergleichen"); hydrosim/apartment.py, lengths in cm --
APT_ROOM_AREA_M2 = (3.0, 17.0)               # decided by user, 2026-10-28 (clear floor area of a room)
APT_ROOM_HEIGHT_CM = 260.0                   # decided by user, 2026-10-28
APT_PARTICLES_CM = (1.0, 50.0, 80.0, 100.0)  # decided by user, 2026-10-28 (diameters)
APT_STEP_CM = 10.0                           # decided by user, 2026-10-28 ("Schrittweite ca. 10 cm"), read as rms step per axis of the BD
APT_STEP_CHECK_CM = (5.0, 2.5)               # PROPOSED, smaller steps for 1 / 80 cm: does D/D0 depend on the step (80 cm door gap 3 cm)?
APT_D0_CM2_S = {1.0: 1000.0, 50.0: 20.0, 80.0: 12.5, 100.0: 10.0}   # decided by user, 2026-10-28 ("frei gewählt"): values PROPOSED,
                                             # ~ 1 / d; set only the time axis, D/D0 of the steric BD does not depend on D0
APT_W_CM = 1200.0                            # PROPOSED, periodic floor 12 m x 12 m (~15-20 rooms)
APT_GRID_CM = 2.0                            # PROPOSED, voxel of the distance field (BD, throat); 3D local thickness on 2 x this
APT_WALL_CM = 12.0                           # PROPOSED (interior wall ~11.5 cm, DIN 4172 brick), multiple of 2 x APT_GRID_CM
APT_SLAB_CM = 20.0                           # PROPOSED, floor / ceiling slab
APT_SIDE_MIN_CM = 150.0                      # PROPOSED, smallest clear room side
APT_DOOR_CM = (86.0, 200.0)                  # PROPOSED, clear door width and height (common interior door ~0.81-0.86 x 1.98-2.01 m)
APT_DOOR_MARGIN_CM = 16.0                    # PROPOSED, smallest wall piece beside a door
APT_P_STOP = 0.75                            # PROPOSED (0.5 gave 13 of 21 rooms below 5 m^2), probability that a cell <= the largest room area stops splitting
APT_P_EXTRA_DOOR = 0.3                       # PROPOSED, probability of a door in a further shared wall (beyond tree + torus winding)
APT_SEED = 5                                 # PROPOSED
APT_BD_STEPS = 3_000_000                     # PROPOSED, BD steps at APT_STEP_CM (free rms 300 m), scaled with (APT_STEP_CM / step)^2
APT_BD_PARTICLES = 8192                      # PROPOSED
APT_CUT_Z_CM = (100.0, 230.0)                # PROPOSED, HyPoPy floor-plan cuts: through the doors and above them
CUBE_BD_DIAMETERS_NM = (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40)   # PROPOSED (as sem_fit)
CUBE_BD_STEPS = 1_500_000                    # PROPOSED (as sem_fit)
CUBE_BD_PARTICLES = 32768                    # PROPOSED

# ── HyPoPy thresholds by the user's rule (2026-10-12) ──
# restrictive: through pores, no fibril within the visible layer; loose: only the first fibril layer is solid.
# Each threshold maximises the IoU of HyPoPy's mask with the rule mask (segmentation.py); the rule mask is drawn
# from the fibril axes (true ones for synthetic images, reconstructed ones for both measured and synthetic).
THRESH_THROUGH_DEPTH_NM = SEM_VISIBLE_DEPTH_NM   # decided by user, 2026-10-12/13 (the visible layer; 105 nm since 2026-10-15)
THRESH_LAYERS = 3                            # decided by user, 2026-10-13 ("ca 3 Faserschichten")
THRESH_FIRST_LAYER_DEPTH_NM = THRESH_THROUGH_DEPTH_NM / THRESH_LAYERS   # PROPOSED reading: first of the 3 layers = top 20 nm
# Reconstructed axes (measured and synthetic images) carry the depth scale of the reconstruction, which depends on the
# image model (user, 2026-10-13); for them the rule depths are fractions of the reconstructed visible depth:
# restrictive = every visible fibril, loose = the top 1 / THRESH_LAYERS of the visible depth. PROPOSED.
THRESH_FIRST_LAYER_SENSITIVITY_NM = (9.0, 18.0, 27.0, 36.0)   # PROPOSED, check of that reading (1-4 thicknesses)
# Second form of the rule, derived from the thresholds the user set by eye (2026-10-13; simulated image 26 863 / 6 786,
# image 013: 32 573 / 7 888 counts, loose / restrictive): restrictive = no visible fibril including its blur within
# THRESH_STRICT_RADIUS_NM of the axis (pore fraction then as the user's: 0.21 vs 0.20 and 0.16 vs 0.17); loose = only the
# fibrils in the top THRESH_LOOSE_DEPTH_FRACTION of the visible depth are solid, radius THRESH_LOOSE_RADIUS_NM (IoU 0.76 / 0.85).
THRESH_USER_THRESHOLDS = {"synthetic_block_phi0.115": (26863, 6786), "20mg_50nm_500kx_013": (32573, 7888)}   # decided by user, 2026-10-13
THRESH_STRICT_RADIUS_NM = 8.0                # PROPOSED (best IoU with the user's masks; ~ half the apparent width 15-16 nm)
THRESH_LOOSE_RADIUS_NM = 6.0                 # PROPOSED (best IoU with the user's masks)
THRESH_LOOSE_DEPTH_FRACTION = 0.45           # PROPOSED (best 0.4-0.5 of the visible depth)

# ── Calibration of the generator against the reconstruction statistics (user, 2026-10-12: volume fraction as the
# dry measured sample, contact rules may change). Every point: network -> synthetic SEM -> same reconstruction. ──
CUBE_CAL_OUT = OUTPUT_ROOT / "cube_calibration"
CUBE_CAL_BOX_NM = (900.0, 600.0, 300.0)      # PROPOSED, block of the synthetic SEM: covers the field of view of 013
                                             # (829 x 553 nm) without repetition (300 nm cube: scatter between seeds > effects)
CUBE_CAL_TARGETS = ("rho_L_core", "segment_length_median_nm", "node_degree_mean", "contacts_per_um_fibre",
                    "ends_connected_fraction", "x_touching_fraction", "fibril_length_median_nm", "Lp3d_nm",
                    "Lp2d_nm")      # PROPOSED, equal weights, z = (sim - mean) / sd over the 7 BSE 20 mg images
# (phi, adhesion gap nm, Lp nm, contour length nm); PROPOSED, extended step by step
# first round in the 300 nm cube (tiled 3 x 2 in the image), kept for the record; second round in CUBE_CAL_BOX_NM
CUBE_CAL_POINTS_CUBE300 = [(0.108, 0.0, 300.0, 600.0), (0.108, 5.0, 300.0, 600.0), (0.108, 10.0, 300.0, 600.0),
                          (0.108, 0.0, 1000.0, 600.0), (0.100, 0.0, 1000.0, 600.0)]
# second round in CUBE_CAL_BOX_NM at visible depth 85 nm (results in CUBE_CAL_OUT/block_D85)
CUBE_CAL_POINTS_D85 = [(0.104, 0.0, 300.0, 600.0), (0.104, 0.0, 600.0, 600.0), (0.104, 0.0, 1000.0, 600.0)]
# third round at the visible depth of the user (60 nm, 2026-10-13), Lp decided: volume fraction only (results in block_D60)
CUBE_CAL_POINTS_D60 = [(0.100, 0.0, 450.0, 600.0), (0.120, 0.0, 450.0, 600.0), (0.115, 0.0, 450.0, 600.0)]
# fourth round at 105 nm (user 2026-10-16: cube results again with the new visible depth); PROPOSED: two bracketing
# points, then the core density interpolated to the measured one
CUBE_CAL_POINTS = [(0.080, 0.0, 450.0, 600.0), (0.100, 0.0, 450.0, 600.0), (0.120, 0.0, 450.0, 600.0),
                   (0.080, 0.0, 450.0, 600.0, 22), (0.100, 0.0, 450.0, 600.0, 22),   # core density falls with phi at 105 nm
                   (0.140, 0.0, 450.0, 600.0), (0.120, 0.0, 450.0, 600.0, 22)]       # (1324 / 1119 / 1023 at 0.08 / 0.10 / 0.12), the
                                             # score improves (1.61 / 1.33 / 1.03): 0.14 and a second seed at 0.12 to bracket it


def stokes_einstein_nm2_per_s(diameter_nm: float) -> float:
    """D0 = k_B T / (6 pi eta r) in nm^2/s."""
    if diameter_nm <= 0:
        raise ValueError(f"particle diameter must be > 0, got {diameter_nm}")
    r_m = 0.5 * diameter_nm * 1e-9
    return BOLTZMANN_J_PER_K * TEMPERATURE_K / (6.0 * np.pi * VISCOSITY_PA_S * r_m) * 1e18


# ══ Additions 2026-11-20 (appended; the scientific prefix above is unchanged, tests/fixtures/workflow_additions.json) ══

# -- Detail evaluation of SEM images (user, 2026-11-20, docs/task_sem_resolution_diffusion.md): image 1 (Example crop) as a 3D picture,
#    image 2 (Ladder crop) zoomed so that the fibrils lying on top of each other are seen, and the accuracy of the algorithm over a series
#    of magnifications of the same site, overlaid in one frame; scripts/analysis/sem_crops_resolution.py --
SEM_DETAIL_OUT = OUTPUT_ROOT / "sem_detail"   # PROPOSED (results folder of both 2026-11-20 scripts' image part)
SEM_DETAIL_EXAMPLE = DATA_CHAPTER_CROPS["example"]   # decided by user, 2026-11-20 (image 1: "Aus dieser Bild 1 soll ein 3D-Bild erstellt werden")
SEM_DETAIL_LADDER = DATA_CHAPTER_CROPS["ladder"]     # decided by user, 2026-11-20 (image 2: "so hineingezoomt ..., dass man sieht, wie die
                                             # Fasern übereinander liegen")
SEM_DETAIL_ZOOM_HALF_NM = 22.0               # PROPOSED, half side of the 3D box around one crossing of the Ladder crop (~2.5 fibril diameters)
SEM_DETAIL_ZOOM_ELEV_DEG = 6.0               # PROPOSED, elevation of the zoom view (nearly from the side: depth difference = vertical gap)
SEM_DETAIL_3D_VIEWS = ((40.0, 20.0), (90.0, 0.0), (6.0, 20.0))   # PROPOSED, (elevation, azimuth) deg of the 3D picture: oblique, top, side
RES_SERIES = ("20mg_50nm_500kx_013", "20mg_50nm_350kx_011", "20mg_50nm_50kx_019", "20mg_50nm_20kx_017")   # decided by user, 2026-11-20
                                             # ("Serie an der 013-Stelle", finest first: 0.54 / 0.77 / 5.40 / 13.49 nm per px, all BSE, same stage
                                             # position). Replaces the first list (350kx_008, 150nm_80kx_004: SE images ~0.8 mm away, no overlap)
RES_HIGHPASS_NM = 150.0                      # PROPOSED, Gaussian background removed before the cross-correlation (registration.locate)
RES_TEMPLATE_FRACTION = 0.6                  # PROPOSED, central part of the finer image used as template (probe 2026-11-20: NCC 0.79 for 013 in 019)
RES_SCALE_SEARCH = (-0.03, -0.025, -0.02, -0.015, -0.01, -0.005, 0.0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03)   # PROPOSED, relative
                                             # corrections of the magnification calibration searched per pair
RES_MIN_DISTINCTNESS = 1.5                   # PROPOSED, peak NCC / best rival NCC below which a pair counts as not registered (no overlay)
RES_MARGIN_NM = 20.0                         # PROPOSED, comparison window = field of view of the finest image minus this margin
RES_LINE_STEP_NM = 0.5                       # PROPOSED, resampling of the centre lines for the distance comparison
RES_TOLERANCES_NM = (1.0, 2.0, 3.0, 4.5, 6.0, 9.0, 13.5, 18.0, 27.0)   # PROPOSED, distance tolerances of the line comparison (4.5 = DETECT_TOL_NM)
RES_MASK_H_NM = 1.0                          # PROPOSED, grid of the projected pore mask of a reconstruction (HyPoPy on it)
RES_RECON_OUT = SEM_DETAIL_OUT / "reconstructions"   # PROPOSED: series images without a batch reconstruction are reconstructed here with
                                             # recon/pipeline.run_image (the batch method); RECON_BATCH_OUT/<image> is read where it exists

# -- Diffusion through the reconstructed network of image 013 (user, 2026-11-20): native state with 5 and 10 nm particles (mesh size from
#    the Amsden fit vs the HyPoPy pore size), then the network expanded step by step at a fixed fibril diameter of 10 nm until 35 and 50 nm
#    particles diffuse with D/D0 0.13 and 0.07, HyPoPy again, anomalous exponent from tracks at 60 fps with 60 nm localisation error;
#    scripts/diffusion/sem013_expanded_diffusion.py --
D13_IMAGE = "20mg_50nm_500kx_013"            # decided by user, 2026-11-20 (image 4)
D13_FIBRIL_D_NM = 10.0                       # decided by user, 2026-11-20 ("bei gleichbleibender fibrillenstärke von 10 nm durchmesser"); read as
                                             # the diameter of every state incl. the native one (the reconstruction's depth scale keeps 9 nm)
D13_VARIANT = "balanced"                     # decided by user, 2026-11-20 ("Isotrop 'balanced'", EXPAND_WEIGHTS; cache of expansion_network.py)
D13_WINDOW_NM = 300.0                        # PROPOSED, xy side of the window in the expanded state (material window D13_WINDOW_NM / lambda around
                                             # the slab centre, so that the box stays computable up to lambda 5) x the full slab depth (x lambda);
                                             # periodic box = its 8 mirror images (hydrosim/slab.py), 2 x window in every axis
D13_NATIVE_PARTICLES_NM = (5.0, 10.0)        # decided by user, 2026-11-20
D13_TARGETS = {35.0: 0.13, 50.0: 0.07}       # decided by user, 2026-11-20 (D/D0 of the 35 and 50 nm particles, "so gut wie möglich")
D13_MATCH_QUANTITY = "spt_plain"             # decided by user, 2026-11-20 ("SPT artig jedoch ohne motion blur und lok fehler in der auswertung"):
                                             # tracks at D13_FPS without exposure blur or localisation noise, the user's perform_msd_analysis
                                             # (power law, D = A / 4), D / D0 averaged over the SPT_SIM_GROUPS 'files'
D13_LOC_ERROR_NM = 60.0                      # decided by user, 2026-11-20 (anomalous exponent from the same tracks + 60 nm noise, same evaluation)
D13_FPS = 60.0                               # decided by user, 2026-11-20 (= SPT_FPS)
D13_FINAL_PARTICLES_NM = (5.0, 10.0, 35.0, 50.0)   # PROPOSED, particles of the matched network (Amsden fit over all four sizes)
D13_BISECT_RANGE = (1.0, 5.0)                # decided by user, 2026-11-20 ("das aufblasen mache mit einem Bisektionsverfahren zwischen 1 und 5")
D13_BISECT_TOL = 0.1                         # decided by user, 2026-11-20 ("faktor lambda +- 0.05 ist ausreichend"): bisection stops when the
                                             # bracket of lambda is at most 0.1 wide
D13_CUT_STEP_NM = SIM_CUBE_CUT_STEP_NM       # PROPOSED, HyPoPy cross-sections every 60 nm inside the original (unmirrored) octant
D13_SEED = 81                                # PROPOSED
D13_OUT = OUTPUT_ROOT / "sem013_diffusion"   # PROPOSED

# ══ Additions 2026-11-24 (appended; tests/fixtures/workflow_additions.json) ══

# -- Simplification of the rod renderer and refit with additional rods (user plan of 2026-11-24 with the "Programmierauftrag",
#    docs/task_rod_renderer_simplification.md; user: "wende nur auf dem sem013 an"): phases A-C on image 013, phase D (further images)
#    not run; obsolete/scripts/reconstruction/rod_renderer_simplification.py, recon/rod_models.py, recon/rod_protocol.py, recon/rod_compare.py; entries
#    used only there removed 2026-12-10 (obsolete/config_entfernt_2026-12-10.md) --
ROD_OUT = OUTPUT_ROOT / "rod_renderer_013_image"   # PROPOSED (runs/<name>/, compare/<a>__vs__<b>/, B1_profile/); the crop runs of
                                             # 2026-11-24 stay in OUTPUT_ROOT/rod_renderer_013 (superseded)
ROD_DEVICE = "cuda"                          # decided by user, 2026-11-25 ("außerdem soll auf dem GPU gerechnet werden")

# ══ Additions 2026-12-02 (appended; tests/fixtures/workflow_additions.json) ══

# -- Whole-image renderer with occlusion (user, 2026-12-02: "Die Helligkeit der Fasern kann sich über Z nicht addieren ... immer nur
#    die oberste Faser darf ihr komplettes Profil zeigen ... abbrechen lassen bei +- 9 nm ... s bleibt einheitenlos zwischen 0 und 1";
#    "nehmen wir die Okklusion mit rein und simuliere nun das gesamte Bild"): recon/occlusion_full.py,
#    obsolete/scripts/reconstruction/occlusion_reconstruction.py, scripts/grafiken_methoden/glocken_renderer.py --
OCC_ALPHA_ONSET = 2.0 / 3.0                  # decided by user, 2026-12-02 ("bei 2/3 Imax soll es anfangen transparent zu werden"): the opacity
                                             # alpha starts to fall where the brightness of the rod has fallen to this fraction of its own
                                             # peak s I_max (earlier the same day: 1/2; trial 1/3)
OCC_ALPHA_RAMP_NM = 3.0                      # decided by user, 2026-12-02 ("innerhalb von 3 nm"; before: 2 nm): alpha 1 -> 0 linearly;
                                             # replaces the hard cut at 9 nm of the alpha model (2026-12-02)
# core opacity: alpha = 1 up to the onset (decided by user, 2026-12-02: "Limit muss voll verdeckt bleiben"; no alpha_max < 1)
OCC_Z_MAP = {"a_nm": 0.0, "lam_nm": 15.355}  # depth z = a - lam ln s (nm, larger = deeper). Rule decided by user, 2026-12-02: the
                                             # characteristic brightness step at fibril crossings is a depth step of 2 r_f = 10 nm (r_f = 5
                                             # nm); lam = 10 nm / q*, q* = 0.651 = the second peak of q = ln(s_up/s_low) at 155 X crossings
                                             # (bootstrap 95 %: lam 14.6-16.3 nm), obsolete/methoden_exploration/stufen_kreuzungen.py.
                                             # PROPOSED: the choice of that peak (the first, q = 0.16, would be 2.5 nm) and a = 0 (s = 1 on
                                             # top; the steps fix only differences). Replaces 6.0 - 17.0 ln s (fit to V1, user: "so möchte
                                             # ich das aber nicht")
OCC_JOIN_GAP_NM = 15.0                       # decided by user, 2026-12-02 ("Die Lücken bei Kreuzungen sollen gestopft werden. Eigentlich ...
                                             # 10 Nanometer ... dann machen wir daraus 15 Nanometer"; before: 12 nm): rods whose ends are at
                                             # most this far apart are joined (gap bridged by a straight segment), also across crossings
OCC_JOIN_ANGLE_DEG = 45.0                    # decided by user, 2026-12-02 ("lass ein großzügiges Verbinden zu, auch bis zu 45 Grad Winkel, es
                                             # ist ein Konus in der z-Ebene"; before: 15 deg): largest angle between the two fibre directions
                                             # and between each of them and the bridge
OCC_JOIN_TANGENT_NM = 5.0                    # PROPOSED: end direction = chord over the last 5 nm of a rod
OCC_SHIFT_MAX_NM = 3.0                       # decided by user, 2026-12-02 ("in X und Y Richtung maximal 3 Nanometer Verschiebungen"; before the
                                             # same day 7 nm per knot, which built kinks): largest |dx| and |dy| of a rod in the XY fit
OCC_SHIFT_MODE = "translate"                 # decided by user, 2026-12-02 ("Es sollen keine Knicke gebaut werden"): every rod is moved as a
                                             # whole by (dx, dy) ("normal" = shift per knot along the line normal, the run before)
OCC_KNOT_SPACING_NM = 4.0                    # decided by user, 2026-12-02 ("Stützstellen würde ich alle 4 nm machen"): knots of s and of the
                                             # lateral shift every 4 nm along a rod (n = max(2, round(L / 4) + 1)), --join-xy runs
OCC_BG_MODE = "nonneg"                       # decided by user, 2026-12-02 ("Hintergrund mindestens 0"; before the same day: "zero", which
                                             # gave chi2/pixel 7.42 against 4.23): fitted smooth background >= 0 (softplus of the nodes)
# -- All 20 mg/mL CPT images (user, 2026-12-02: "könntest du im Anschluss alle Bilder rendern ... gib mir sowohl das dreidimensionale
#    volumetrische Fibrillnetz aus als auch die Ergebnisse von der Porengröße mit HyPoPy gemessen"): scripts/reconstruction/occlusion_batch.py
OCC_BATCH_DIR = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\Quantitative Auswertung\CPT")   # from user, 2026-12-02; read-only
OCC_BATCH_PREFIX = "20mg_"                   # decided by user, 2026-10-13 (only 20 mg/mL; 42 mg/mL "uninteressant")
OCC_BATCH_EXCLUDE = ("_Excample", "_Ladder") # PROPOSED: derived copies of 20mg_50nm_350kx_011 in the same folder
OCC_BATCH_FIELD_NM = (829.0, 553.0)          # PROPOSED: central field of every image, the size of image 013 (same physical field)
OCC_BATCH_IMAX_AVG_NM = 10.0                 # PROPOSED: I_max of an image = largest mean over this length of the smoothed image along the
                                             # centre lines (as the 10 nm sections that gave OCC_I_MAX for 013)
OCC_BATCH_Z_CUTS = (0.25, 0.5, 0.75)         # PROPOSED: HyPoPy z cuts at these fractions of the slab depth
OCC_TUBE_RADIUS_NM = 5.0                     # decided by user, 2026-11-25 ("r_f = 5 nm"), 2026-12-02 (10 nm fibril, 1.3 nm Pt coating)
OCC_PROFILE = "glocke"                       # decided by user, 2026-12-10 ("mit dem neuen Glockenrenderer ... V3 soll aber als standard
                                             # sein"): alpha profile with OCC_GLOCKE_*; before: "alpha" (PROPOSED). Intensity function of the occlusion renderer, "alpha" (sigma(s), cut opacity) or "v1"
                                             # (user, 2026-12-03: "die Intensitätsfunktion des Renderers an V1 angleichen ... schmaler");
                                             # occlusion_batch.py --profile v1 compares, the default stays until the user decides
OCC_V1_SIGMA_NM = 4.2224                     # from RECON_OUT/crop_1.json (sigma0 of the stäbchen renderer, iteration 1 = HTML page 01; k ~ 0)
# -- bell of V3 (alpha profile) fitted to the bell of V1 (user, 2026-12-10: "eine Fibrille verschiedener z Lagen von min bis max simulieren
#    und mit V1 das resultierende Gausprofil damit dann V3 angleichen ... Die Formel soll sich nicht verändern, aber die Parameter";
#    scripts/grafiken_methoden/glocke_v1_angleichen.py, occlusion_full.fit_alpha_profile) --
GLOCKE_V1_CROP = "crop_1.json"               # from RECON_OUT: V1 renderer (A0, sigma0, k, law "lin", D = 33 nm), the same for all crops
GLOCKE_V1_N_Z = 200                          # PROPOSED: depths of the fitted fibril, evenly from the shallowest to the deepest V1 knot (RECON_OUT)
GLOCKE_V1_N_CURVES = 44                      # as glocken_renderer.N_CURVES (set by user, 2026-12-01): bells drawn per panel
GLOCKE_V1_D_MAX_NM = 15.0                    # PROPOSED: bells compared over |d| <= 15 nm (V1 reach 3.5 sigma = 14.8 nm)
GLOCKE_V1_D_STEP_NM = 0.05                   # PROPOSED
GLOCKE_V1_BACKGROUNDS = (0.0, 7421.0)        # PROPOSED: bells over black and over the median background of V3 on image 013 (bg_p50 of
                                             # OCC_OUT/batch/20mg_50nm_500kx_013/summary.json); the second fixes the transparency
GLOCKE_V1_FIT_BACKGROUND = 7421.0            # decided by user, 2026-12-10 ("ohne die Alpha-Rampe ... mit einem Background"): the Gaussian of V3 is
                                             # fitted without opacity over this background (value PROPOSED: V3 median background of 013)
GLOCKE_V1_ALPHA_FULL_NM = 8.0                # decided by user, 2026-12-10 ("Alpha ... nachträglich wieder eingesetzt ... bei plus minus 8 nm und
GLOCKE_V1_ALPHA_ZERO_NM = 10.0               # bis 10 nm von 1 auf 0 abfallen"): alpha = 1 for |d| <= 8 nm, linear to 0 at 10 nm
OCC_GLOCKE_SIGMA_LAW = {"sigma0": OCC_V1_SIGMA_NM, "k": 0.0, "g": 1.0}   # from glocke_v1_angleichen.py (2026-12-10): Gaussian of V3 fitted
                                             # to V1 without the ramp over GLOCKE_V1_FIT_BACKGROUND -> sigma = V1 sigma, k = 0 (g irrelevant)
OCC_GLOCKE_ONSET = float(np.exp(-0.5 * (GLOCKE_V1_ALPHA_FULL_NM / OCC_V1_SIGMA_NM) ** 2))   # = 0.1662: alpha starts at 8 nm (user)
OCC_GLOCKE_RAMP_NM = GLOCKE_V1_ALPHA_ZERO_NM - GLOCKE_V1_ALPHA_FULL_NM                      # = 2 nm: alpha 0 from 10 nm (user)
                                             # the three OCC_GLOCKE_* are used with occlusion_batch.py --profile glocke; OCC_PROFILE,
                                             # OCC_SIGMA_LAW, OCC_ALPHA_ONSET, OCC_ALPHA_RAMP_NM stay until the user decides
# -- occlusion renderer, further parameters (2026-12-02/03; the cube-view entries CUBEVIEW_* were removed 2026-12-10,
#    obsolete/config_entfernt_2026-12-10.md) --
OCC_BG_SPACING_NM = 50.0                     # PROPOSED: node spacing of the smooth background B (as gauss_linear_recon, 2026-11-25)
OCC_I_MAX = 56841.0                          # PROPOSED, not approved: largest axis peak of image 013 (counts; scan of the 10 nm sections
                                             # along all automatic centre lines, obsolete/methoden_exploration/native_z_verteilung.py)
OCC_SIGMA_LAW = {"sigma0": 3.9567, "k": 4.4313, "g": 1.3944}   # PROPOSED, not approved: sigma(s) = sigma0 + k s^g (nm), relative
                                             # least-squares fit to the 400 section profiles in the alpha model (onset 2/3, ramp 3 nm) with a
                                             # free background per profile (glocken_renderer.fit_sigma_law, 2026-12-02; onset 1/2 + 2 nm gave
                                             # 3.9785, 4.7410, 1.6748; the cut model 4.4152, 4.1337, 1.4338)
OCC_BETAS = (30.0, 100.0, 300.0, 1000.0)     # PROPOSED: sharpness of the soft occlusion during the fit (1/s), increased step by step;
                                             # results are rendered and reported with hard occlusion
OCC_MAX_ITER = 300                           # PROPOSED: L-BFGS iterations per beta step
OCC_SAMPLE_NM = 0.25                         # PROPOSED: resampling of the centre lines (as gauss_linear_recon, 2026-11-25)
OCC_OUT = ROD_OUT / "occlusion_recon"        # PROPOSED

# -- Dissertation figures "Grafiken_Data" (user, 2026-12-07: SEM preparation, reconstructed network, length scales, swelling;
#    scripts/grafiken_data). Plots PDF, microscopy PNG 600 dpi, every data table also as CSV and PDF.
GD_OUT = Path(r"E:\PhD Data Analysis\SPT 2025 II\Visualizations\PhD Dis Bilder"
              r"\Experiments and Results - Data\Grafiken_Data")   # decided by user, 2026-12-07
GD_HYPOPY_RUN = REFERENCE_RUN                # from HyPoPy batch_figure.DISSERTATION_RUN (Abb41 of the dissertation, same run)
GD_SEM_SOURCE = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\Quantitative Auswertung")   # from HyPoPy manual_thresholds.DEFAULT_SOURCE
                                             # (source of GD_HYPOPY_RUN, read-only); CPT files not there are read from SEM_DATA_ROOT
GD_LYO_IMAGE = r"Lyo\20mg_50nm_inj_1500x_001.tif"    # PROPOSED: Lyo overview of the 20mg_50nm gel, QC "ok" in GD_HYPOPY_RUN
GD_CPD_IMAGE = r"CPT\20mg_50nm_350kx_007.tif"        # PROPOSED: CPD image of the same gel (20mg_50nm), 0.77 nm/px, 1.2 µm field. Until
                                                     # 2026-12-10 20mg_50nm_80kx_001 (3.37 nm/px, 5.2 µm field), left out by GD_MAX_PIXEL_NM
GD_CPD_ZOOM_IMAGE = r"CPT\20mg_50nm_500kx_013.tif"   # PROPOSED: CPD detail (single fibrils), 0.54 nm/px, the reconstruction reference image.
                                                     # Until 2026-12-10 350kx_011 (now in panel B's place the 350kx_007 image of that series)
GD_OVERLAY_IMAGE = r"CPT\20mg_50nm_350kx_011.tif"    # PROPOSED: image with the detected pores (HyPoPy reference image of the thresholds)
GD_EXPECTED_RATIO_42_20 = (0.58, 0.69)       # decided by user, 2026-12-07 (expected pore-size factor 42 vs 20 mg/mL; = (42/20)^-0.73 ..
                                             # (42/20)^-0.5)
GD_PORE_GRID_NM = 2.0                        # PROPOSED: pore network (SNOW) on the 2 nm grid, as the 3D cavity of sem013_expanded_diffusion
GD_RECON_CROP_NM = (284.0, 200.0)            # PROPOSED: xy section of the 013 reconstruction shown in 3D (ratio 1.42)
# answers of the user, 2026-12-08 (open questions of the 2026-12-07 report)
GD_RECON_CACHE = OUTPUT_ROOT / "grafiken_data_rekonstruktionen"   # PROPOSED: <image>/lam<lambda>/ of the images other than D13_IMAGE
                                             # (D13_IMAGE stays in D13_OUT)
GD_RECON_LAMBDAS = (1.0, 1.3)                # decided by user, 2026-12-08 ("einmal das netzwerk nativ und einmal mit 30% vergrößerung"):
                                             # isotropic expansion of sem013_expanded_diffusion (D13_VARIANT, fibril diameter D13_FIBRIL_D_NM kept)
GD_REK1_VIEW_FILE = GD_OUT / "02_Rekonstruktion_3D" / "abb_rek1_ansicht.json"   # PROPOSED: perspective of the 3D view of abb_rek1,
                                             # saved by the user on the page of ansicht_rek1_html.py (user, 2026-12-08: "dass ich eine
                                             # Perspektive abspeichere, aus der die perfekte Grafik gerendert wird"); absent -> GD_RECON_CROP_NM
                                             # in the image centre, elevation 35 deg, azimuth 20 deg
GD_FRAP_PROBE_D_NM = 17.0                    # decided by user, 2026-12-08 ("Durchmesser 17 nm"; FITC-dextran 150 kDa)
GD_FRAP_CONC_MG_ML = 25                      # decided by user, 2026-12-10 ("FRAP 25 mg", as the Abb27 caption); FRAP/measurements.csv
                                             # of Hydrogel-Data-Analysis lists gel_concentration_mg_ml 20 for every gel measurement
GD_PT_COATING_NM = 1.3                       # decided by user, 2026-12-10 ("PT 1.3 nm"; Methods 1.3 nm, Abb42 note 1.2 nm): Pt layer on the
                                             # CPD fibrils (tab_sem_artefakte)
GD_AMSDEN_RF_NM = 5.0                        # decided by user, 2026-12-09 ("der Amsden Fit bei den nativen Daten bei xi = 22 nm da r_f 5 nm
                                             # ist"); before (2026-12-08) 10 nm. Fibril radius of the Amsden fits of the figures
GD_RECON_IMAGES_42 = ("42mg_50nm_100kx_001", "42mg_50nm_100kx_007", "42mg_50nm_200kx_003", "42mg_50nm_200kx_006",
                      "42mg_100nm_200kx_006")
                                             # decided by user, 2026-12-08 ("Dagegen brauchen wir auch die 40 Milligramm pro Milliliter
                                             # Hydrogel ausgewertet", for the 3D column of Abb41; overrides "42 mg/mL uninteressant" of
                                             # 2026-10-13 for this figure): every 42mg_*.tif of OCC_BATCH_DIR, all in Rekonstruktion_Batch
                                             # (RECON_BATCH_OUT); only the native state (lambda 1, no diffusion), GD_RECON_CACHE/<image>/
                                             # Also lambda 1.3 (user, 2026-12-08: mesh size and cavity "nativen Zustand und ... im
                                             # 30%igen ... auch für die 42 Milligramm/mL"): rechne_rekonstruktionen.py, no diffusion
GD_LONG_T_SIM_S = 0.25                       # decided by user, 2026-12-22 ("Expansion und BD starten aber nur bis 0.25 s rechnen und mit 2000
                                             # Tracern"); before 0.4 s, decided by user, 2026-12-18 ("Außerdem soll die Simulation lang genug gehen mit 0.4 s soll
                                             # es optimiert werden"): simulated time of every tracer of the long BD (netzwerke_diffusion.py);
                                             # before 0.3 s (user, 2026-12-09: "Simmuliere für mindestens 2 sec für jeden Track ansonsten ist
                                             # nicht auszuschließen, dass sie confined sind"; then "erstmal ... für 0.3 sekunden"); the 0.3 s
                                             # runs are archived in lam*/alt_0.3s_perkolation/ of each state
GD_LONG_SIGMA_NM = 0.6                       # proposed 2026-12-09 and accepted by user (question with sigma 0.6 nm, 2048 tracers): BD step
                                             # near walls; 013 native, 30 and 44 nm at equal time: D/D0 0.141 / 0.144 / 0.140 and 0.0076 /
                                             # 0.0082 / 0.0074 for sigma 0.2 / 0.4 / 0.6 (7x faster than 0.2)
GD_LONG_N_TRACERS = 2000                     # decided by user, 2026-12-22 ("mit 2000 Tracern"); before 4864, proposed 2026-12-18, accepted by user, 2026-12-21 ("tracerzahlen können angepasst werden"; 2026-12-18: "mit 0.4 s soll es optimiert werden"):
                                             # 38 SMs x 128 threads of the RTX 3060 Ti; measured 013 lambda 1, 12 nm, 6e6 steps: 24.1 s
                                             # against 23.3 s with 2048 (two processes at once: 44 s each, no gain), so 2.4x the tracers
                                             # at the same runtime. Before 2048 (proposed 2026-12-09 and accepted by user; "fewer do not
                                             # run faster")
GD_SPT_SIZE_DATA = GD_OUT / "15_SPT_Groessenabhaengigkeit" / "abb_spt7_deff_d0_groesse_daten.csv"
                                             # from the SPT chapter workflow (figure 7, read-only; user, 2026-12-09: Amsden xi of the native
                                             # SPT data = 22 nm with r_f 5 nm): rows method "SPT" with in_fit, columns diameter_nm (DLS),
                                             # deff_over_d0, deff_over_d0_err; used for the SPT Amsden fit of the grafiken_data figures
# -- Pixel-size limit of the CPD SEM images (user, 2026-12-10)
GD_MAX_PIXEL_NM = 2.0                        # decided by user, 2026-12-10 ("Es werden keine SEM-Bilder benutzt, die eine MPP von über 2
                                             # Nanometern haben"; "2 nm auch für die anderen"): CPD SEM images with a pixel size above this
                                             # (nm/px) are not used, neither their 2D HyPoPy values nor their 3D reconstruction
                                             # (grafiken_data/_common.cpd_*; NET_IMAGES). Lyo images (100-180 nm/px) are not subject to it
RECON_PIPELINE = "gauss"                     # decided by user, 2026-12-10 ("V3 soll aber als standard sein"): default reconstruction
RECON_PIPELINE_NAMES = {"gauss": "Gauss Simulation", "torch": "Torch Simulation"}   # decided by user, 2026-12-10 ("v1 wird nun 'Torch
                                             # Simmulation' genannt und v3 wird 'Gauss Simmulation' genannt")
NET_IMAGES = ("20mg_50nm_500kx_013", "20mg_50nm_500kx_009", "20mg_50nm_350kx_007", "20mg_50nm_350kx_011", "20mg_100nm_80kx_007",
              "20mg_100nm_80kx_011", "20mg_350nm_80kx_005", "20mg_100nm_80kx_006", "20mg_100nm_80kx_004")
                                             # decided by user, 2026-12-10 ("alle Bilder, die unter 2 Nanometer MPP haben"):
                                             # the 20 mg/mL images with pixel size < GD_MAX_PIXEL_NM (0.54-1.35 nm/px; not 80kx_016 3.4, 50kx_014 5.4)
NET_OUT = OUTPUT_ROOT / "Netzwerke_Torch_Gauss"   # PROPOSED: all results of this task
TORCH_SIM_ARCHIVE = NET_OUT / "Torch_Simulation_V1"   # PROPOSED: frozen copy of V1 (user: "nicht nochmal gerechnet ... nur noch
                                             # zugegriffen"): Ausschnitte/ = RECON_OUT, Bilder/<image>/ = RECON_BATCH_OUT/<image>, manifest.json
GAUSS_SIM_OUT = NET_OUT / "Gauss_Simulation_V3"   # PROPOSED: occlusion_batch.py fits with the bell OCC_GLOCKE_* (default output)
NET_STATE_OUT = NET_OUT / "Zustaende"        # PROPOSED: <pipeline>/<image>/lam<lambda>/ states (HyPoPy 3D) and diffusion runs
NET_RF_VARIANT_NM = 4.0                      # decided by user, 2026-12-12 ("eine Diffusionssimmulatin ... mit den 20 mg Gel nativ und 1.3 für
                                             # r_f = 4 nm"): fibril radius of the variant states (fibril diameter 8 nm in the distance field, phi
                                             # and Brinkman; the standard stays D13_FIBRIL_D_NM = 10 nm). Centre lines and depth (NET_DEPTH_LAW) and
                                             # the expansion graph (RECON_FIBRIL_THICKNESS_NM) are those of the standard Gauss Simulation
NET_RF_VARIANT_LAMBDAS = (1.0, 1.3)          # decided by user, 2026-12-12 ("nativ und 1.3")
NET_RF_VARIANT_OUT = NET_OUT / "Zustaende_rf4nm"   # PROPOSED: <pipeline>/<image>/lam<lambda>/ states and runs of the r_f variant
GD_DIFF_SIM_LABEL = "3D simulation"          # decided by user, 2026-12-13 ("Es wird für die Dissertationsbilder ausschließlich der Gauss
                                             # angewandt / als Bezeichnung wird nur 3D Simmulation angegeben"): name of the Gauss Simulation
                                             # (RECON_PIPELINE) in the dissertation figures (English, as the other Grafiken_Data labels)
GD_DIFF_AMSDEN_LAMBDAS = (1.0, 1.2)          # decided by user, 2026-12-13 ("der Amsden Fit mit Lambda 1 und dem Lambda 1.2 wird gegenüber
                                             # gestellt. beide Lambda beim Amsden in einen Graph"); r_f stays GD_AMSDEN_RF_NM = 5 nm (user,
                                             # 2026-12-13: "Wir bleiben bei r_f = 5 nm")
WUERFEL_L_NM = 500.0                         # decided by user, 2026-12-13 ("einen Würfel von 500 Nanometer mit einem Netz ausfüllen"): edge of
                                             # the periodic cube of worm-like fibrils (hydrosim.wlc, scripts/netzwerke/wuerfel_500nm.py)
WUERFEL_LAMBDAS = (1.0, 1.2)                 # decided by user, 2026-12-13 (question: "λ = 1,2" and "Affin skalieren"): the lambda-1.2 cube is a
                                             # network made with the lambda-1 parameters in a cube of WUERFEL_L_NM / 1.2, expanded x 1.2
WUERFEL_CONTOUR_NM = 1000.0                  # PROPOSED, contour length of each worm-like fibril (the reconstructed pieces, median 37-51 nm,
                                             # are cut by the image and at crossings, so they give no fibril length)
WUERFEL_STEP_NM = 1.0                        # PROPOSED, step of the worm-like chains
WUERFEL_SEED = 71                            # PROPOSED
WUERFEL_OUT = NET_OUT / "Wuerfel_500nm"      # PROPOSED: lam<lambda>/ network.pkl, state.json, lang_d<d>.json
NET_EXAMPLE_FILE = OCC_BATCH_DIR / "20mg_50nm_350kx_011_Excample.tif"   # decided by user, 2026-12-13 ("könntest du in einem html die
                                             # ...\\CPT\\20mg_50nm_350kx_011_Excample.tif mit Gauss 3D konstruieren und 5 verschiedene
                                             # Umsetzungen des Renders erzeugen, wie man es in 2D darstellen kann"); read-only; a 425 x 425 px
                                             # crop of NET_EXAMPLE_PARENT (located by template matching in scripts/netzwerke/beispiel_render_2d.py)
NET_EXAMPLE_PARENT = OCC_BATCH_DIR / "20mg_50nm_350kx_011.tif"   # from the file name of NET_EXAMPLE_FILE; FEI pixel size and the automatic
                                             # centre lines of the batch run belong to it
NET_EXAMPLE_OUT = NET_OUT / "Beispiel_350kx_011"   # PROPOSED: fit, 3D lines, the five 2D renderings and their previews
GD_PORE3D_LAMBDAS = (1.0, 1.2)                # decided by user, 2026-12-13 ("wie groß ist die Durchschnittliche Porengröße bei Lambda =1 und L = 1.2")
HYPOPY_3D_EDM_FACTOR = 8.0                   # decided by user, 2026-12-14 ("EDM-Faktor von 8 in 3D ist richtig"): HyPoPy EDM pore size in 3D = factor x mean distance to the fibril surface; 8 is exact
                                             # for spherical pores (HyPoPy 2D uses 6, exact for circular pores); hydrosim.pores3d
NET_LAMBDAS = (1.0, 1.1, 1.2, 1.3)           # decided by user, 2026-12-10 ("einmal für nativen zustand, dann für L = 1.1 1.2 und 1.3")
NET_PARTICLES_NM = (12.0, 24.0, 35.0, 50.0, 70.0)   # decided by user, 2026-12-11 ("12 24 35 50 und 70 nm"; before, 2026-12-10:
                                                   # 3, 6, 12, 24, 35, 50, 70, 80), run from small to large
NET_STUCK_RATIO = 0.001                      # decided by user, 2026-12-10 ("abbrechen, wenn ein partikel stecken bleibt (deff/D0 = 0.001)"):
                                             # the series of a network and lambda stops at the first particle with D_eff/D0 <= this value
                                             # (or without a periodically percolating pore space, as the retired 0.3 s runs of 2026-12-09)
NET_MATCH_NM = 5.0                           # PROPOSED: a centre-line point of one network is matched in the other within this xy
                                             # distance (= OCC_TUBE_RADIUS_NM, as vergleich_ausschnitte_v1.py)
NET_SLAB_QUANTILE = 0.995                    # PROPOSED: depth of the Gauss slab = this quantile of z (as occlusion_batch.pores)
NET_EMP_DEPTH = {"smooth_nm": 5.0, "cross_nm": 8.0}   # PROPOSED, not approved; used by the standard NET_DEPTH_LAW (user, 2026-12-10: "ein empirisches Tiefenmodell finden,
                                             # sodass die fibrillen besser passen"): empirical depth law of the Gauss Simulation
                                             # z = D (a - b I), I = observed centre-line brightness / i_max (netzwerke.centre_brightness),
                                             # smoothed along the line with SD smooth_nm, values within cross_nm of an X crossing on the
                                             # lower fibril interpolated; a, b fitted to the V1 depth of NET_IMAGES
                                             # (scripts/grafiken_methoden/tiefenmodell_empirisch.py); leave-one-image-out RMS barely
                                             # depends on smooth_nm 2.5-10 (9.5-9.8 nm) and cross_nm 0/8 (+-0.2 nm)
NET_DEPTH_LAW = {"law": "gauss_ladder", "I0": 0.8785, "width_nm": 63.97, "I_min": 0.02}   # depth law of the Gauss Simulation
                                             # (netzwerke.gauss_depth / gauss_network). "law": "gauss" decided by user, 2026-12-10
                                             # ("dieses Gauß-Tiefenmodell soll nun der neue Standard werden"; before: "log",
                                             # z = a - lam ln s with OCC_Z_MAP). I / i_max = I0 exp(-(z / width)^2) with I the observed
                                             # centre-line brightness (netzwerke.centre_brightness, NET_EMP_DEPTH), solved:
                                             # z = width sqrt(ln(I0 / I)), I clipped to I_min .. I0 (I >= I0: z = 0).
                                             # I0 = 0.8785, width = 0.7659 D: from scripts/grafiken_methoden/tiefenmodell_empirisch.py
                                             # (fit to the median brightness against z_V1 / D_V1 of NET_IMAGES, z < 0.9 D);
                                             # D = 83.53 nm = mean visible depth of the V1 batch of NET_IMAGES (one D for all images decided by
                                             # user, 2026-12-10: "eine Tiefe für alle Bilder"; so the law needs no V1); I_min = 0.02 (PROPOSED, not approved:
                                             # as the s floor of OCC_Z_MAP; z(I_min) = 124 nm)
                                             # "law": "gauss_ladder" decided by user, 2026-12-21 ("D je Bild aus dem Ladder-Fit mit 10 nm
                                             # Fibrillendicke. und dazu eine bestrafung der Bigesteifigkeit"): I0 and I_min as above, but
                                             # width = NET_DEPTH_WIDTH_PER_D x D of the image and a bending penalty (NET_DEPTH_BEND);
                                             # width_nm above belongs to "gauss" (one D for all images, no penalty, 2026-12-10 - 2026-12-21)
NET_DEPTH_KNOTS_BY_LENGTH_NM = ((25.0, 2), (50.0, 3), (75.0, 4), (100.0, 5), (np.inf, 6))   # points per centre line (part inside the
                                             # field) of the Gauss Simulation depth: 2-6 by length decided by user, 2026-12-10 ("ja ich
                                             # würde je nach fibrillenlänge 2-6 punkte machen"; before the same day: 4 for every line,
                                             # "pro fibrille 4 Punkte fitten, damit sie runder werden"); line length L < 25 nm -> 2, < 50 -> 3,
                                             # < 75 -> 4, < 100 -> 5, else 6: thresholds PROPOSED, not approved (one point more per 25 nm, the
                                             # 2-4 steps = RECON_KNOTS_BY_LENGTH_NM of the Torch Simulation). Knots equally spaced along the
                                             # arc length incl. both ends, natural cubic spline between them (cubic spline decided by user,
                                             # 2026-12-10: "kubischen Spline"; natural end condition and equal spacing PROPOSED), least
                                             # squares to z = gauss_depth(I) (netzwerke.knot_fit)
# -- Persistence length of the long top-lying fibrils (user, 2026-12-15, docs/task_persistenzlaenge.md) --
LP_OUT = NET_OUT / "Persistenzlaenge"        # PROPOSED: graphs, tables and JSON of scripts/netzwerke/persistenzlaenge.py
LP_PIPELINES = ("gauss", "torch")            # PROPOSED: every reconstruction of NET_IMAGES (Gauss Simulation = standard, Torch archive)
LP_MIN_LENGTH_NM = 100.0                     # decided by user, 2026-12-15 ("Die Schwellen passen so"): a fibril is "long" from this xy contour length on (user, 2026-12-15:
                                             # "nur auf die langen obenliegenden Fibrillen großer Länge"; ~ 90 % quantile of the reconstructed
                                             # fibril lengths, about 8 fibril diameters)
LP_TOP_MAX_UNDER = 0                         # decided by user, 2026-12-15 ("Die Schwellen passen so"): a fibril is "top-lying" if it lies below another fibril at no more than
                                             # this many of its true crossings (xy intersections of the centre lines; the one with the larger
                                             # depth z, median over LP_CROSS_WINDOW_NM around the crossing, lies below). Absolute depth does not
                                             # work as rule: the long, visibly upper fibrils have mean z 20-40 nm in the Gauss Simulation
LP_CROSS_WINDOW_NM = 5.0                     # PROPOSED: depth at a crossing = median z within +- this arc length of the crossing
LP_EDGE_NM = 10.0                            # PROPOSED: a fibril is complete (its length is a true length) if both ends lie at least this
                                             # far inside the image field; fibrils cut by the border count for Lp, not for the length
LP_TANGENT_NM = 2.0                          # from recon/fibrils.persistence (tangent = chord over 2 nm, as the existing Lp values)
LP_FIT_MAX_NM = 100.0                        # decided by user, 2026-12-15 ("Die Schwellen passen so"): <cos theta>(s) fitted on LP_TANGENT_NM < s <= this (= LP_MIN_LENGTH_NM,
                                             # so every selected fibril contributes at every fitted separation)
LP_PLOT_MAX_NM = 200.0                       # PROPOSED: largest separation shown in the graphs
LP_MIN_PAIRS = 200                           # PROPOSED: separations with fewer tangent pairs are neither fitted nor shown
LP_N_BOOT = 500                              # PROPOSED: bootstrap over fibrils for the 68 % interval of Lp and of the curve
TOPLAYER_IMAGE = Path(r"E:\Daten Promotion Sicherung\SEM Hydrogel\CPT\20mg_150nm_80kx_004.tif")   # from user, 2026-12-15 ("die
                                             # Mittellinien in 2D und in 3D dieses Bildes ... so gut wie möglich darstellen"); read-only
                                             # SE image (T2), 1.80 nm/px, 1536 x 1024 px, no V1 reconstruction
TOPLAYER_OUT = NET_OUT / "Oberste_Schicht_150nm_80kx_004"   # PROPOSED: Gauss Simulation of the whole image, figures, analysis
LP_KURTOSIS_S_NM = (10.0, 20.0, 40.0, 60.0, 80.0)   # PROPOSED: contour separations of the 2D equilibration test (persistenz.angle_kurtosis,
                                             # as Easyworm2: kurtosis 3 for chains lying flat, >> 3 at small s for 3D chains seen in projection)
LP_EASYWORM_INTERVAL_NM = 5.0                # PROPOSED: point spacing of the centre lines written for Easyworm2 (persistenz.write_easyworm;
                                             # Easyworm1 traces by hand with ~27 nm between spline points in its 1-2 um examples)
LP_EASYWORM_OUT = LP_OUT / "Easyworm"        # PROPOSED: _ew1.mat input files for Easyworm2 (user, 2026-12-15: "könntest du das mit Easyworm
                                             # analysieren")
GD_LP_PIPELINE = "gauss"                     # decided by user, 2026-12-15 ("Gauss gepoolt mit den relevanten Bildern mit Mean Square
                                             # End-to-End Distance ist das Relevante für meine Arbeit"): dissertation Lp, images NET_IMAGES
GD_LP_METHOD = "msed"                        # decided by user, 2026-12-15 (same): persistenz.msed, 2D and 3D, long top-lying fibrils pooled

# ══ Additions 2026-12-17 (appended; tests/fixtures/workflow_additions.json) ══
SPT_FPS = 60.00240009600384                  # from the SPT films (Hydrogel-Data-Analysis abb_spt5_emsd_wasser_hydrogel_fits.csv, column fps)
SPT_EMSD_FIT_LAGS = 6                        # from Hydrogel-Data-Analysis run_spt_uncorrected_powerlaw.py (E004 A, E047): the SPT eMSD is fitted
                                             # with MSD = 4 D tau^n in log space over the first 6 lags (1/fps ... 6/fps = 0.1 s)
BD_EMSD_SPT_LIKE_WINDOW_S = (1.0 / SPT_FPS, SPT_EMSD_FIT_LAGS / SPT_FPS)   # PROPOSED, not approved: the same lag window applied to the
                                             # simulated eMSD (real time = BD time / F_hydro) for a diagnostic D_n and n next to the SPT values
NET_IMAGES_42 = ("42mg_50nm_200kx_003", "42mg_50nm_200kx_006", "42mg_100nm_200kx_006")   # decided by user, 2026-12-17 ("simuliere mit
                                             # 42 Milligramm in 3D und bestimme mit HypoPy die Porengröße ... fig 4.22 ... immer mit Wänden"):
                                             # the 42 mg/mL images of GD_RECON_IMAGES_42 with pixel size <= GD_MAX_PIXEL_NM (1.35 nm/px);
                                             # Gauss Simulation with the settings of the 20 mg/mL images (bell and depth law fitted on 20 mg/mL)
GD_SPT_FIGURE_PKL = HYDRO_ANALYSIS_ROOT / "hydro_analysis" / "MSD_Trackmate" / "cache" / "spt_buffer_hydrogel" / "spt_figure_data.pkl"
                                             # from user, 2026-12-17 ("Die Daten sind nicht die aktuellen. xi ist jetzt bei 20 nm, die daten
                                             # dafür sind im ... spt_figure_data.pkl"): current SPT D_eff/D0 (table amsden_ratios) of
                                             # Hydrogel-Data-Analysis, read-only; replaces GD_SPT_SIZE_DATA in the Dez figures
NET_LONG_START_ALL_PORES = True              # decided by user, 2026-12-18 ("die sollen gleich in alle Poren gesetzt werden, sofern sie
                                             # reinpassen, nicht ob sie sich bewegen"): every size of the long BD is simulated as soon as the
                                             # particle centre fits anywhere (F > a + 2 sigma, diffusion._place), whether or not a periodically
                                             # percolating pore cluster exists or a tracer starts in it; D/D0 = all tracers. False = rule
                                             # of 2026-12-09 (no percolating cluster or no tracer in it -> status "stuck", not simulated)
NET_DEPTH_WIDTH_PER_D = 0.7659               # from scripts/grafiken_methoden/tiefenmodell_empirisch.py (width / D of NET_DEPTH_LAW, 2026-12-10)
NET_DEPTH_THICKNESS_NM = 9.0                 # decided by user, 2026-12-22 ("D mit 9 nm wie in V1": "ja beides"; 2026-12-21 to 2026-12-22: 10 nm,
                                             # "mit 10 nm Fibrillendicke"; the tubes of the 3D model and the BD stay 10 nm, D13_FIBRIL_D_NM): fibril thickness that sets the length scale of
                                             # the crossing (ladder) fit; D of an image = visible depth of its V1 crossing fit x this /
                                             # thickness assumed in that fit (exact, the fit is scale invariant); netzwerke.ladder_depth
NET_DEPTH_CLIP_TO_D = True                   # decided by user, 2026-12-22 ("Schichtdicke gleich D" and depth limited to D, "ja beides"): depth of
                                             # the gauss_ladder law limited to 0..D of the image (target z of the law and the fitted z),
                                             # slab depth = D, as V1; False = slab depth NET_SLAB_QUANTILE of z (law reaches 1.49 D)
NET_DEPTH_BEND = {"Lp_nm": 63.0, "noise_per_D2_nm": 0.216}   # penalty of bending in z decided by user, 2026-12-21; values accepted by user,
                                             # 2026-12-22 ("Strafe passt"). Knot depths minimise int (z - z_law)^2 ds / (2 S) + Lp/2 int z''^2 ds (bending
                                             # energy / kT of a worm-like chain), S = noise_per_D2_nm x D^2 = noise density of the
                                             # brightness depth; only Lp x S acts. Lp_nm: MSED 2D, pooled Gauss, long top fibrils
                                             # (Persistenzlaenge; from x, y only, so independent of the depth law). noise_per_D2_nm: measured,
                                             # z_law - z_V1 on 983 matched 60 nm parts of NET_IMAGES minus a straight line (SD 0.0885 D,
                                             # Gaussian correlation 11 nm, S = sd^2 corr sqrt(2 pi)); 17 x the first value of the same day
                                             # (0.0127, bending in z = in the image plane), which the user found too weak ("Lp strafe war mir
                                             # nicht stark genug"). RMS from a straight line in 30 nm: 0.36 nm (image plane 1.07 nm)
NET_CROSS_ORDER = {"arm_nm": 5.0, "clear_nm": 10.0, "radius_nm": 5.0, "ratio_min": 1.5, "gap_nm": 10.0}   # order of the fibrils at X crossings
                                             # from the SEM image as a condition of the depth fit: decided by user, 2026-12-21; values PROPOSED,
                                             # not approved (recon/crossing_order.py). arm_nm: both lines go on this far (= x_crossings of
                                             # the crossing fit); clear_nm: axis brightness taken where the other fibril is further away
                                             # (opacity 0 of the bell); radius_nm: OCC_TUBE_RADIUS_NM; ratio_min: squared error of the worse
                                             # / better order (V1 gives the same order at 76 % of the crossings with ratio 1.5-2, 98 %
                                             # above 5, 46-64 % below 1.5); gap_nm: axis distance of crossing fibrils = NET_DEPTH_THICKNESS_NM
NET_LADDER_OUT = NET_OUT / "Ladder_Fit_Einzelbilder"   # PROPOSED: crossing fits of single images that the frozen V1 archive does not hold (20mg_150nm_80kx_004,
                                             # computed 2026-12-21 with recon/pipeline.run_image, only for its visible depth)
NET_IMAGES_CPD_NEU = ("20mg_100nm_80kx_005", "20mg_100nm_80kx_008", "20mg_100nm_80kx_009", "20mg_100nm_80kx_010", "20mg_100nm_80kx_012",
                      "20mg_50nm_350kx_008", "20mg_50nm_350kx_012", "20mg_50nm_500kx_010", "20mg_50nm_500kx_014",
                      "42mg_100nm_200kx_005", "42mg_50nm_200kx_005")
                                             # decided by user, 2026-12-22 ("nun möchte ich, dass alle Bilder CPD (20 und 42) rekonstruiert
                                             # werden"): the CPD images of the HyPoPy fields of GD_HYPOPY_RUN with QC "ok" and pixel size
                                             # <= GD_MAX_PIXEL_NM (figure 4.19, abb_sem4_abb41_3d.py) that NET_IMAGES / NET_IMAGES_42 do not
                                             # hold; read from SEM_DATA_ROOT (not in OCC_BATCH_DIR). Crossing (ladder) fit in NET_LADDER_OUT,
                                             # Gauss Simulation in GAUSS_SIM_OUT (scripts/auswertung_dez/rekonstruktion_alle_cpd.py). Run stopped by
                                             # the user on 2026-12-22 ("ich möchte nur V3"); ladder fits of 80kx_005/008/009/010 are in NET_LADDER_OUT
NET_IMAGES_CPD_20 = NET_IMAGES                # decided by user, 2026-12-22 ("okay machen wir 1. - 3. machen wir ein ander mal"): the analysis
                                             # (Lp, fibril length, pore size, appendix) uses the reconstructed CPD images only; the 11 images
                                             # of NET_IMAGES_CPD_NEU have no reconstruction (no V1 run; option 3 = ladder fit per image + V3 later)
NET_IMAGES_CPD_42 = NET_IMAGES_42            # decided by user, 2026-12-22: the same for 42 mg/mL
LP_POOL_EXCLUDE = ("42mg_100nm_200kx_006",)  # decided by user, 2026-12-22 (asked whether this image, Lp 3D 250 nm, should stay: "nein"):
                                             # left out of the pooled MSED Lp fit; its own Lp stays in abb_rek1_netzwerk_bilder.csv
NET_LAMBDAS_PAAR = (1.0, 1.2)                # user, 2026-12-22 ("nach erstellen aller figure die BD Symulationen, dann bei geeigneten 2 Lambdas
                                             # durchgeführt werden. für alle solute sizes"): lambda 1 (unchanged) and the computed lambda next to
                                             # the joint lambda* = 1.176 (1.132-1.220) from lambda_spt_abgleich.csv (35 / 50 nm, 9 networks),
                                             # depth model with NET_DEPTH_THICKNESS_NM 9 and NET_DEPTH_CLIP_TO_D (2026-12-22);
                                             # before that depth change: (1.0, 1.1), lambda* 1.086 (1.047-1.121)
NET_LAMBDAS_42_SHOWN = (1.0,)                # decided by user, 2026-12-22 ("kein 42 mg mit lambda > 1 in den Bildern oder Tabellen ... das nur
                                             # für 20 mg/mL"): lambdas of the 42 mg/mL networks in figures and tables (states may exist)
