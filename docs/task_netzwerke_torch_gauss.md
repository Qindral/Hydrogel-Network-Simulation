# Auftrag 2026-12-10: Netzwerke Torch (V1) und Gauss (V3), Kennwerte, HyPoPy 3D, Diffusion

## Wortlaut des Nutzers

> Speichere alle V1 Dateien so ab, dass sie nicht nochmal gerechnet werden müssen - also sowohl die Ausschnitte als auch die SEM
> Bilder mit mpp<2 auf die sollen dann nur noch zugegriffen werden.
>
> Nun möchte ich das mit dem neuen Glockenrenderer alle Bilder, die unter 2 Nanometer MPP haben, nochmal rekonstruiert werden.
> einmal mit V1 und mit V3. Diese Netze sollen abgespeichert und verglichen werden, nach Lage und Tiefe Anzahl der Fibrillen.
>
> Dann soll die Persistence length, die length, die fibrillen dichte und die Junction functionality bestimmt werden.
> Zudem soll es bei 3D den Hypopy die Hypopy Auswertung geben.
> Desweiteren, soll es dann zu der Diffusionssimmulation kommen einmal für nativen zustand, dann für L = 1.1 1.2 und 1.3
> es sollen die Partikelgrößen (3, 6, 12, 24, 35, 50, 70, 80 ) genutzt werden - natürlich abbrechen, wenn ein partikel stecken
> bleibt (deff/D0 = 0.001)
> Die Grafik mit Amsden Fit L=1 und L=1.3 soll aufgeführt werden.
> Zudem eine Grafik mit 35 und 50 in abhängigkeit mit Lambda mit den eingetragenen gemessenen werten als horizontale Linie.
>
> Gleiche bisherige .py skripte so an, dass sie nur noch auf dieser neuen Version laufen.
> also .py Skripte, die nicht mehr benötigt werden zum erstellen von Grafiken dürfen in den Ordner obsolete geschoben werden.
> Die reconstruction soll zwei pipelines haben, einmal v1 wird nun 'Torch Simmulation' genannt und v3 wird 'Gauss Simmulation'
> genannt aber V3 soll aber als standard sein.

Vorgeschichte am selben Tag: Glocke von V3 an V1 angeglichen (σ = 4,22 nm, k = 0; α = 1 bis 8 nm, 0 ab 10 nm;
`examples/Methodenteil_Bilder/glocke_v1_angleichen.py`, `glocke_v3_formel.tex`), Lagevergleich auf 013
(`lage_v1_v3_glocke.py`).

## Lesart (gesetzt, im Bericht genannt)

1. **V1 = Torch Simulation**: der Stäbchen-Renderer der Iteration 1 (Torch, Gauß-Strich, Tiefe z, Gesetz „lin“). Ausschnitte:
   `RECON_OUT` (Rekonstruktion_Iteration1, Seite 01). Ganze Bilder: die Batch-Pipeline `recon/pipeline.run_image`
   (`RECON_BATCH_OUT` = Rekonstruktion_Batch), die diesen Renderer auf das ganze Bild anwendet. Beides liegt schon gerechnet vor; es
   wird in ein Archiv kopiert (Prüfsummen, schreibgeschützt) und nur noch gelesen, nicht neu gerechnet.
2. **V3 = Gauss Simulation** (Standard): Verdeckungs-Renderer (`recon/occlusion_full.py`) mit der an V1 angeglichenen Glocke
   (`OCC_GLOCKE_*`), ganzes Bild, automatische Mittellinien, GPU. Tiefe aus s mit dem bisherigen Gesetz `OCC_Z_MAP`
   (z = −15,4 ln s; offene Frage vom selben Tag, ob das V1-Gesetz genommen werden soll).
3. **Bilder**: alle 20-mg/mL-CPT-Bilder der Auswahl mit Pixelgröße < 2 nm (`GD_MAX_PIXEL_NM`): 9 von 11
   (ohne 20mg_100nm_50kx_014, 5,4 nm/px, und 20mg_50nm_80kx_016, 3,4 nm/px).
4. **Vergleich V1/V3**: Lage (xy-Abstand zugeordneter Mittellinienpunkte, gefundener Anteil), Tiefe (Versatz, Steigung, Rangkorrelation),
   Anzahl der Fibrillen und Gesamtlänge.
5. **Kennwerte** beider Netze mit derselben Methode: Persistenzlänge (3D und 2D, Tangentenkorrelation, `recon/fibrils.persistence`),
   Fibrillenlänge, Fibrillendichte (Länge pro Volumen, Volumenanteil), Junction functionality (mittlerer Knotengrad wie
   `recon/report_batch.network_statistics`).
6. **HyPoPy 3D**: die Zustände der Diffusion (`sem013_expanded_diffusion.build_state`): HyPoPy-Schnitte (LT, EDM), 3D-Kavität, Hals.
7. **Diffusion**: λ = 1, 1,1, 1,2, 1,3; Partikel 3, 6, 12, 24, 35, 50, 70, 80 nm; Langzeit-BD wie `rechne_diffusion_lang.py`
   (0,3 s, σ 0,6 nm, 2048 Teilchen); Reihe eines Netzes und λ stoppt, sobald D_eff/D0 ≤ 0,001 oder kein perkolierender Porenraum.
   Beide Pipelines (Gauss zuerst).
8. **Abbildungen**: Amsden-Fit λ = 1 und 1,3; D_eff/D0 von 35 und 50 nm gegen λ mit den SPT-Messwerten als waagrechte Linien.
9. **Skripte**: neue Workflows in `scripts/netzwerke/`; nicht mehr benötigte, nach der Migration hinzugefügte Skripte nach
   `obsolete/` (außerhalb von `scripts/`). Die 52 migrierten Workflows sind durch die Migrationsverträge (Ledger, Tests) gebunden
   und bleiben, bis der Nutzer anders entscheidet.
