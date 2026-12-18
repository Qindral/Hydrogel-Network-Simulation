"""
Runs every figure and table script of scripts/grafiken_data in the order of their dependencies (user, 2026-12-07,
docs/task_grafiken_data.md). Each script runs in its own Python process, as when started from its file. New version (user,
2026-12-10, docs/task_netzwerke_torch_gauss.md): the 3D scripts read the networks and states of the pipeline C.RECON_PIPELINE (Gauss
Simulation = standard; 42 mg/mL = V1 archive). The long computation scripts/netzwerke/netzwerke_diffusion.py (states, HyPoPy 3D, BD) is
not run here; scripts/netzwerke/netzwerke_diffusion_abb.py (diffusion figures, before uebersicht_html) is. The V1-only scripts are in
obsolete/grafiken_data. The figures of the Methods chapter: scripts/grafiken_methoden/alle_grafiken.py.

Run from file: scripts/grafiken_data/alle_grafiken.py
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = [
    "abb_sem1_lyo_vs_cpd.py",
    "abb_sem2_porengroessen_20_42.py",      # before tab_sem_artefakte and tab_laengenskalen (abb_sem2_verhaeltnis.csv)
    "abb_sem3_porenerkennung.py",
    "abb_sem4_abb41_randkorrektur.py",      # before tab_laengenskalen (abb_sem4_abb41_bildfelder.csv); 3D columns need the states
                                            # of scripts/netzwerke/netzwerke_diffusion.py (20 mg/mL) and the V1 archive (42 mg/mL)
    "tab_sem_artefakte.py",
    "abb_rek1_netzwerk.py",                 # uses the perspective GD_REK1_VIEW_FILE if saved
    "ansicht_rek1_html.py",                 # page to choose that perspective
    "abb_rek2_porenkennwerte_3d.py",        # before tab_laengenskalen (abb_rek2_*.csv)
    "tab_3d_kennwerte.py",                  # before tab_laengenskalen (3D rows; states of netzwerke_diffusion.py)
    "tab_laengenskalen.py",
    "abb_laengenskalen_streckung.py",       # after tab_laengenskalen (SPT row) and tab_3d_kennwerte
    "abb_laengenskalen_linear.py",          # linear broken x axis; after tab_laengenskalen and abb_laengenskalen_streckung
    "abb_rek3_diffusion_lambda.py",         # dissertation: Amsden lambda 1 / 1.2, D_sim/D_SPT against lambda, table (3D simulation only)
    "abb_rek5_poren_3d_lambda.py",          # dissertation: 3D pore size lambda 1 / 1.2 (HyPoPy in 3D, local thickness), table
    "abb_rek6_persistenzlaenge_msed.py",    # dissertation: Lp by MSED, Gauss pooled, linear and log-log, CSV with all values
    "../netzwerke/netzwerke_diffusion_abb.py",  # Amsden, 35/50 nm against lambda, HyPoPy 3D (runs of netzwerke_diffusion.py)
    "uebersicht_html.py",                   # overview page of all outputs, last
]


def main():
    failed = []
    for name in ORDER:
        t0 = time.time()
        print(f"=== {name}", flush=True)
        r = subprocess.run([sys.executable, str(HERE / name)])
        print(f"    exit {r.returncode}, {time.time() - t0:.0f} s", flush=True)
        if r.returncode:
            failed.append(name)
    print("all done" if not failed else f"failed: {', '.join(failed)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
