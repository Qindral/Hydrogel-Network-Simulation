"""
Simulated single-particle tracking in the network, evaluated exactly as the measured SPT data.

1. Brownian dynamics in the periodic network (diffusion.simulate, steric, reflecting fibrils) with the local free
   diffusivity D0 * F_hydro (D0 from DLS, F_hydro Brinkman as in diffusion.py): one elementary step of rms sigma
   lasts dt = sigma^2 / (2 D0 F_hydro), so a movie frame of 1 / fps is round(2 D0 F_hydro / (fps sigma^2)) steps.
2. Positions are recorded at every frame; the track is the projection on the image plane (x, y), optionally with
   Gaussian localisation noise per coordinate, as pixel coordinates (mpp um per px), one trajectory per particle.
3. The tracks go through Hydrogel-Data-Analysis core.analysis.perform_msd_analysis (imported read-only, unchanged):
   trackpy ensemble MSD, power-law fit MSD = A t^n over the first fit points, D = A / 4, anomalous exponent n,
   localisation error from the intercept of a linear fit.
4. Motion blur (exposure_s > 0): a frame is the mean of n_sub positions inside its exposure window, as a camera
   integrates during t_E. analyse_blur() evaluates such tracks with the user's current pipeline (2026-10-27,
   core.analysis.perform_msd_analysis_blur_locerror, general model of E046 B: MSD with motion blur and a fixed
   localisation error sigma, K in um^2 s^-n, exponent n; the uncorrected power-law fit is returned beside it).
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from . import config as C
from . import diffusion


def _analysis(name="perform_msd_analysis"):
    if str(C.HYDRO_ANALYSIS_ROOT) not in sys.path:
        sys.path.insert(0, str(C.HYDRO_ANALYSIS_ROOT))
    from hydro_analysis.core import analysis
    return getattr(analysis, name)


def steps_per_frame(D0_nm2_s, f_hydro, fps, sigma=C.BD_SIGMA_NM):
    return int(round(2.0 * D0_nm2_s * f_hydro / (fps * sigma ** 2)))


def simulate_tracks(F, h, box, diameter_nm, D0_nm2_s, f_hydro, fps, n_frames, n_particles, seed=1, exposure_s=0.0,
                    n_sub=C.SPT_BLUR_SUBSTEPS):
    """Displacements (n_frames, n_particles, 3) in nm from the start position.
    exposure_s = 0: instantaneous positions at the frame times, frame 0 = 0. exposure_s > 0: motion blur, frame k is the
    mean of n_sub positions at the midpoints of n_sub equal parts of its exposure [k / fps, k / fps + exposure_s]."""
    spf = steps_per_frame(D0_nm2_s, f_hydro, fps)
    if exposure_s <= 0:
        res = diffusion.simulate(F, h, box, diameter_nm, n_particles=n_particles, records=spf * np.arange(1, n_frames),
                                 seed=seed)
        disp = np.concatenate([np.zeros((1,) + res["disp"].shape[1:], np.float32), res["disp"]], axis=0)
        return disp, {"steps_per_frame": spf, "rejection_rate": res["rejection_rate"]}
    if exposure_s * fps > 1 + 1e-9:
        raise ValueError(f"exposure {exposure_s} s longer than the frame interval {1 / fps} s")
    sub = np.round((np.arange(n_sub) + 0.5) * spf * exposure_s * fps / n_sub).astype(np.int64)
    rec = (spf * np.arange(n_frames)[:, None] + sub[None, :]).ravel()
    if np.unique(rec).size != rec.size or rec.min() < 1:
        raise ValueError(f"{spf} steps per frame too few for {n_sub} exposure sub-steps")
    res = diffusion.simulate(F, h, box, diameter_nm, n_particles=n_particles, records=rec, seed=seed)
    disp = res["disp"].reshape(n_frames, n_sub, n_particles, 3).mean(axis=1)
    return disp, {"steps_per_frame": spf, "rejection_rate": res["rejection_rate"], "exposure_s": exposure_s, "n_sub": n_sub}


def tracks_dataframe(disp_nm, mpp_um, loc_sd_nm=0.0, seed=0):
    """trackpy-style DataFrame (x, y in px, frame, particle) of the x, y projection with localisation noise."""
    n_frames, n_part, _ = disp_nm.shape
    xy = disp_nm[:, :, :2].astype(np.float64)
    if loc_sd_nm > 0:
        xy = xy + np.random.default_rng(seed).normal(0.0, loc_sd_nm, xy.shape)
    px = xy / (1000.0 * mpp_um)
    frame = np.repeat(np.arange(n_frames), n_part)
    part = np.tile(np.arange(n_part), n_frames)
    return pd.DataFrame({"x": px[:, :, 0].ravel(), "y": px[:, :, 1].ravel(), "frame": frame, "particle": part})


def analyse(df, mpp_um, fps):
    """Measured-data pipeline on the simulated tracks: D (um^2/s), exponent n, localisation error, eMSD."""
    rd = _analysis()({"tracks_df": df, "mpp": mpp_um, "fps": fps})
    fit = rd["fit_results_MSD"]
    if fit is None:
        return None
    return {k: fit[k] for k in ("D_um2_per_s", "D_error", "exponent", "exponent_error", "sigma_loc_nm", "r_squared")} | \
        {"emsd_t_s": fit["emsd"].index.values.astype(float).tolist(), "emsd_um2": fit["emsd"].values.astype(float).tolist()}


def analyse_blur(df, mpp_um, fps, sigma_loc_nm, exposure_ms):
    """The user's current pipeline (perform_msd_analysis_blur_locerror, general model, 6 lags, 10-frame filter, drift rule)
    on simulated tracks: K (um^2 s^-n), n, and the uncorrected power-law D and n of the same eMSD."""
    rd = {"tracks_df": df, "mpp": mpp_um, "fps": fps, "base_name": "simulated"}
    _analysis("perform_msd_analysis_blur_locerror")(rd, sigma_loc_nm, exposure_ms, C.SPT_DRIFT_MIN_TRACKS_PER_FRAME,
                                                    model=_analysis("MSD_MODEL_GENERAL"))
    fit = rd["fit_results_MSD"]
    return {"K_um2_per_s": fit["D_um2_per_s"], "K_error": fit["D_error"], "exponent": fit["exponent"],
            "exponent_error": fit["exponent_error"], "D_uncorrected_um2_per_s": fit["D_uncorrected"],
            "exponent_uncorrected": fit["exponent_uncorrected"], "num_tracks_fit": rd["num_tracks_fit"],
            "drift_subtracted": rd["drift_subtracted"], "sigma_loc_nm": sigma_loc_nm, "exposure_ms": exposure_ms}
