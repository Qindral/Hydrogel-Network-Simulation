# hydrosim.printing: Druckmodelle

Eigener Codebereich seit 2026-12-10 (Nutzer: "das Printing als eigenen Code verwalten. -> abhängige Skripte mitnehmen").
Hierher gehören die Druckgeometrie und der Code, dessen Ergebnisse gedruckt werden. Der Rekonstruktionskern
(`hydrosim.recon`: Torch V1, Gauss V3) importiert nichts von hier.

| Modul | Zweck | genutzt von |
|---|---|---|
| [printmodel.py](printmodel.py) | Röhren-SDF, Gruppen, Sockel/Pfeiler, Hohlräume füllen, Marching Cubes, STL | `scripts/printing/cube_print_pores.py`, `sem_print_model.py` |
| [joint.py](joint.py) | gemeinsamer BSE+SE-Fit (Tiefen, Breiten, q); `clip_lines` schneidet Mittellinien auf ein Fenster | `scripts/printing/sem_joint_bse_se.py`, `sem_print_model.py`, `fibres_iter.py` |
| [fibres_iter.py](fibres_iter.py) | iterative lange Fasern (Verketten, Teilen, Ausdünnen) | `scripts/printing/sem_fibres_iterative.py`, `sem_fibres_convergence.py`, `scripts/reconstruction/renderer_calibration_auto.py` (`linked_lines`) |

Datenfluss des SEM-Druckmodells: `sem_joint_bse_se.py` (RECON_JOINT_OUT) → `sem_fibres_iterative.py` (FIBRE_OUT) →
`sem_print_model.py` (STL). Die Würfel (`cube_print.py`, `cube_print_pores.py`) brauchen nur die Netzwerke.

Die Dateien sind aus der Migration vom 2026-11-15 hierher verschoben. Inhaltlich sind sie unverändert, nur Importzeilen
wurden angepasst. Das prüfen die Vertragstests über `tests/fixtures/workflow_relocations.json`. Tests:
`test_joint_bse_se_fit_recovers_depths_and_q`, `test_iterative_fibres_link_prune_and_length`,
`test_fibre_tails_and_fixed_residual_measure`, `test_printmodel_tube_volume_groups_pillars_and_closed_mesh`,
`test_bright_bridge_links_only_under_a_brighter_fibril` in `tests/test_validation.py`.
