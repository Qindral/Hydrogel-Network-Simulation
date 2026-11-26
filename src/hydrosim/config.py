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
                                             # the bridge is bright (the fibril lies under another one), recon/fibres_iter.bright_bridge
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
#    not run; scripts/reconstruction/rod_renderer_simplification.py, recon/rod_models.py, recon/rod_protocol.py, recon/rod_compare.py --
ROD_OUT = OUTPUT_ROOT / "rod_renderer_013_image"   # PROPOSED (runs/<name>/, compare/<a>__vs__<b>/, B1_profile/); the crop runs of
                                             # 2026-11-24 stay in OUTPUT_ROOT/rod_renderer_013 (superseded)
ROD_IMAGE = RECON_ORIGINAL                   # decided by user, 2026-11-24 ("wende nur auf dem sem013 an")
ROD_LINES = "automatic"                      # decided by user, 2026-11-25 ("es sollen immer die automatisch detektierten Fibrillen benutzt
                                             # werden, nicht mehr die vorsegmentierten"): RECON_BATCH_OUT/<image>/cache/centrelines.pkl,
                                             # unlinked (RECON_AUTO_LINK), rods >= RECON_FULL_MIN_LENGTH_NM, on the whole image
ROD_BIN = RECON_IMG_BIN                      # decided by user, 2026-11-11 (binning of the whole-image renderer fit, renderer_calibration_image)
ROD_DEVICE = "cuda"                          # decided by user, 2026-11-25 ("außerdem soll auf dem GPU gerechnet werden")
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
