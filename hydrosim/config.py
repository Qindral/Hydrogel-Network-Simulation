"""
Configuration of the hydrogel network simulation: paths, physical parameters and
model parameters. Every value states who decided it:
  # decided by user, YYYY-MM-DD      fixed by the user in the conversation
  # from <source>                    taken from a measurement or another repository
  # PROPOSED, not approved           set by Claude, open for the user to change
Units: nm, s, K, Pa s unless the name says otherwise.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

# ── Paths ──
REPO_ROOT = Path(__file__).resolve().parents[1]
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
REFERENCE_IMAGE_ROOTS = (Path(r"E:\Daten Promotion Sicherung\SEM\Auswertungsbilder"),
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
SEM_VISIBLE_DEPTH_NM = 60.0                  # decided by user, 2026-10-13 ("ca 3 Faserschichten ... 60 nm"; before: 85 nm on
                                             # 2026-10-12, 33 nm earlier; the reconstructed depth scale is tied to the image model)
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
RECON_CROP_DIR = Path(r"E:\Daten Promotion Sicherung\SEM\CPT\Ausschnitte_Segmentiert")   # from user, read-only
RECON_ORIGINAL = Path(r"E:\Daten Promotion Sicherung\SEM\Auswertungsbilder\CPT\20mg_50nm_500kx_013.tif")  # read-only
RECON_OUT = Path(r"E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Iteration1")       # decided by user, 2026-10-12
RECON_PIXEL_NM = 0.539583                    # from FEI metadata of RECON_ORIGINAL (PixelWidth 5.39583e-10 m)
# Position (x, y) of each crop in the original, from template matching (NCC = 1.0)
RECON_CROP_ORIGIN = {1: (1137, 223), 2: (1029, 30), 3: (1404, 816), 4: (768, 180)}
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
RECON_FULL_OUT = Path(r"E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Gesamtbild")   # PROPOSED (analogous to RECON_OUT)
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
RECON_BATCH_IN = Path(r"E:\Daten Promotion Sicherung\SEM\Auswertungsbilder\CPT")      # from user, read-only
RECON_BATCH_OUT = Path(r"E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Batch")  # PROPOSED (next to the other results)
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
RECON_PORES_H_NM = 1.0                       # PROPOSED, grid of the 3D pore analysis (centre-line voxelisation error <= h/2)
RECON_PORES_CORE_MARGIN_NM = 40.0            # PROPOSED, the 3D pore analysis ignores this border of the window
RECON_PORES_WINDOW_NM = 600.0                # PROPOSED, central window of every image for the 3D pore analysis

# ── 3D cube with the measured 20 mg/mL network (docs/task_network_from_sem.md; user: no swelling or shrinking) ──
CUBE_STATE = "measured_20mg_cal"             # second cube, after the calibration (first: "measured_20mg", phi 0.08, Lp 300)
CUBE_PHI = 0.10                              # from calibration (user 2026-10-12: as the dry measured sample): measured core density 1259 um/um3
                                             # / mean core density per phi of 8 synthetic images (12 650 um/um3) = 0.0995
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
CUBE_BD_DIAMETERS_NM = (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40)   # PROPOSED (as sem_fit)
CUBE_BD_STEPS = 1_500_000                    # PROPOSED (as sem_fit)
CUBE_BD_PARTICLES = 32768                    # PROPOSED

# ── HyPoPy thresholds by the user's rule (2026-10-12) ──
# restrictive: through pores, no fibril within the visible layer; loose: only the first fibril layer is solid.
# Each threshold maximises the IoU of HyPoPy's mask with the rule mask (segmentation.py); the rule mask is drawn
# from the fibril axes (true ones for synthetic images, reconstructed ones for both measured and synthetic).
THRESH_THROUGH_DEPTH_NM = SEM_VISIBLE_DEPTH_NM   # decided by user, 2026-10-12/13 (the visible layer, 60 nm)
THRESH_LAYERS = 3                            # decided by user, 2026-10-13 ("ca 3 Faserschichten")
THRESH_FIRST_LAYER_DEPTH_NM = THRESH_THROUGH_DEPTH_NM / THRESH_LAYERS   # PROPOSED reading: first of the 3 layers = top 20 nm
# Reconstructed axes (measured and synthetic images) carry the depth scale of the reconstruction, which depends on the
# image model (user, 2026-10-13); for them the rule depths are fractions of the reconstructed visible depth:
# restrictive = every visible fibril, loose = the top 1 / THRESH_LAYERS of the visible depth. PROPOSED.
THRESH_FIRST_LAYER_SENSITIVITY_NM = (9.0, 18.0, 27.0, 36.0)   # PROPOSED, check of that reading (1-4 thicknesses)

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
CUBE_CAL_POINTS = [(0.104, 0.0, 300.0, 600.0), (0.104, 0.0, 600.0, 600.0), (0.104, 0.0, 1000.0, 600.0)]


def stokes_einstein_nm2_per_s(diameter_nm: float) -> float:
    """D0 = k_B T / (6 pi eta r) in nm^2/s."""
    if diameter_nm <= 0:
        raise ValueError(f"particle diameter must be > 0, got {diameter_nm}")
    r_m = 0.5 * diameter_nm * 1e-9
    return BOLTZMANN_J_PER_K * TEMPERATURE_K / (6.0 * np.pi * VISCOSITY_PA_S * r_m) * 1e18
