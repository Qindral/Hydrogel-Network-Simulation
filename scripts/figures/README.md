# figures: aktuelle Einstiegspunkte

[Vollständige Aufrufmatrix](../../WORKFLOW_MIGRATION_MATRIX.md). Package-Installation vorausgesetzt.

| Datei | Beschreibung / Modi |
|---|---|
| [figures.py](figures.py) | Figures and the result workbook (consumer stage: reads caches only, never raw data, no refits).  |
| [figures_apartment_dummy.py](figures_apartment_dummy.py) | Figures of the apartment dummy (consumer of scripts/networks/apartment_dummy.py, reads OUTPUT_ROOT/apartment_dummy;  |
| [figures_data_chapter.py](figures_data_chapter.py) | Figures of the data chapter (user, 2026-11-10, docs/task_data_chapter_expansion.md); consumer, only reads:  |
| [network_report.py](network_report.py) | Figures and workbook of the calibrated 20 mg/mL network (consumer stage: reads caches and result files only,  --mode calibrated / complete |
| [transport_report.py](transport_report.py) | Transport reports from existing result caches.  --mode particles / chapter |

Konfiguration/Ausgabeprofile unverändert. Joint-Bericht berechnet gepoolte Fits, Complete-Bericht HyPoPy-Beispielkarten.
