# Bibliothek nach Aufgaben

| Bereich | Tatsächliche Implementierung |
|---|---|
| Rekonstruktion: XY und Startwerte | recon/centerlines.py, data.py, initial_guess.py, initial_guess_full.py |
| Rekonstruktion: Vorwärtsrendern | recon/renderer.py, renderer_sparse.py, model.py |
| Rekonstruktion: z placement / Eichung | recon/optimize.py, z_placement.py, tiles.py |
| Rekonstruktion: Unsicherheit / Skala | recon/uncertainty.py, scale.py; z_placement.block_covariance |
| Rekonstruktion: gemeinsamer Geräte-Kontext | recon/backend_full.py |
| Rekonstruktions-Orchestrierung / Nachbearbeitung | recon/pipeline.py, interactive.py |
| Kontur, Persistenz und Verknüpfung | recon/fibrils.py |
| Netzwerke / Dummy | network.py, apartment.py |
| Expansion | expand.py |
| Brownian Dynamics / bewegliche Netze | diffusion.py, dynamic.py |
| SPT-Tracks und Nutzer-MSD-Pipeline | spt.py |
| Gemeinsame Transportauswertung | transport_analysis.py: Amsden, Exponentenfit, Statistik und Normalisierung |
| Periodische 3D-Poren | field.py, geometry.py |
| Endliche SEM-Schichtporen | recon/pores3d.py |
| 2D-HyPoPy und Querschnitte | hypopy_bridge.py, segmentation.py |
| Referenzdaten / Bildstatistik | reference.py |
| Vorwärts-SEM erzeugter Netze | sem.py, recon/synthetic.py |
| Druckgeometrie (eigener Bereich, 2026-12-10) | printing/printmodel.py, printing/joint.py, printing/fibres_iter.py ([README](printing/README.md)) |
| Abbildungsstil | plotting.py |
| Zentrale Einstellungen | config.py |

Die Bibliotheksdateien enthalten ihre Funktionsdefinitionen selbst. Gemeinsam genutzte
Auswertungen liegen in der Bibliothek, die ausführbaren Skripte orchestrieren ihre Läufe.
Die bisherigen wissenschaftlichen Varianten und aktiven Parameter bleiben erhalten.

[Rekonstruktion im Detail](recon/README.md) · [Architektur](../../docs/architecture.md) ·
[Funktionsindex](../../docs/function_index.md) · [Skriptführer](../../scripts/README.md)
