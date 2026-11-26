# PLAN — Hydrogel-Network-Simulation

## A28. Vereinfachung des Rod-Renderers und Refit, nur Bild 013 (2026-11-24)

Auftrag wörtlich und Lesart: docs/task_rod_renderer_simplification.md (Plan + Tab „Programmierauftrag“). Zwei neue Workflows, angehängt
(tests/fixtures/workflow_additions.json); Ausgabe ROD_OUT = OUTPUT_ROOT/rod_renderer_013.

- [x] Bibliothek: recon/rod_models.py (cylinder / gauss_moment / gauss_empirical / hybrid; Tiefe clamp/abs/free_asym; Korrekturen A4),
      recon/rod_protocol.py (Lauf aus YAML, Entscheidungsprotokoll, Laplace-z-Unsicherheit, Phase-C-Schleife), recon/rod_compare.py
      (Vergleich zweier Läufe, B1, Phase-C-Bericht); 9 Known-answer-Tests in test_validation.py bestanden.
- [x] Skripte scripts/reconstruction/rod_renderer_simplification.py (A1–C3) und rod_renderer_compare.py (compare.py <a> <b>).
- [x] Erste Läufe auf den handsegmentierten Ausschnitten 1–4 (OUTPUT_ROOT/rod_renderer_013): verworfen.
- [x] Nutzer 2026-11-25: immer die automatisch detektierten Fibrillen, das ganze Bild, GPU. Umgestellt: rod_protocol auf
      renderer_sparse (ImageFit, Laplace in Blöcken, Phase C auf dem ganzen Bild), rod_models.render_image, rod_compare ganzes Bild;
      ROD_LINES / ROD_BIN / ROD_DEVICE; Tests: Ganzbild = dicht, GPU = CPU, z in Unsicherheit + bitgleich, Phase C (10 bestanden).
- [x] Gesamtlauf A1–C3 auf dem ganzen Bild (OUTPUT_ROOT/rod_renderer_013_image, 1,5 h GPU): A3 egal (k an Grenze 0, max 0,65 nm,
      abs per BIC); B2 gauss_moment gegen A4 durchgefallen (669 Rods), aber gegen B4 (= Zylinder, gleicher Start/Aufwand) rms 0,27 nm,
      0 Rods über max(1 nm, σ_z), 2× schneller, 1/5 GPU-Speicher; gauss_empirical abweichend (rms 4,2 nm). λ driftet je Fortsetzung
      14,3 → 10,4 nm, Median z = 1,50 λ in allen Läufen (Bild legt nur z/λ fest). Phase C: 30/30 angenommen (Grenze erreicht, letzter
      ΔBIC 426), χ² −21 %, C1/C3 29 von 30 neuen Rods gleich. Nachgetragen: Vergleich B4/B2 und Abbildung lambda_drift (rod_compare).
- [x] Seite https://claude.ai/artifact/5pHKtsPPJtTZqVwyBaSbHh, lokal HTML_Seiten/22_rod_renderer_013.html. Testisolierung: Rod-Tests
      stellen die pixelabhängige Konfiguration wieder her (pipeline.set_pixel_size aus anderen Tests).
- [ ] Offen beim Nutzer: welcher Vergleich entscheidet B (gegen A4 oder bei gleichem Aufwand), λ festlegen oder z in λ berichten,
      Konvergenz statt Verkettung, Phase-C-Grenzen 30/60, ROD_DZ_LIMIT_NM, β = 1, k fest 0, Binning, L-BFGS/Laplace, A1-Kontrolle.

## A27. Detailauswertung SEM-Bilder und Diffusion durch das Netzwerk von 013 (2026-11-20)

Auftrag wörtlich und Lesart: docs/task_sem_resolution_diffusion.md. Zwei neue Workflows, angehängt (tests/fixtures/workflow_additions.json).

- [x] Bibliothek: hydrosim/registration.py (Registrierung über Vergrößerungen, Linienvergleich, projizierte Pore), hydrosim/slab.py
      (Fenster eines offenen Schichtausschnitts als periodische Spiegelbox); 7 Known-answer-Tests in test_validation.py bestanden.
- [x] Parameter am Ende von config.py (SEM_DETAIL_*, RES_*, D13_*); Prefix-Hash des Originals unverändert, Verträge append-only erweitert.
- [x] Skript 1 scripts/analysis/sem_crops_resolution.py (Example 3D, Ladder-Zoom, Auflösungsserie 013/011/019/017).
- [x] Skript 2 scripts/diffusion/sem013_expanded_diffusion.py (nativ 5/10 nm, Bisektion λ ∈ [1, 5] auf 35/50 nm → 0,13/0,07, HyPoPy 3D, n).
- [x] Läufe: Skript 1 (Rekonstruktion 019 / 017 neu, Registrierung alle 3 Paare, Recall 4,5 nm 0,91 / 0,21 / 0,06); Skript 2 (nativ ξ 8,2 nm
      vs HyPoPy-EDM 87 nm; Bisektion bis Klammer 0,0625, λ* = 1,365: D/D0 0,187 / 0,045, ξ 20,2 nm (gemessen 20,9), EDM 152 nm).
- [x] Ergebnisseite https://claude.ai/artifact/Xs2bY7qfgLjRZmcE7y8RWX, lokal HTML_Seiten/21_sem_detail_013.html; Suite 81 bestanden.
- [ ] Offen beim Nutzer: Fensterwahl/Spiegelbox, Bisektionsfunktion g (kein λ trifft 35 und 50 nm zugleich), Exponent mit 60 nm
      (vergleichbar mit der unkorrigierten Messung), CPT-Methode bei 5,4 / 13,5 nm/px.

## A26. Wissenschaftliche Workflow-Konsolidierung (2026-11-16)

Folgeauftrag: docs/task_phase3_consolidation.md (Zusammenfassung; vollständiger Wortlaut im Gespräch).

- [x] Branch refactor/scientific-workflows-phase3-20261116; vorhandene Änderungen erhalten; Referenz-ZIP/Hashes/Git-Diff extern gesichert.
- [x] 52 Varianten klassifiziert, individuelle funktionale Verträge, Risiken/Erhaltungsgründe und tatsächliche Aufrufe dokumentiert.
- [x] Drei Berichtsgruppen integriert: Partikel/Kapitel, kalibrierter/kompletter Würfel, finale/gepoolte Joint-Auswertung. 50 -> 47 Startdateien; sechs Varianten erhalten, alte Dateien erst nach Regression entfernt.
- [x] Sechs echte Alt-Neu-Plot-/Tabellenvergleiche bestanden; keine numerischen Stubs; gleiche Inputhashes; getrennte Ausgabe; PDF-Bytes nicht verglichen.
- [x] Bekannte Histogrammantwort vor Verwendung bestanden; zehn neue portable Quell-/Profil-/Prozessverträge bestanden. Pipeline sechs Prozesse, letzter explizit report.py --mode final.
- [x] Abschließende volle Suite: 74 bestanden, 11 Warnungen, 260.89 s; Editable/pip check/Wheel/sdist/isolierter Wheel-Import bestanden. Grenzen und Fehlversuche im WORKFLOW_REGRESSION_REPORT.md.
- [x] Nicht abgesicherte compute-/GUI-/historische Varianten erhalten; keine Modell-/Default-/Konfigurations- oder Produktionscache-Umstellung.
- [ ] Offen: Lizenz/Rechte und Bereitstellung externer Integrationen; frische private/GPU-Gesamtworkflows nicht durch portable CI ersetzt.

## A25. Phase 3 – Bestandsaufnahme, Abschnitt 1 abgeschlossen (2026-11-16)

Historischer Zwischenstand; Folgeauftrag und Umsetzung stehen oben unter A26.

Auftrag wörtlich: docs/task_phase3_inventory.md; übermittelter Text endet nach Abschnitt 1. Bericht und vollständiges Ist-Inventar: docs/phase3_2026-11-16/report.md, workflow_overview.md, workflow_inventory.md/json, dependencies.md, dataflows.md, path_bindings.md.

- [x] Alle 113 aktuellen Python-Dateien per AST eingelesen; 50 Studien-Startdateien, 52 Varianten plus ein separates Beispielskript. Alle 52 bisherigen Migrationszuordnungen auf tatsächlich vorhandene Datei-/Funktionspaare geprüft.
- [x] 340 Definitionen in den Startskripten, direkte Config-Parameter und Globals, 385 lokale/globale Pfadbindungen, I/O-/Formatsignale sowie 47 Bibliotheksmodule mit delegierter I/O-Evidenz erfasst. Import-/Callkandidaten und echte sechs Subprozessschritte getrennt dokumentiert.
- [x] Angefragte Dateien TARGET_ARCHITECTURE.md, MIGRATION_PLAN.md und REFACTORING_REPORT.md existieren nicht; vorhandenen Architekturentwurf, Audit/Funktionsinventar, Migrationsbericht, JSON-/MD-Bilanz, pyproject und Referenz-Fixtures als Quellen verwendet. Historische Zählungen von aktuellen unterschieden.
- [x] Heutige vollständige Suite tatsächlich: **63 bestanden, 11 Warnungen, keine übersprungenen Tests, 297,48 s**. Log/XML extern unter OUTPUT_ROOT/workflow_inventory_20261116. Keine Produktionsläufe.
- [x] Relevante Verträge bestätigt: Batch pro Bild spawn-Prozess; aktueller Kalibrierer schreibt Seg2, Ganzbild liest ausdrücklich historische RECON_OUT-Caches; network_statistics_20mg.json wird nicht vom Batch-main erzeugt; sem_joint_summary berechnet zusätzliche gepoolte Skalenfits. Kein Verhalten eigenmächtig geändert.
- [x] Keine Python-Datei, numerischen Parameter oder bisherigen Test-/Referenz-Fixtures verändert; Quellhashes für den Folgeschritt gesichert.
- [ ] Weitere Phase-3-Konsolidierung: noch nicht umgesetzt. Abschnitt 1 ist die aktuelle abgearbeitete Detailanforderung; 12–15 Einstiege bleiben Orientierung, wissenschaftliche Varianten/Prozess-/Cacheverträge gehen vor. Weitere Vorgaben wurden optional angefragt.



## A24. Kontrollierte Migration – Basis validiert, weitere Konsolidierung offen (2026-11-15)

Auftrag: docs/task_controlled_migration.md. Vollständige Bilanz und tatsächlich ausgeführte Prüfungen: docs/migration_2026-11-15/report.md, migration_ledger.md und validation_results.json.

- [x] Aktuellen uncommitteten Referenzstand inklusive vorhandener Änderungen extern gesichert; 113 ursprüngliche Python-Dateien mit SHA-256 dokumentiert. Baseline tatsächlich 58 bestanden / 11 Warnungen / 323,77 s.
- [x] pyproject/Extras/fehlende direkte Abhängigkeiten ergänzt; editable Installation vor/nach src bestanden; pip check bestanden. Keine wissenschaftlichen Dependencies aktualisiert.
- [x] Bibliothek nach src/hydrosim verschoben, Importnamen und Klassenidentitäten erhalten; 46 Python-Dateien bytegleich, einzige Infrastruktur-Ausnahme config.REPO_ROOT dokumentiert; übriger Config-AST unverändert. Nach src: 58 bestanden / 11 Warnungen / 314,76 s.
- [x] Alte synthetische Network/Rod/Crop/Scene-Pickles geladen; anfangs 52, abschließend 50 Modul-/Dateiimporte geprüft. Ursprüngliche Daten-/Ergebniswege unverändert.
- [x] Zwei Workflowpaare physisch konsolidiert: threshold_rule_sensitivity.main → threshold_user_rule.run_sensitivity; expansion_z_diffusion.main → expansion_diffusion.run_z. Beide Varianten explizit per Umgebungsvariable wählbar. Alle 52 Workflows in 50 Startdateien erhalten; alle 113 ursprünglichen Dateien vollständig zugeordnet. Keine Weiterleitungen.
- [x] Identische lokale xi-Ergebnisprojektionen in bestehendem expansion_diffusion.py geteilt; keine neue Mathematik und kein neues Hilfsmodul. Drei synthetische Original/Neu-Workflowvergleiche bestanden; explizite AST-/Fixturedeltas dokumentiert.
- [x] Abschlusssuite tatsächlich 63 bestanden / 11 Warnungen / keine übersprungenen Tests / 268,73 s. Fünf Paketverträge danach für normalen Wheel-Import angepasst und erneut bestanden; zusätzlich fünf Verträge mit tatsächlichem Wheel bestanden.
- [x] Wheel und sdist gebaut, außerhalb Checkout importiert, vorherige Pickles geladen; datenunabhängiges Beispiel ausgeführt; portable CI eingerichtet (noch nicht auf GitHub ausgeführt). Keine Veröffentlichung.
- [x] Ein variierender dF-Diagnosewert im unveränderten iterativen GPU-Fit auch bei zwei Wiederholungen belegt; Assertions/keep/Tiefentoleranz bestanden. Kein Nachweis bitweiser Reproduzierbarkeit; Details im Bericht.
- [ ] Früheren Entwurf 52→15 vollständig umsetzen: in diesem Durchgang nur zwei unabhängig belegte Paare konsolidiert; gekoppelte Skripte nicht pauschal zusammenwerfen.
- [ ] Lizenz/Rechte, veröffentlichbare Versionen der read-only Integrationen, frische Installation/Plattformmatrix und Daten-/Cachevoraussetzungen abschließend klären. Keine Modelländerung, Renderer-Umstellung, Cache-Neuberechnung oder historische Löschung durchgeführt.

Nächster technischer Schritt: weitere Konsolidierungen einzeln mit Original/Neu-Ablaufvertrag und Prozess-/Gerätezustandsprüfung durchführen. Modelle, Optimierung und Parameter bleiben separate wissenschaftliche Arbeitsschritte.

## A23. Umfassendes Repository-Audit (2026-11-15)

Aktueller Auftrag: umfassende Analyse, ausschließlich Dokumentation; übermittelter Prompt endet im letzten Satz. Bericht: [docs/audit_2026-11-15/report.md](docs/audit_2026-11-15/report.md).

- [x] 113 Python-Dateien vollständig gelesen, 52 Datei-Einstiege, keine Notebooks; vollständiges lexikalisches Inventar, Import-/Call-/I/O-Kandidaten und SHA-256 dokumentiert.
- [x] Architektur, Installationslücken, wissenschaftliche Varianten, Redundanzen und Migrationsrisiken bewertet; alle 113 Dateien einem Ziel zugeordnet.
- [x] Keine Python-Dateien, Parameter, Tests, Ergebnisdaten oder Fremdrepositories verändert.
- [ ] pytest/Ruff/Vulture/Python-AST und Laufzeit-/Coverageprüfung: Prozessstarts mit Zugriff verweigert bzw. spawn EPERM technisch gesperrt. Historische 58 bestandene Tests nicht erneut bestätigt.
- [ ] Fachliche Entscheidungen zu Lizenz, optionalen Zweigen, Eichungsfehlern, Exponenten-Identifizierbarkeit, Unsicherheiten und Randbedingungen; Details im Bericht. Keine Migration oder Löschung freigegeben.



Aktuell (2026-11-15): **A22 Anwendungsbezogene Skriptstruktur – Vorschlag zur Nutzerprüfung**, Auftrag docs/task_three_folder_proposal.md.
Nur Analyse und konkreter Vorschlag: drei Hauptanwendungen mit 5/3/4 Startskripten und ein Sammelbereich mit bis zu 3 Zusatzanwendungen; Bibliotheksmodule separat. Vollständige Zuordnung aller 52 bestehenden Startskripte und ihrer Funktionen: docs/proposal_application_layout.md. Keine Rechenfunktionen oder Startskripte geändert/gelöscht.

Arbeitsplan für den nächsten Agenten in diesem Repo. Zuerst lesen: `AGENTS.md` (Regeln), dann diesen
Plan, dann docs/task_three_folder_proposal.md (wörtlicher Auftrag der aktuellen Vorschlagsaufgabe).
Stand: 2026-11-15 (anwendungsbezogener Vorschlag, A22). Sprache mit dem Nutzer: Deutsch.

---

## A. Aktive Aufgabe: SEM-Renderer für Stäbchen, Iteration 1

### A.0 Schritt 0, erledigt (Befund)

Ordner `E:\Daten Promotion Sicherung\SEM\CPT\Ausschnitte_Segmentiert` (nur lesen):

| Datei | Größe (B × H) | Lage im Original (x, y) | Polylinien |
|---|---|---|---|
| `20mg_50nm_500kx_013-1.tif` | 124 × 66 | (1137, 223) | 2 Stäbchen + 3 kurze Randstücke |
| `20mg_50nm_500kx_013-2.tif` | 76 × 76 | (1029, 30) | 1 Stäbchen |
| `20mg_50nm_500kx_013-3.tif` | 66 × 162 | (1404, 816) | 2 Stäbchen + 1 Randstück |
| `20mg_50nm_500kx_013-4.tif` | 144 × 168 | (768, 180) | **ca. 10 Stäbchen** (12 Polylinien) |

- 4 TIFF, uint16, einkanalig, ImageJ 1.54p. Keine Maskenbilder. Die Segmentierung liegt als
  ImageJ-Overlay-Polylinien in den Dateien (lesen mit `roifile.roiread`). Die letzte ROI ist jeweils
  die aktive ROI und doppelt (Farbe `00000000`): deduplizieren.
- Koordinaten: ImageJ-Polylinien in Pixel-Ecken-Koordinaten; Pixelzentrum von Index i liegt bei
  i + 0.5, also Array-Koordinate = ROI-Koordinate − 0.5.
- Keine Kalibrierung in den Ausschnitten („192 px/inch“ ist Bildschirm-DPI). Kalibrierung aus dem
  Original `E:\Daten Promotion Sicherung\SEM\Auswertungsbilder\CPT\20mg_50nm_500kx_013.tif` (FEI):
  Pixel 0.539583 nm, 2 kV, Detektor T1 (Modus A+B), WD 4.17 mm, 12.5 pA, Dwell 5 µs.
- Alle Ausschnitte sind pixelgenaue Kopien des Originals (Lage per Template-Matching, NCC = 1.0).
  Ausnahme Ausschnitt 1: 189 Pixel = 63406 sind eine eingebrannte ROI-Linie; diese Pixel im Fit
  maskieren (Datei nicht verändern).
- Weil alle Ausschnitte aus demselben Bild stammen (gleiche Aufnahme, gleicher Detektor), teilen sie
  einen globalen Renderer. Die z-Werte lassen sich über Ausschnitte hinweg auf eine gemeinsame
  Referenz beziehen (Wunsch des Nutzers: „ein Ausschnitt liegt weiter vorne als ein anderer“).
- XY-Mittellinie: Polylinien-Stützpunkte → Bogenlängen-Parametrisierung → Resampling alle 0.5 px
  (linear; optional später Glättungsspline). Randstücke mit 2–3 Punkten sind Stäbchen, die nur
  angeschnitten im Ausschnitt liegen.

### A.1 OFFEN: Rückfrage an den Nutzer (Stop-Bedingung „mehr als 2 Stäbchen“)

Ausschnitt 4 enthält ca. 10 Stäbchen; Ausschnitte 1 und 3 enthalten neben 2 Stäbchen kurze
Randstücke. Laut Auftrag stoppen und fragen. Die Antwort des Nutzers hier eintragen, bevor gefittet
wird:

- Ausschnitt 4: (a) auslassen, (b) nur als Test-Ausschnitt nach der Kalibrierung, (c) alle Stäbchen
  fitten (der Renderer kann N Stäbchen), (d) nur 2 ausgewählte fitten, Rest maskieren.
- Randstücke in 1 und 3: (a) als eigene Stäbchen mit z-Profil mitfitten, (b) mit konstantem z
  mitrendern, (c) Umgebung maskieren.
- Antwort des Nutzers (2026-10-12, wörtlich):
  - Ausschnitt 4: „(a) weglassen, erstmal – aber dann hinzunehmen – nicht von den weiteren
    Graustufen ablenken lassen; (b) nur nach der Kalibrierung als Test verwenden, ja gute Idee;
    (c) alle Stäbchen mitfitten (der Renderer schafft beliebig viele), ja tu das; (d) nur 2
    ausgewählte fitten und den Rest maskieren. erste Iteration dann weiter“
  - Randstücke in 1 und 3: „(a) als eigene Stäbchen mitfitten, ja; (b) nein; (c) nein“
- Umsetzung (Lesart des Agenten, gestuft):
  1. Kalibrierung (Wechselschleife, Kreuzvalidierung) nur auf Ausschnitten 1–3; Ausschnitt 4 bleibt
     dabei draußen.
  2. Danach Ausschnitt 4 als Test bei festem Renderer, Stufe 4a: 2 ausgewählte Stäbchen fitten, Rest
     maskieren.
  3. Stufe 4b: alle Stäbchen in Ausschnitt 4 fitten (Renderer weiter fest), Test-Score berichten.
  4. Randstücke in 1 und 3 sind eigene Stäbchen mit z-Profil; wegen ihrer Kürze nur Offset und
     Neigung (2 Knoten) statt 3–4 Knoten.

### A.2 Design (umgesetzt, Abweichungen vom ersten Vorschlag begründet)

Code in `hydrosim/recon/` (data, model, renderer, score, optimize, report, report_text), Hauptskript
`scripts/reconstruction/sem_rod_calibration_iter1.py` (Stufen gecacht in `<RECON_OUT>/cache`, Cache löschen = neu
rechnen). Parameter in `config.py`, Abschnitt „SEM rod renderer, iteration 1“. Ausgaben nur nach
`E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Iteration1`.

Befunde, die das Design geändert haben:
- Pixelwerte kommen aus dem Original; die 189 eingebrannten Pixel in Ausschnitt 1 sind dort normal,
  also keine Maske nötig.
- Detektor T1 steht laut FEI-Metadaten auf Signal „BSE“.
- Zylinder-Querschnitt (Radius r, Profil (1 − (t/r)²)^(β/2), Flanken mit eigener Tiefe gedämpft)
  verworfen: β lief gegen ∞ (Gauß-Linie), bei festem β fiel λ auf 0.2–1.8 nm, weil Tiefe und
  Profilform vermischt wurden. Jetzt Gauß-Strich (Startidee des Auftrags): Deckkraft
  α = exp(−d²/2σ²), Emission A(z)·α, σ² = σ0² + (k z)², „over“-Komposition nach Tiefe, Hintergrund b
  pro Ausschnitt, zensierter Mittelwert (Detektor schneidet bei 0 ab).
- **Exakte Symmetrie** (z, λ, k) → (c z, c λ, k/c): Helligkeit und Breite legen nur τ = z/λ fest.
  Mit freiem γ ist auch das Potenzgesetz bei festem D praktisch entartet (Skala im Test um 0.4–1.7×
  daneben). Deshalb ist die Skala fest: „exp“ mit λ = 33/ln 10 = 14.33 nm (PROPOSED), „lin“ = sem.py-Gesetz
  (D = 33 nm, γ = 1). Gewählt wird per Kreuzvalidierung. z in nm ist bedingt auf die Skala.
- Die reine Wechselschleife konvergiert im fast entarteten Tal sehr langsam, daher endet jede Runde
  mit einem gemeinsamen Polierschritt.
- CPU statt GPU (kleine Bilder; auf der GPU dominieren die Kernel-Starts).
- Score: Querprofil-χ² (4-nm-Abschnitte × 1 px, Detektorrauschen) + 10·(1 − NCC) + 5·(1 − G) +
  WLC-Prior (Lp/2)∫z''² (Lp = 500 nm). Unsicherheiten: Hessian × reduziertes χ², Profil-Likelihoods,
  Renderer-Ziehungen für Ausschnitt 4. Sterische Untergrenze der Skala an Kreuzungen.
- Stufe 4a: Stäbchen 4-R6 und 4-R0 (größte nicht überlappte Länge unter den Stäbchen ≥ 25 nm); Pixel
  näher als 9 nm an anderen Stäbchen sind maskiert (71 % der Pixel).

### A.3 Schritte

- [x] Schritt 0: Ordner analysiert (siehe A.0)
- [x] Antwort auf A.1 eingetragen (2026-10-12)
- [x] `recon/data.py` (Overlay-Abbildung erzeugt das Hauptskript)
- [x] `recon/model.py`, `recon/renderer.py` + Tests mit synthetischen Stäbchen bekannter Tiefe
      (19/19 Tests bestanden, 2026-10-12)
- [x] `recon/score.py`, `recon/optimize.py`, `recon/report.py`, Hauptskript
- [x] Hauptlauf 2026-10-12 (ca. 30 min CPU), Ausgaben in `Rekonstruktion_Iteration1`: report.md,
      crop_1/2/3/4a/4b.png|pdf|json, profiles_*.png, cross_validation.pdf, profile_likelihood.pdf,
      model3d.json, viewer_3d.html, run_log.txt, code/
- [x] Abschluss-Ansicht als Artifact: https://claude.ai/artifact/Br67CvjDEH7f7bbyZhCKAy
      (Kopie `viewer_3d.html` im Ausgabeordner; Erzeugung: Daten-Bündel + Vorlage, siehe Sitzung)
- [ ] Antworten des Nutzers auf die offenen Punkte (A.4) abwarten, dann Iteration 2

### A.4 Ergebnis Iteration 1 (Kurzfassung, Details in report.md)

- Gauß-Strich, Gesetz „lin“ (sem.py, D = 33 nm) per Kreuzvalidierung knapp vor „exp“ (Test-S 13.6
  vs. 14.1). Renderer: A0 = 48 800 counts, σ0 = 4.22 ± 0.05 nm, k ≈ 0 (≤ 0.016): Breite wächst nicht
  mit der Tiefe, das z-Signal ist nur die Helligkeit.
- Scores S (≈ 1 bei perfektem Modell): Training 10.1 / 10.7 / 14.8, LOCO-Test 13.9 / 11.6 / 15.3,
  4a 6.1, 4b 23.1. Reduziertes χ² 11: systematische Modellfehler dominieren.
- Tiefenskala nicht bestimmbar (exakte Symmetrie; Profil mit mitskaliertem τ = reiner Prior).
  Sterische Prüfung an echten Kreuzungen verlangt Skala ≥ 50–140 nm, falls die Kreuzungen frei sind.
- Robust: Ausschnitte 2, 3 (LOCO-Δz ≤ 0.2 nm), 4a ↔ 4b (≤ 0.4 nm). Nicht robust: Ausschnitt 1
  (nicht segmentierte helle Struktur links; LOCO-Δz bis 31 nm; Referenz z = 0 liegt dort auf 1-R4).
- Seitliche Verschiebung der Mittellinien (Sensitivität): bis 2 nm, Δz bis 3.7 nm, S in 1: 10.1 → 8.2.

Offene Entscheidungen (an den Nutzer gestellt):
1. Tiefenskala: D = 33 nm als Konvention, aus Kreuzungen eichen, oder Kippserienpaar aufnehmen?
2. Helligkeitsgesetz lin (gewählt) vs. exp.
3. Ausschnitt 1 behalten, nachsegmentieren oder ersetzen?
4. Referenz z = 0: hellstes Stäbchen oder ein festes, isoliertes Stäbchen (z. B. 2-R0)?
5. Score-Gewichte 10 / 5 und Lp = 500 nm (VORSCHLÄGE).
6. Iteration 2: Reihenfolge von XY-Freigabe, Breite pro Stäbchen, Behandlung heller Nachbarstrukturen.

Pakete: `roifile` (ROIs lesen, bereits installiert). Weitere nur bei Bedarf, im Report nennen.

---

## A2. Aktive Aufgabe: Gesamtbild (Auftrag `docs/task_sem_rod_full_image.md`, 2026-10-12)

Erledigt (2026-10-12), Ausgaben in `E:\Daten Promotion Sicherung\SEM\CPT\Rekonstruktion_Gesamtbild`
(report.md, centrelines.png, depth_map.png, measured_simulated_residual.png, depth_distribution.pdf,
compare_iteration1.pdf|json, rods.json|csv, viewer_3d.html), Übersicht als Artifact:
https://claude.ai/artifact/HjQSsTCvdRDSiGQP36dnEQ

- Mittellinien automatisch (`recon/centerlines.py`): Hessian-Grat, Rausch-Schwelle, Steger-NMS, Skelett,
  Knoten zusammenfassen, geradeaus über Kreuzungen verbinden, an Knicken trennen, Lücken unter hellen
  Fasern überbrücken. 775 Stäbchen, 33.8 µm, Median 30 nm; 75 % deiner manuellen Linien abgedeckt.
- Sparse-Renderer (`recon/sparse.py`, GPU) = dichter Renderer (Test), Renderer aus Iteration 1 fest, glattes
  Hintergrundgitter (52 nm). S = 26.1 (Ausschnitt 4b: 23.1), reduziertes χ² 25.
- Vergleich mit Iteration 1 entlang der manuellen Stäbe: RMS 0.3–2.4 nm je Ausschnitt.
- Tiefenkonvention: unter der obersten Faserlage (1-%-Quantil), D = 33 nm ab dort (exakte Umrechnung).
  50 % der Faserlänge in den obersten ~16 nm, 90 % in ~28 nm. 17 % der Länge heller als die Kalibrierung
  (extrapoliert). 7 Stäbchen an der Sichtbarkeitsgrenze (Modellschwäche: Deckkraft ohne Signal).
- Kacheln (Nutzer: „25 oder 40 Kacheln“ → 24 × 256 px + 64 px Rand, `recon/tiles.py`): z wie global
  (|Δz| Median 0.02 nm), aber nur 1.4× schneller (935 vs. 1289 s); CPU-parallel langsamer. Kosten liegen in
  den L-BFGS-Iterationen und Überlappungspaaren (jetzt bis 15 nm, Fehler ≤ 83 counts, getestet).

Offen (an den Nutzer gestellt): Modellkorrektur z ≤ D ohne Deckkraft; Renderer am Gesamtbild nachkalibrieren
(Kreuzvalidierung über Kacheln); Tiefenkonvention; längere Fibrillen (Verbinden nach Persistenz);
Anbindung an die Netzwerksimulation (Tiefenverteilung als Messgröße). Speed: Hintergrund der Kacheln
übernehmen, bessere Startwerte, Kacheln gebündelt auf der GPU.

## A3. Gesamtbild nachkalibriert + alle CPT-Bilder (2026-10-12)

Antworten des Nutzers: `docs/task_sem_rod_full_image.md` (Ende), Batch-Auftrag `docs/task_sem_rod_batch.md`.
Entscheidungen: Modellkorrektur (unter D keine Deckkraft, dunkle Grate verwerfen); Renderer am Gesamtbild
nachkalibrieren; Kacheln ~25–40 pro Bild (24 × 256 px); **echte Faserdicke 9 nm** für die Tiefenskala
(`RECON_FIBRIL_THICKNESS_NM`, die scheinbare Breite 14–23 nm enthält Unschärfe).

013 ausführlich (`scripts/reconstruction/sem_rod_full_recalibration.py`, Ausgaben `Rekonstruktion_Gesamtbild/recalibration`):
- Schachbrett-Kreuzvalidierung: neuer Renderer besser als Iteration 1 (Test-S 13.31 vs 13.72, 12.53 vs 12.99),
  beide Hälften gleich (A0 45.1k/45.0k, σ0 5.45/5.30 nm). Final S = 14.3 (vorher 26.1), 704 Stäbchen.
- Breite pro Stäbchen (begrenzt auf ×0.5–×2), Sichtbarkeitsgrenze, Aussortieren.
- Tiefenskala aus 168 X-Kreuzungen (Mischmodell `recon/scale.py`): mit 9 nm D_vis = 85 nm (73–110).
- Fibrillen (`recon/fibrils.py`): Verbinden nach Richtung + Tiefe, wenige Verbindungen (Enden meist an
  Kontakten in anderer Tiefe); Persistenzlänge mit Achsenabschnitt-Fit 56 nm (3D), 76 nm (2D).

Batch (`scripts/reconstruction/sem_rod_batch.py`, `recon/pipeline.py`, Ausgaben `Rekonstruktion_Batch`): 16 TIFF; Pixel-Parameter
aus nm; Renderer pro Bild; Übersicht `report.md`, `summary.csv`, `depth_occupancy_and_tilt.png`,
`network_statistics_20mg.json`; Seite https://claude.ai/artifact/RudZsuAtT2LQ7CjFd49ks2.
- 20 mg/mL, BSE, Pixel ≤ 0.77 nm (7 Bilder), Mittel ± SD: Faser 1.26 ± 0.30 µm/µm³ im Kern (φ 8.0 ± 1.9 %),
  Maschenweite 29 ± 4 nm, Abschnittslänge 32 ± 1 nm, Fibrillen-Median 63 nm, Lp 54 ± 4 nm (3D) / 75 ± 6 (2D),
  76 % der Enden verknüpft, Koordination 3.2, 15 ± 1 Kontakte/µm Faser, 40 % der X-Kreuzungen berühren sich.
  D_vis 55–117 nm. Neigung der Stäbchen Median 11–22°, Tiefenbesetzung glockenförmig (Max bei 0.4–0.5 D_vis).
- 42 mg/mL nur grobe Pixel/SE: Dichte unterschätzt (Erkennung), nicht vergleichbar. SE-Bilder: Gesetz ungeprüft.
- Behobene Fehler: O(n²) Lückensuche (KD-Baum), Stern-Artefakte (Knoten-Merge begrenzt), negative Varianz
  (Untergrenze), NaN im Fit (Schutz), NaN-Startwerte bei groben Pixeln.

Offen (an den Nutzer gestellt):
- Neigung begrenzen (Prior gegen steile z-Steigung)? Helligkeitsschwankungen werden teils als Neigung gelesen.
- 3D-Würfel: Netzwerkgenerator auf die 20-mg-Statistik kalibrieren, SEM-Rückprobe; Mechanik als Balkennetz
  in Python (nicht Fusion; Fusion nur für das gedruckte Makromodell). Entscheidungen: Zustand (trocken /
  zurückgequollen auf 1.48 %), Steifigkeit vs. Bruch, Fibrillen-E-Modul und Knotenart, Rheologiedaten?
- Bestätigung, dass die 3D-Ansicht der Serienseite lädt.

## A4. Aktiv: Netzwerk aus den SEM-Kennzahlen, dann ursprünglicher Plan (2026-10-12)

Auftrag: `docs/task_network_from_sem.md`. Annahme des Nutzers: kein Quellen, kein Schrumpfen (SEM-Netz = Gel-Netz).
HTML-Seiten: Serie https://claude.ai/artifact/RudZsuAtT2LQ7CjFd49ks2, Netzwerk 20 mg
https://claude.ai/artifact/4XcKBMJTyZN5pr2Q8RpiU8 (3D-Poren: `scripts/pores/sem_rod_pores3d.py`, Mittel 37 ± 7 nm,
HyPoPy lose 33 ± 5, restriktiv 18 ± 3 nm).

Schritte:
- [x] Synthetisches SEM eines Generator-Netzes mit dem kalibrierten Renderer → Rekonstruktion → Vergleich
      mit der Wahrheit (`scripts/validation/sem_synthetic_check.py`, `hydrosim/recon/synthetic.py`, `truthcheck.py`).
      Tiefenskala stimmt (D_vis 81 statt 83 nm). Lp-Schätzer stark gestaucht, aber monoton (siehe Kalibrierung).
- [x] Würfel auf Wunsch des Nutzers (statt Kalibrier-Sweeps): `scripts/networks/cube_measured.py`, φ 8 %, d 9 nm,
      Lp 300 nm (PROPOSED), Kante 300 nm, isotrop. Ganzer Ablauf: Poren 3D (Mittel 46 nm, Engstelle 43 nm),
      Druckprüfung (48 Teile, 93,9 % zusammenhängend, 47 lose = 6,1 % = abgeschnittene Enden; STL „connected“),
      BD-Diffusion (D/D0 0,64 bei 5 nm, 0,43 bei 10, 0,19 bei 20, 0,013 bei 40, ~0 ab 50 nm),
      simuliertes SEM + Rekonstruktion: Abschnittslänge, Koordination, Lp wie gemessen; Dichte, Kontakte,
      verknüpfte Enden, X-Berührungen zu niedrig. Recall der Rekonstruktion 47 %.
      HTML: https://claude.ai/artifact/Vis4eZ7qCQt17Gg3kbKj3Y (Kopie in `OUTPUT_ROOT/measured_20mg/`).
- [x] Generator kalibriert (2026-10-12/13, `scripts/networks/cube_calibration.py`, Ergebnisse `OUTPUT_ROOT/cube_calibration`):
      5 Punkte im 300-nm-Würfel (Bild 3 × 2 gekachelt), 3 im Block 900 × 600 × 300 nm (`CUBE_CAL_BOX_NM`, keine
      Wiederholung). φ ≈ 0,10 (gemessene Kerndichte / mittlere Dichte pro φ). Haftung an Kreuzungen
      (`network.adhere_crossings`, getestet) bei 5 nm ohne Nutzen, bei 10 nm schlechter (Fasern verschmelzen im
      Bild) → aus. Lp: rekonstruierte Lp3d 53/59/67 nm bei wahr 300/600/1000 → gemessen 57 ≈ 450 nm (PROPOSED).
      Sichtbare Faserlänge ~50 nm in allen Netzen (Konturlänge 600 nm): Schicht/Erkennung, nicht echte Länge.
      Streuung einzelner simulierter Bilder ≈ Streuung der echten Bilder.
- [x] Schwellenregel des Nutzers (`segmentation.rule_mask`/`hypopy_by_rule`, getestet), gemessen mit
      rekonstruierten Achsen: restriktiv 40 ± 6 nm (Porenanteil 0,54), locker 267 ± 126 nm (0,96) bei erster
      Schicht 9 nm; Empfindlichkeit (`scripts/pores/threshold_rule_sensitivity.py`): 18 nm → 123, 27 → 72, 36 → 53 nm.
- [x] Würfel `measured_20mg_cal` (φ 0,10, Lp 450 PROPOSED, ohne Haftung, D_vis 85): Poren 3D 41 nm (Engstelle 40),
      Druck 97,9 % zusammenhängend, 26 lose Teile (2,1 %), D/D0 0,59 (5 nm), 0,37 (10), 0,12 (20), 0,005 (40).
      SEM → Rekonstruktion: alle Kennzahlen innerhalb 2 sd außer Abschnittslänge 35 (32 ± 1) und Arme/Knoten
      3,05 (3,24 ± 0,08). HyPoPy nach Regel: restriktiv 40,8 nm (gemessen 40 ± 6), Porenanteil 0,63 (0,54).
      HTML Version 2: https://claude.ai/artifact/Vis4eZ7qCQt17Gg3kbKj3Y (Kopie in `OUTPUT_ROOT/measured_20mg_cal/`).
- Befund: Bei wahrer D_vis 85 nm schätzt die Rekonstruktion bei φ ≈ 0,10 nur ~65 nm (55–81); gemessen 81 ± 21 →
  echte sichtbare Tiefe eher ~105 nm. Frage an den Nutzer.
- [ ] Offen: Frage 4 (größerer SEM-Block) unbeantwortet; für die Kalibrierung wurde der Block benutzt.
- [ ] Ursprünglicher Plan: Abbildungen (`figures.py`), README.
- Nicht weiter verfolgen (Nutzer, 2026-10-13): 42 mg/mL („uninteressant“). Nur 20 mg/mL.
- Danach (Vorschlag, nicht freigegeben): Vergleich D/D0 mit den SPT-Messungen (Speicherort und Teilchengrößen
  vom Nutzer nötig); Unsicherheit über φ, Lp und mehrere Netze; Steifigkeit grob hier, Festigkeit in Fusion.
- Entschieden 2026-10-12: φ wie die trocken gemessene Probe; Kontaktregeln dürfen sich ändern; Schwellenregel
  (restriktiv = Durchstichporen, locker = nur erste Faserschicht fest); sichtbare Tiefe 85 nm.
- Entschieden 2026-10-13 (`docs/task_network_from_sem.md`): Lp 450 nm; SEM-Schicht 60 nm (~3 Faserschichten),
  sichtbare Tiefe 60 nm; Schwellen: restriktiv keine Faser in 60 nm, locker nur erste der 3 Schichten (20 nm,
  Lesart); rekonstruierte Achsen: Regeltiefen relativ zur rekonstruierten sichtbaren Tiefe (alle / oberes Drittel).
- [x] Kalibrierung bei 60 nm (Block): φ 0,10 / 0,12 / 0,115 → Kerndichte 946 / 1380 / 1540 (gemessen 1259 ± 298);
      φ 0,115 Score 0,78, alle Kennzahlen innerhalb 1,6 sd. Gemessen nach der Regel (relative Tiefen):
      HyPoPy restriktiv 41 ± 8 nm (Porenanteil 0,55), locker 65 ± 12 nm (0,77). Block φ 0,115: 35 / 46 nm.
- [x] Würfel `measured_20mg_D60` (φ 0,115, Lp 450, D 60): Poren 3D 37 nm (gemessene sichtbare Schicht 37 ± 7),
      Engstelle 35 nm; D/D0 0,54 (5 nm), 0,31 (10), 0,09 (20), 0,001 (40); HyPoPy-Regel 38 / 53 nm.
      Rekonstruierte sichtbare Tiefe 79 nm bei wahren 60 (bei wahren 85: ~65) → Tiefenskala bildmodellgebunden.
- [x] Druckwürfel φ 0,115 (`cube_print.py`): 200 mm, Faser 4 ± 0,33 mm, 99,3 % zusammenhängend, 55 lose Randstücke,
      je ~12,4 Mio. Dreiecke; `OUTPUT_ROOT/print_200mm/*phi0.115*`, Vorversion φ 0,10 in `phi0.10_vorversion/`.
- [x] SPT-Vergleich (`scripts/diffusion/spt_comparison.py`, Messung read-only): gemessen D/D0 0,178 ± 0,032 (35 nm) und
      0,095 ± 0,015 (50 nm); Simulation bei φ 11,5 %: ~0,005 / 0. φ-Scan: passend φ 3,9 % (35 nm) / 3,1 % (50 nm).
      → Widerspruch zu „kein Quellen/Schrumpfen“: SEM-Netz ~3,3× dichter (Volumen), Faser nass ~40 % Protein.
      Entscheidung beim Nutzer.
- [x] Abbildungen + Arbeitsmappe (`scripts/figures/figures_cube.py`, `OUTPUT_ROOT/figures_cube`, `hydrogel_cube_results.xlsx`), README.
- [x] Unsicherheit (`scripts/diffusion/cube_uncertainty.py`): 3 Seeds → Poren 37,0 ± 0,2 nm, Engstelle 34,5 ± 0,5 nm,
      D/D0(10 nm) 0,313 ± 0,004; mit φ 0,105–0,125 und Lp 250–900: Poren 34–39 nm, D/D0(35 nm) ≤ 0,006.
      Der Widerspruch zur SPT-Messung (0,18) ist also robust. Lose Druckteile: alle 55 berühren eine Fläche (geprüft).
- [x] HTML Version 3: https://claude.ai/artifact/Vis4eZ7qCQt17Gg3kbKj3Y (Kopie `OUTPUT_ROOT/measured_20mg_D60/`).
- Entschieden 2026-10-13: kein nasses Modell, Diffusion im simulierten Netz (SPT-Abweichung bleibt Befund;
  Quellen/Schrumpfen nur mit beweglichen Fasern). Druck ruht, erst Struktur ansehen.
- [x] Schwellen-Prüfseite https://claude.ai/artifact/HWzXD26W8HxEi2LSX4mntw (simuliert φ 0,115 Block: locker 42 781,
      restriktiv 30 313 Counts; Bild 013: 39 027 / 26 308).
- [x] Nutzer-Schwellen (simuliert 26 863 / 6 786, 013: 32 573 / 7 888) → übertragbare Regel (Saum 8 nm; obere 45 %),
      `scripts/pores/threshold_user_rule.py`: gemessen 7 Bilder LT locker 42 ± 8, restriktiv 22 ± 3 nm (Pore 0,56 / 0,19);
      simuliertes Bild 36 / 27 nm (wahre Achsen 35 / 25). Prüfseite Version 2 (alle 7 Bilder).
- Klarstellung des Nutzers (2026-10-13): Ziel ist der Komplettablauf am simulierten Würfel, nicht das Neu-Auswerten
  der gemessenen SEM-Bilder. 2D-Bilder = geometrische Querschnitte (keine Schwellen). Übertragene Schwellenregel ruht.
- [x] Komplettablauf (`scripts/diffusion/cube_complete_run.py`, `hydrosim/spt.py` mit Test, `scripts/figures/figures_complete_run.py`):
      15 Querschnitte x/y/z → HyPoPy LT 51 ± 5 nm (EDM 70), Volumen 37 nm, Engstelle 35 nm, keine Vorzugsrichtung.
      SPT-artig (60 fps, 15 Bilder, perform_msd_analysis des Nutzers): 35 nm D 0,028 µm²/s α 0,68 (gemessen 2,19 / 0,89);
      50 nm eingesperrt (gemessen 0,80 / 0,62); 100–1370 nm passen nicht (größte Kugel 80 nm).
      Seite https://claude.ai/artifact/2wMd1DNXy5SiSapuhhAqux; Spiel https://claude.ai/artifact/6NB1autCuK5hf9WwjxaMFr.
- [x] Alle HTML-Seiten als lokale Kopien in `OUTPUT_ROOT/HTML_Seiten` (01–08 + Inhaltsverzeichnis).
- [x] Normiertes D/D0, n und Amsden-Fit (`scripts/diffusion/amsden_fit.py`, wie MSD_Normalize_Hydrogel_vs_Water.py, r_f 4 nm):
      Würfel ξ = 11,7 ± 0,2 nm (mit Lok.-Fehler 11,1), gemessen ξ = 28,9 ± 1,5 nm; n Würfel 0,67 / 0 (35 / 50 nm),
      gemessen 0,88 / 0,67. 2048 Bahnen je Größe in 12 Gruppen; Wasser = freie Diffusion, gleiche Auswertung.
- [x] Anomaler Exponent wie MSD_AnomalousExponent_SaxtonFit.py (n = 1 − c(r/ξ)², Mehrfachstart): n = 0 bei
      d = 51 nm (Würfel) gegen 85 nm (gemessen, gewichtete Mittel 0,89 / 0,62); c, ξ einzeln bei 2 Größen unbestimmt.
      Abbildung complete_run/amsden/deff_d0_and_exponent_amsden.pdf, Seite 08 mit n-Diagramm.

## A5. Aktiv: dynamisches Netz (Auftrag `docs/task_dynamic_network.md`, 2026-10-13)

Monte Carlo: Fasern als Perlenketten (3 nm, Biegung aus Lp 450 nm, Tether), harte Abstoßung Faser/Kugel/Kugel,
Kontakte = Bindungen (öffnen mit p pro Bewegung, jede neue Berührung bindet), Kugeln 35/50 nm.
- [x] `hydrosim/dynamic.py` mit Tests (freie Kugel D/D0 = 1, Biegewinkel, Bindungen bei p = 0 dicht).
- [x] Scan `scripts/diffusion/dynamic_scan.py` (starr + 3 Zittern × 3 p, je 3 Starts, 20 000 Schritte, ~15 min auf 15 Kernen):
      D/D0 (TAMSD, Lags 1 000–5 000 Schritte) 35 nm: starr 0,157 (n 0,63), dynamisch 0,09–0,23; 50 nm: starr 0,033,
      dynamisch 0,03–0,07. Streuung zwischen Starts bis ±0,12 → Unterschiede kaum gesichert. Perlen-MSD sinkt mit
      größerem Zittern (Biegesteifigkeit lehnt ab: 0,25 nm → 38–42 nm², 1 nm → 5–10 nm²). Bindungen: p 0,01 → 18 000 → 38 000.
- [x] Seite https://claude.ai/artifact/H2Yeuz8Hh8zEQeYNR8sSA7, lokal HTML_Seiten/09.
- [ ] Offen: mehr Starts/längere Läufe; Zeitskala Faser vs. Kugel; ggf. Animation; Temperatur als Parameter.
- Hinweis: Eine Kreuzung besteht aus mehreren Perlenpaar-Bindungen (~18 000 Bindungen bei 15 900 Perlen); p wirkt pro Paar.

## A6. Netz an die gemessene Diffusion angepasst (Nutzer, 2026-10-13: „Netz z.B. durch Fibrillenlänge und Dichte
verändern, bis die Ergebnisse mit den gemessenen übereinstimmen“)

- [x] `scripts/diffusion/diffusion_match.py` (starres Netz, BD + SPT-Auswertung wie amsden_fit.py): φ 3/4/5 % × Fibrillen
      200/600/2000 nm, dann φ 2,5 / 2,75 % (200 nm). `scripts/diffusion/diffusion_match_loc.py`: mit gemessenem Lokalisierungsfehler.
- Ergebnis: φ ≈ 2,5–3 % trifft D/D0 (35 nm 0,20–0,25; 50 nm 0,05–0,09; gemessen 0,20 / 0,093) und – mit Lok.-Fehler –
  n (0,91–0,92 / 0,46–0,56; gemessen 0,88 / 0,67); 100 nm eingesperrt. Fibrillenlänge praktisch ohne Einfluss.
  Gemessene Subdiffusion weitgehend durch Lokalisierungsfehler erklärt. Amsden-ξ 29–32 nm (gemessen 28,9).
- Gegen SEM-Netz (11,5 %): ~4,6× dichter → Volumenschrumpfung beim CPT (linear ~1,66×), nasse Faser ~59 % Protein.
- Seite: HTML_Seiten/10. Offen: Entscheidung des Nutzers, welches Netz (SEM oder Diffusion) maßgeblich ist.
- [x] Vergleich SEM-Würfel / Diffusions-Würfel in 3D (HTML_Seiten/11). Übersicht Diffusions-Würfel (HTML_Seiten/12):
      Spiel + Amsden + Exponent; mit Lok.-Fehler ξ 29,0 nm (gemessen 28,9), n = 0 bei 80 nm (gemessen 85).

## A7. Gemeinsame BSE+SE-Anpassung und iterative Fasern (Auftrag `docs/task_sem_joint_and_fibres.md`, 2026-10-15)

- [x] `recon/joint.py`, `scripts/reconstruction/sem_joint_bse_se.py`: Paar 013/014, q 1,027, SE χ²/bin 27,9 → 17,4, D_vis 105 nm
      (gegen die Nutzerentscheidung 60 nm: offen).
- [x] `recon/fibres_iter.py` (verbinden, 70–800 nm, BIC-Streichen, fester Residuenmaßstab `residual_stats`,
      Verlängerung `extend_to_min`), Tests `test_iterative_fibres_*`, `test_fibre_tails_*`.
- [x] Lauf `scripts/reconstruction/sem_fibres_iterative.py`, Variante A (wörtlich) fertig: 713 → 178 Fasern, χ²/Pixel BSE 4,1 → 16,6.
- [x] Variante B (unsichtbare Verlängerung, **vom Nutzer gewählt**): 713 → 524 Fasern, χ²/Pixel BSE 4,12 → 3,70,
      SE 3,97 → 3,53, NCC 0,969 → 0,974; sichtbare Faserlänge 31,8 → 47,3 µm. Neustart nach Iteration 2 (RESUME).
- [x] Seite https://claude.ai/artifact/RsXeWxNEPSBsQdASXKu6ng, lokal HTML_Seiten/13 + Index (Vorlage, Bündel- und
      Bauskript in `FIBRE_OUT/_html_build`).
- [x] Konvergenzprüfung (`scripts/reconstruction/sem_fibres_convergence.py`): 100 weitere Schritte → F −1,7 %, χ²/Pixel 3,70 → 3,66;
      nach Block 1 abgebrochen (GPU-Speicher). Auf Seite 13 (Version 2).
- [x] Entscheidungen 2026-10-15: Verbindungsregeln (FIBRE_LINK_SCHEDULE) ja; SEM_VISIBLE_DEPTH_NM = 105 nm (Ergebnisse
      mit 60 nm tragen D60 im Namen, nicht neu gerechnet); gemeinsame Anpassung für weitere Paare, auf einem Ausschnitt.
- [x] 7 T1/T2-Paare (RECON_JOINT_PAIRS) auf dem mittleren Viertel (RECON_JOINT_CROP), `scripts/analysis/sem_joint_summary.py`:
      q 0,95–1,09, SE-NCC 0,947 → 0,967, Tiefen-Korr. 0,97–0,98; Skala c je Vergrößerung ~3,2 (013 ganzes Bild 3,26),
      sichtbare Tiefe 71–106 nm, 105 nm in allen 95-%-Bereichen. Seite https://claude.ai/artifact/NbqdFQJ8PkD73WLKmHJCgc,
      lokal HTML_Seiten/14. Nicht gerechnet: 80kx_004, _006, 50nm_80kx_016 (Serie nutzte dort das SE-Bild).
- [x] Nutzer 2026-10-16: „1. ja 2. ja“ → (2) drei Paare mit vertauschten Rollen (RECON_JOINT_PAIRS_SWAPPED: 004/003,
      006/005, 016/015), q 0,96 / 0,99 / 1,01; Skala jetzt je Pixelgröße gepoolt (kx im Namen passt nicht), 105 nm in
      allen 10 95-%-Bereichen; Seite 14 Version 2.
- [x] (1) Würfel mit 105 nm: Kalibrierung `block_D105` (7 Punkte, Seeds 21/22): Score-Mittel 1,61 / 1,33 / 1,21 / 1,60 bei
      φ 0,08 / 0,10 / 0,12 / 0,14 → CUBE_PHI 0,12, CUBE_STATE measured_20mg_D105 (Kerndichte fällt bei 105 nm mit φ).
      Würfel: Kavität 36,8 nm (Seeds 36,1 ± 0,6; φ 0,10–0,14: 31,9–41,0), Engstelle 35,5, Querschnitte LT 52 ± 6,
      D/D0(10 nm) 0,30, Amsden ξ 10,9 nm (gemessen 28,9), n = 0 bei 54 nm (85); simuliertes SEM: rekonstruierte Tiefe
      97 nm (wahr 105), HyPoPy restriktiv 23 / locker 34 nm (gemessen 41 / 65; D60: 38 / 53). Seite
      https://claude.ai/artifact/2qBJKo7HscwKVb1HrxJhcn, lokal HTML_Seiten/15. Ausgaben in OUTPUT_ROOT/measured_20mg_D105
      (figures_cube, uncertainty, complete_run); D60 unverändert. dynamic_scan, cube_print, spt_comparison nicht neu.
- [x] 3D-Vergleich der beiden SEM-Würfel: https://claude.ai/artifact/EKaqCHw8WhsL26GXE5f1WT, lokal HTML_Seiten/16.
- Offen (Nutzer): bei 105 nm passt die SEM-Bildstatistik schlechter (Score 1,21 statt 0,78, HyPoPy-Poren im Bild zu klein),
  die Tiefenrekonstruktion besser; welcher Würfel gilt als Referenz (D60 oder D105)?

## A8. 3D-Druckmodell des rekonstruierten SEM-Bildes (Auftrag `docs/task_print_sem_model.md`, 2026-10-16)

- [x] `hydrosim/printmodel.py` (Abstandsfelder: Platte, Gravur, Schrift, Stäbe, Säulen; Gruppen/Absenkung; Hohlräume
      füllen; Marching Cubes mit Vorzeichen-Abstand ε; Verschweißen), Test `test_printmodel_*`.
- [x] `scripts/printing/sem_print_model.py`: 013/014, iterative Fasern B (Iteration 4, mit Verlängerung), Stäbe 5 mm (0,556 mm/nm),
      Ausschnitt 288 × 192 nm (Mitte) = 160 × 107 mm, z ½, Gravur binär 1 mm (Schwelle des Nutzers 32 573), Rand 20 mm mit
      „20 mg/ml C16 Hydrogel“, Dateiname, 50-nm-Balken. 12 Gruppen, um 11 mm abgesenkt → 8 auf der Platte, 4 Säulen.
      STL 166 × 130 × 37 mm, 4,56 Mio. Dreiecke, eine Schale, wasserdicht, 162 cm³:
      `OUTPUT_ROOT/print_sem_20mg_50nm_500kx_013/` (+ Vorschau, Rendering, summary.json).
- Offen (Nutzer): Lage des Ausschnitts (jetzt Bildmitte); Plattendicke 4 mm, Säulen = Stabdicke (PROPOSED).
- [x] Druckwürfel (`scripts/printing/cube_print_pores.py`, Porennetz `geometry.pore_network` nach SNOW, Test mit zwei
      überlappenden Kugeln): SEM-Würfel 105 nm, 12 cm. rod5mm (0,555 mm/nm, 216 nm) und pore20mm (0,544 mm/nm, 221 nm,
      Stäbe 4,9 mm) – praktisch gleich, weil 5-mm-Stäbe schon 20,4 mm mittlere Pore ergeben. Je 7,3–7,5 Mio. Dreiecke,
      eine Schale, ~370 MB, 214 cm³; 14–17 abgeschnittene Randstücke entfernt. Porennetz (Innenporen, Schnitt-Poren
      ausgelassen): 113–128 Poren (größte Kugel je Pore Mittel 13,5–13,8 mm), Throats Median 6,6 mm, Mittel 7,2–7,3,
      25 % 3,4, 5 % 1,1 mm; kleinster ~0 (Poren, die sich nur an einer Faserwand berühren). Ausgabe
      `OUTPUT_ROOT/print_cube_measured_20mg_D105/`.

## A9. Skripte sortiert (Nutzer, 2026-10-26: „Skripte sortieren … vor allem soll eine Pipeline mit 2D SEM Bild ->
3D Rekonstruktion -> 3D Porengröße -> finale Auswertung dargestellt werden“)

- [x] `scripts/` in drei Ordner (`git mv`, Namen unverändert), Übersicht und Reihenfolge in `scripts/README.md`:
      `1_reconstruction/` (Hauptpipeline), `2_parameters_visualisation/` (gemeinsame BSE+SE-Tiefe, iterative Fasern,
      Wahrheitsprüfung, Abbildungen, Druckmodelle), `3_cube_diffusion_hypopy/` (Würfel, HyPoPy, Diffusion, erster
      Verdichtungs-Fit). Alle 30 Skripte laden (Pfade `parents[2]`, Querimporte geprüft).
- [x] Neu: `1_reconstruction/run_pipeline.py` (Schritte 1a–4 der Reihe nach, je eigener Prozess) und
      `1_reconstruction/sem_final_evaluation.py` (nur lesend: Tabelle je Bild, Mittel ± SD der 7 BSE-Bilder, Abbildung
      3D-Porenverteilung und 3D gegen HyPoPy 2D). Probelauf auf den vorhandenen Ergebnissen reproduziert die Werte
      von A3/A4 (φ Kern 8,0 ± 1,9 %, Maschenweite 29 ± 4 nm, 3D-Poren 37 ± 7 nm, HyPoPy 33 ± 5 / 18 ± 3 nm).
- [x] (2026-11-10, A12) Pfade in `config.py` auf `SEM_DATA_ROOT = E:\Daten Promotion Sicherung\SEM Hydrogel\CPT` umgestellt.
- Lücke gefunden: `network_statistics_20mg.json` (gelesen von sem_final_evaluation, cube_calibration, figures_cube) schreibt
  kein Skript; stammt aus einem Direktaufruf von `report_batch.network_statistics`. Vorschlag: in sem_rod_pores3d.py ergänzen.
- [x] Interaktives Werkzeug (Nutzer 2026-10-26: „Fibrillenlänge und Breite verändern (UI), Bild einfügen, nach dem
      3D-Modell z-Skalierung, dann Porengröße“): `1_reconstruction/sem_interactive.py` (tkinter) + `hydrosim/recon/interactive.py`
      (Test `test_interactive_fibril_length_depth_scale_and_pores`). Lesart: Breite = Faserdicke d (Tiefenskala ∝ d,
      Röhrenradius d/2); Länge = Verbindungsabstand von fibrils.link (Lücken als Faser überbrückt) + Mindestlänge;
      z-Faktor zusätzlich. Bild 013 mit Standardwerten = pores3d.json exakt; Verbindung 21,6 nm = 670 Fibrillen wie die
      Pipeline. Beispiel 013, Verbindung 40 nm, min. 60 nm, D_vis 105 nm: 314 Fibrillen, Poren Mittel 47 nm (Gitter 2 nm).

- [x] Auflösung Lyo (Nutzer 2026-10-26: „in einer anderen Auflösung … unter der Auflösung Lyo sollen auch 12 µm und 300 µm
      Länge zugelassen werden“): Profile „CPT (nm)“ / „Lyo (µm)“ im Werkzeug (Wahl nach Pixelgröße > LYO_PIXEL_MIN_NM).
      Lyo wird in Modelleinheiten rekonstruiert (Pixel / k, k = LYO_STRAND_THICKNESS_NM 1 µm VORSCHLAG / 9 nm = 111), alle
      Längen danach × k; Länge 12–300 µm (LYO_LENGTH_RANGE_NM, gelesen als Mindest-/Höchstlänge, Höchstlänge teilt Ketten).
      FEI-Infoleiste der Lyo-Bilder wird abgeschnitten (`pipeline.load_image`, CPT unverändert). Neues Feld „sichtbare Tiefe
      festlegen“ (CPT vorbelegt 105 nm). Porenhistogramm: Bins 2 h (bei h = 1 unverändert). 40/40 Tests.
- Lyo-Probelauf `20mg_50nm_bulk_1500x_012` (16 min GPU, `OUTPUT_ROOT/single_image/…_lyo`): 3940 Stränge, Breite Median 1,36 µm,
  Mittellinien folgen den Strängen, viele kurze Fehllinien im dunklen Hintergrund (Mindestlänge filtert). Tiefenskala aus
  Kreuzungen unbestimmt (c 12 185, 95 % 2 700–55 000 → D_vis 40 mm): SE-Helligkeit ist kein Tiefenmaß; Tiefe entlang der
  Stränge zackig. Mit Testwert D_vis 50 µm, Verbindung 10 µm: 1675 Fibrillen (Median 26 µm), Poren Mittel 11,7 µm (kein Ergebnis).
- OFFEN (Nutzer): Bezugs-Strangdicke Lyo (1 µm?); sichtbare Tiefe der Lyo-Bilder (Tiefenschärfe?) oder 2D-only-Auswertung
  für Lyo; Lesart „12 µm und 300 µm“ = Mindest-/Höchstlänge.

## A10. Netz am Amsden-Fit des Datenkapitels (Nutzer, 2026-10-27: „statt 12nm fibrillen radius 10 nm ausprobieren und mit
den informationen des Datachapter die entsprechende simmulation so anpassen, dass du möglichst gut an meine Werte des Amsden fit
kommst. Dann erhebe daraus die Max inscribed Sphere Porengröße und die des HyPoPy Algorythmuses“)

- Lesart: Durchmesser 10 nm (Haupt), wörtlich Radius 10 nm = d 20 nm als Variante (`CHAPTER_D_NM`).
- [x] `spt.py`: Bewegungsunschärfe (Belichtung 16,67 ms) + `analyse_blur` = Nutzer-Pipeline von heute (allgemeines Modell E046 B,
      σ fest 118,8 / 76,1 nm), Test `test_spt_motion_blur_and_user_pipeline` (K 0,514 statt 0,500, n 1,01).
- [x] `scripts/diffusion/diffusion_match_chapter.py`, Abbildungen `2_parameters_visualisation/figures_diffusion_chapter.py`,
      Ausgaben `OUTPUT_ROOT/diffusion_match_chapter`. Gemessen (Caches): K/D0 0,134 / 0,069, ξ 23,6 ± 0,7 nm (fit_amsden des Nutzers), n 0,80 / 0,31.
- Ergebnis Endnetz 600 nm: d 10 nm φ 4,29 %: K/D0 0,180 / 0,055, ξ 23,8 nm; 3D größte Kugel Mittel 77,7 nm (SNOW-Poren 54 nm,
  Engstelle 71 nm), HyPoPy LT 108 ± 12 nm, EDM 150 nm. d 20 nm φ 11,6 %: ξ 23,7 nm, 3D 81 nm, HyPoPy LT 110 nm.
  n ≈ 1,0 / 0,93 nicht reproduzierbar (nur nahe Perkolation klein); FRAP 9 nm 0,65 statt 0,90 wegen Brinkman (sterisch 0,89).
- Seite https://claude.ai/artifact/4jrPKRLMsQKYVqC6BgrJDW, lokal HTML_Seiten/17.
- OFFEN (Nutzer): Faserdicke-Lesart; Brinkman behalten (FRAP spricht dagegen) oder sterischer Scan; Ziel K/D0 oder unkorrigiertes
  D/D0 (Datenkapitel 0,18 = älterer Stand); n/FRAP in den Score?

## A11. Würfel aus Parametern + Partikel; Wohnungs-Dummy (Nutzer, 2026-10-28)

Auftrag 1: „ein neues Skript, dass einen Cube festlegt anhand von Parametern und dann ausgewählte Partikelgrößen hindurchsimuliert,
entsprechende Auswertungen“. Auftrag 2: „Dummy Cube … anstatt Fäden eine Wohnung, die mit Türen verbunden ist – Zimmergrößen
3–17 m², Zimmerhöhe 2,60 m, Partikelgrößen 1 cm 50 cm 80 cm 1 m, geometrische Porenverteilung und Meshsize, frei gewählte
Diffusionskonstanten, Schrittweite ca. 10 cm, D/D0 vergleichen“.

- [x] `scripts/diffusion/cube_particles.py` (Parameter `SIM_CUBE_*`), Abbildung `2/figures_cube_particles.py`,
      Ausgabe `OUTPUT_ROOT/cube_particles/<SIM_CUBE_NAME>`. Standard = Kapitel-Endnetz d 10 nm φ 4,29 % (gleicher Seed: Poren
      identisch 77,7 / 70,6 / 54,4 nm, K/D0 35 nm 0,179 statt 0,180 → Skript bestätigt). Partikel 9 / 20 / 34,8 / 50,5 / 70 /
      102,5 nm: D/D0 0,66 / 0,40 / 0,19 / 0,065 / 0,012 / 0,001; 102,5 nm gefangen (kein durchgehender Raum), 70 nm n 0,44.
- [x] `hydrosim/apartment.py` (Grundriss periodisch, Türen, Feld), `diffusion.simulate(path_check=…)` gegen Tunneln durch Wände
      (10-cm-Schritte, 12-cm-Wände; ohne Prüfung D_z ≠ 0 im geschlossenen Spalt), Tests `test_apartment_field_doors_and_winding`,
      `test_apartment_bd_slit_two_thirds`. Skript `3/apartment_dummy.py` (Parameter `APT_*`), Abbildung `2/figures_apartment_dummy.py`,
      Ausgabe `OUTPUT_ROOT/apartment_dummy`.
- Wohnung: 14 Zimmer 3,3–15,8 m² (Mittel 9,5), 22 Türen 86 × 200 cm; 3D größte Kugel Mittel 194 cm, Engstelle 85,7 cm (= Tür),
  SNOW-Poren 201 cm; mittlere Sehne 208 cm. D/D0 (Schritt 10 cm): 1 cm 0,187, 50 cm 0,121, 80 cm 0,024, 100 cm 0 (gefangen).
  Schrittweite: 1 cm 0,187 / 0,196 / 0,203 (10 / 5 / 2,5 cm), 80 cm 0,024 / 0,036 (10 / 5 cm) → 10 cm zu grob für die Tür.
- Hinweis: Nutzer hat in `MSD_Deff_over_D0_vs_Size_20mg_Amsden.py` FIBRIL_DIAMETER_NM = 10 gesetzt (r_f 5 nm, uncommittet);
  gemessenes ξ damit 20,9 nm statt 23,6 nm (r_f 1,5 nm, Stand A10).
- OFFEN (Nutzer): Schrittweite der Wohnung (10 cm wie gewünscht vs. konvergiert); Lesart „Meshsize“ der Wohnung; vertikale
  HyPoPy-Schnitte (Boden am Bildrand → überhöht) weglassen?

## A12. Datenkapitel: Ladder, Ausschnitte, Expansion, Faserdicken (Auftrag `docs/task_data_chapter_expansion.md`, 2026-11-10)

- [x] Pfade: Daten liegen jetzt unter `SEM_DATA_ROOT = E:\Daten Promotion Sicherung\SEM Hydrogel\CPT`; alle RECON_*-Pfade
      umgestellt (erledigt damit den offenen Pfadpunkt von A9). `sem_joint_bse_se.find_raw` sucht rekursiv darunter.
- [x] Faserdicke 3 / 7 / 10 / 14 nm (`3/diameter_comparison.py`, gleicher Würfel SIM_CUBE_*, φ 4,29 %, nur d geändert):
      HyPoPy d_EDM 44,7 / 102,4 / 149,8 / 209,6 nm; ξ (SPT-artig, r_f = d/2) 5,0 / 14,2 / 20,0 / 28,0 nm; gemessen 20,9 nm.
      Bei 3 nm passen 50,5 / 70 / 102,5 nm nicht in den Würfel (kein Platz), bei 7 nm 102,5 nm; ξ dort aus 2 bzw. 3 Teilchen.
- [x] `hydrosim/expand.py` (Perlenketten 2 nm, Knoten = Achsen < 1,5 d, Residuen Länge / Krümmung 2-8-32 nm / Knotenabstand /
      Kontakt, L-BFGS-B mit analytischem Gradienten), 4 Tests. `3/expansion_network.py`: 7 BSE-Schichten (offene Schicht, Rand-
      anker) + periodischer SEM-Würfel, 5 Gewichtungen (`EXPAND_WEIGHTS`, PROPOSED), λ bis 2,1.
- Inventur: Segmente zwischen Knoten fast gerade (Schlupf-Median 1,011–1,017), 17–29 Knoten/µm, mittlerer Grad ~3,9–4,1;
  Maxwell (starre Fibrillen) Schichten +624…+2082 (unterbestimmt, Rand offen), Würfel −2532 (überbestimmt).
  λ bis 1,48 %: Schicht 1,52–1,79, Kern 1,51–1,90, Würfel 2,006 (φ_MC 11,97 % → 1,48 %).
- Befund Konsistenz: Mit erhaltenen Kontakten verlangt λ = 2 im Würfel 76–89 % Längendehnung, unabhängig von der Gewichtung;
  Knotenabstände ändern sich ~80 %. Nur mit freigegebenen Kontakten bleiben Länge (< 1 %) und Krümmung (< 2,5 %) erhalten,
  dann brechen 99,5 % der Kontakte. In den offenen Schichten bleibt auch bei freien Kontakten 15–29 % Dehnung (Randanker).
  → Längen-/Krümmungserhalt und Kontakterhalt sind bei 20 mg/mL nicht gleichzeitig erfüllbar.
- φ nach Expansion (Würfel, λ 2,006): Kontakte erhalten 2,6 %, freigegeben 1,45 % (Ziel 1,48 %); die Kontaktstücke halten φ hoch.
- [x] Ausschnitte (`1/data_chapter_crops.py`, Dateien des Nutzers): Demo = Crop 2 Iteration 1 (pixelgleich), Ladder (126 nm,
      7 X-Kreuzungen) und Example (328 nm, 27 X-Kreuzungen) in Bild 011. Ladder-Statistik aller 7 Bilder: D_vis 81 ± 21 nm.
- [x] Abbildungen `2/figures_data_chapter.py` → `OUTPUT_ROOT/data_chapter/figures` (crop_hand_drawn, crop_ladder, crop_example,
      crop_example_expanded, ladder_depth_scale, expansion_consistency / _phi / _inventory, expansion_diffusion, diameter_comparison).
- [x] Diffusion durch den aufgeblähten Würfel (`3/expansion_diffusion.py`, 9 Würfel, d 9 nm, cube_particles.run), ξ SPT-artig r_f 4,5 nm:
      ungedehnt φ 11,6 %: ξ 6,7 nm (50 nm eingesperrt); balanced λ 1,26 / 1,41 / 1,59 / 2,01 (φ 6,7 / 5,3 / 4,2 / 2,6 %):
      ξ 13,4 / 16,6 / 21,4 / 31,3 nm; gelöst λ 1,26 / 1,41 / 1,59 / 2,01 (φ 5,8 / 4,2 / 2,9 / 1,45 %): 14,0 / 17,4 / 23,5 / 37,0 nm.
      HyPoPy d_EDM 72 → 219 (balanced) bzw. 259 nm (gelöst). Gemessen ξ 20,9 nm → Diffusion verlangt φ ≈ 4 % (λ ≈ 1,6), nicht 1,48 %.
      Eingesperrte Teilchen (spanning < 0,5) liefern verrauschte SPT-K (50 nm bei λ 1: 0,18 ± 0,11) → in der Figur weggelassen.
- Seite https://claude.ai/artifact/NvuyQBbeymkqjHbzPqQraL, lokal HTML_Seiten/18.
- Hinweis: Polylinie des Demo-Ausschnitts läuft am Ende zurück ((74,5|3,5) → (70,5|8,5)) → Stab faltet sich im 3D-Bild; Kante im
  simulierten Crop 2 stammt aus Iteration 1. L-BFGS-B stoppt nach 2000 Iterationen (bei λ 1,1 ≈ 0,2 % über dem Optimum).
- OFFEN (Nutzer): (1) Lesart „Ladder“ = Tiefenskala aus Kreuzungen; (2) Faserdicken bei gleichem φ oder gleichem Skelett;
  (3) λ: Würfel 2,006 oder je Schicht/Kern; (4) „nur Verknüpfungspunkte erhalten“ = Kontakte hart; (5) Gewichte EXPAND_WEIGHTS
  (PROPOSED); (6) Example-Ausschnitt hat 27 statt ~10 Kreuzungen; (7) Befund Längen- vs. Kontakterhalt im Kapitel als Befund
  oder als Methodengrenze.

## A13. Position der Stäbchen vor dem neuen Renderer (Nutzer, 2026-11-11: „before changing the renderer we must improve the
position of the rods - make some improvements“)

- [x] `hydrosim/recon/position.py` (`fit_position`): eine seitliche Verschiebung je Stäbchen, gewählt durch den Fit additiver
      Gauß-Striche (linear in Amplituden-Knoten + Untergrund; gesucht werden nur Breite σ und die Verschiebungen). Parameter
      `POS_FIT_*` (PROPOSED). Test `test_fit_position_two_crossing_rods_displaced` (+3,0 / −2,5 nm versetzt → 0,02 / 0,03 nm rms).
      Nicht in die Pipeline eingebaut (`centerlines.extract` unverändert).
- [x] `scripts/validation/position_refinement_test.py` (CPU, 426 s, Ausgabe `OUTPUT_ROOT/position_test`): 8 Ausschnitte,
      Handlinien und automatische Linien. χ²/Pixel sinkt in allen 16 Fällen (z. B. 013-3 Hand 4,12 → 1,96; 013-2 1,73 → 1,44;
      013-4 2,71 → 2,55); |Verschiebung| Median 0,5–3,4 nm. Einzelne Stäbchen an der Grenze 8 nm.
- Verworfen (getestet, nicht im Repo): Kammverfolgung Punkt für Punkt (Helligkeits- oder Krümmungskamm, Glättung 10–50 nm):
  besser nur in 013-3 (4,12 → 2,2), schlechter in 013-1/-2/-4 (Schlängeln neben Kreuzungen/Nachbarn, Randstücke weggezogen).
- Befund: Die Anzahl der Linien wiegt oft mehr als die Lage: mit den automatischen Linien ist χ² in 013-3 (1,65 statt 4,12) und
  350kx_012-1 (4,26 statt 18,2) schon vor dem Verschieben viel kleiner als mit den Handlinien (dort fehlen Linien); in 013-1
  fehlen umgekehrt automatische Linien (χ² 9,8, Breite am Anschlag 15 nm).
- Laufzeit: bis 200 s für 56 Linien (äußere Suche mit finiten Differenzen, dichte Normalgleichungen) → analytische Ableitung /
  dünne Matrix nötig, bevor ganze Bilder gerechnet werden.
- OFFEN (Nutzer): (1) in die Pipeline einbauen (ändert alle nachfolgenden Ergebnisse und Caches)? (2) Grenze 8 nm und
  Mindestlänge 15 nm (PROPOSED); (3) nächster Schritt Anzahl: Linien aus dem Residuum ergänzen / streichen.
- Nicht gelaufen: die ganze Testsuite (GPU durch vier laufende Skripte belegt); nur der neue Test.

## A14. Renderer an den automatischen („blauen“) Linien (Nutzer, 2026-11-11: „das blaue ist wesentlich besser als das
handgezeichnete. könntest du anhand des Blauen, den rendrer optimieren. d.h. -> rods in z verschieben, dann den renderer bzgl
dieser z Höhe anpassen“; grün = verschobene Linien aus A13 „nicht immer überzeugend“ → nicht verwendet)

- [x] `scripts/reconstruction/renderer_calibration_auto.py` (CPU, ~3 min, Ausgabe `RECON_AUTO_OUT`): Wechselschleife wie 1a
      (z-Schritt → Renderer-Schritt → gemeinsame Politur, 3 Runden, Gesetz exp wie der Handlinien-Lauf Seg2), Ausschnitte 1–3 mit
      den automatischen Mittellinien der Serie (Bild 013), Ausschnitt 4 als Test (Renderer fest, ohne Sprünge).
- Ergebnis χ²/Pixel (ganzer Ausschnitt) Hand → automatisch: 2: 1,99 → 1,77; 3: 4,15 → 1,59; 1: 2,42 → 13,46; 4 (Test): 2,91 → 3,35.
  Renderer: A0 55 200 → 34 100 Counts, σ0 4,94 → 4,15 nm, k ≈ 0. Konvergiert nach Runde 1 (Runde 2/3 ändern F um < 0,1 %).
- Befund: Wo blaue Linien liegen, passt das Bild besser (2, 3). In 1 fehlen blaue Linien auf den hellsten Fasern am Rand (oben
  links ~40–50 k Counts, oben rechts) → großer Rest, A0 fällt um 38 % (A0 legt z = 0 fest), Untergrund in 4 steigt auf 2 469 Counts.
  Der an den blauen Linien kalibrierte Renderer ist deshalb so noch nicht brauchbar.
- Ursache der fehlenden Linien (Nutzer: „warum sind die kurzen linien verworfen worden“): kein Erkennungsfehler. Die helle Faser
  oben links in 1 hat die automatische Linie #135 (88 nm, behalten), ihre Achse liegt aber 6 nm AUSSERHALB des Ausschnitts; mein
  Zuschnitt auf den Ausschnitt hat sie entfernt (ebenso 1-R4 / #166 und 4-R10 / #292). Alle anderen Handlinien haben eine blaue Linie.
  „Blau + Handlinie“ würde dieselbe Faser doppelt legen → stattdessen Rand `RECON_AUTO_MARGIN_NM` 15 nm (PROPOSED).
- Lauf 2 (Rand 15 nm, k frei): unphysikalisch – σ0 → 0, k 0,35, Untergrund −46 000 … +113 000 Counts, harte Kanten im simulierten
  Bild (Verdeckungsgrenzen breiter tiefer Stäbchen), Test 4 χ² 6,19. Verworfen.
- Lauf 3 (Rand 15 nm, k fest ≈ 0, `RECON_AUTO_FIX_K`, PROPOSED; aktueller Stand der Ausgabe): χ²/Pixel Hand → automatisch
  1: 2,42 → 2,27; 2: 1,99 → 2,17; 3: 4,15 → 1,52; 4 (Test): 2,91 → 1,74. σ0 5,39 nm. ABER A0 = 2,0 Mio. Counts (Bildmaximum ~50 000)
  und Untergründe −7 468 / −3 533 / −2 858: Ein Randstäbchen, dessen Achse außerhalb liegt, bekommt z = 0 und setzt die Skala
  (nur seine Flanke ist sichtbar, Amplitude und Abstand tauschen sich aus). Bildwiedergabe gut, Tiefen-Nullpunkt unbestimmt.
- Nächster Schritt (Vorschlag): Eichung z = 0 nur aus Stäbchen mit sichtbarer Achse, Untergrund ≥ 0; oder gleich größere
  Ausschnitte / ganzes Bild (dort ist nur der echte Bildrand betroffen).
- Entschieden (Nutzer, 2026-11-11): Breitenzunahme k = 0; Nullpunkt nur aus Stäbchen mit sichtbarer Achse („für den Renderer
  sinnvoll, am Schluss kein wirklicher Vorteil“); tiefe, zerstückelte Stäbchen eichen den Renderer nicht; keine Fasern aus dem
  Residuum („evtl. Stabilitätsproblem, weglassen“; runde Reste könnten auch senkrechte Fasern sein); nur Gesetz exp.
- Umsetzung: `CropTensors.set_gauge_rods` / `z_gauge` (renderer.py), `Fit.z_ref` nutzt `z_gauge` (ohne Aufruf unverändert);
  Skript: z-Schritt auf dem ganzen Ausschnitt, Renderer-Schritt (A0, σ0) nur um die Eich-Stäbchen (Achse ≥ 25 nm im Ausschnitt,
  Helligkeit ≥ 25 % des hellsten; Umgebung 9 nm aller anderen maskiert), 5 Runden, keine gemeinsame Politur. Schwellen PROPOSED.
- Lauf 4 (aktueller Stand der Ausgabe, 38 min CPU): 5 Eich-Stäbchen (1 / 2 / 2). A0 41 800 Counts, σ0 3,21 nm, Untergründe
  +1 326 … +4 069 (alle positiv). χ²/Pixel Hand → automatisch 1: 2,42 → 7,39; 2: 1,99 → 1,66; 3: 4,15 → 1,59; 4 (Test): 2,91 → 4,30.
  Nicht konvergiert (F fällt in Runde 5 noch 2,4 %).
- Befund: Nullpunkt und Untergrund sind jetzt plausibel, die Bildwiedergabe ist in 1 und 4 schlechter als in Lauf 3. Ursache: EINE
  Breite für alle Fasern. σ0 hängt davon ab, welche Fasern eichen: 3,2 nm (5 ausgewählte), 4,15 (blau ohne Rand), 4,94 (Hand),
  5,39 (blau mit Rand, alle). Mit 3,2 nm sind die breiten hellen Fasern zu schmal gezeichnet (dicke rote Bänder im Rest, crop_4.png).
- Nächster Schritt (Vorschlag): Breite je Stäbchen (begrenzt ×0,5–×2 wie `sparse.width_factor` der Ganzbild-Anpassung), der
  Renderer eicht dann nur A0 und die Bezugsbreite; gemeinsame Politur wieder zulassen (Konvergenz).
- Entschieden (Nutzer, 2026-11-11): Breite je Stäbchen NICHT freigeben („die Breite soll nicht geändert werden“); Schwellen
  lockerer; verdeckte Faserenden verlängern und mit einer anderen Faser verbinden (Ausschnitt 4: zu kurze, unzusammenhängende Stücke).
- Umsetzung: `linked_lines` im Skript (fibres_iter.chain_units, 4 Stufen FIBRE_LINK_SCHEDULE, ganzes Bild 013, Tiefen aus dem
  Serien-Fit). Mit Tiefenkriterium 773 → 589 Fasern (Median 30 → 40 nm), ohne (RECON_AUTO_LINK_DEPTH False, PROPOSED: Tiefe eines
  verdeckten Endes ist unzuverlässig) 773 → 415 Fasern (Median 65 nm, 202 ≥ 70 nm, längste 564 nm). Schwellen 15 nm / 10 % (PROPOSED),
  bis 80 Runden mit Abbruch bei < 0,1 % Änderung (5 Runden waren nicht konvergiert).
- Lauf 5 (aktueller Stand der Ausgabe; ohne Tiefenkriterium verbunden; 14 Runden, 6 min): 6 Eich-Stäbchen. A0 33 700 Counts,
  σ0 5,61 nm. χ²/Pixel Hand → automatisch 1: 2,42 → 2,33; 2: 1,99 → 2,39; 3: 4,15 → 1,68; 4 (Test): 2,91 → 2,04 (34 → 26 Linien).
- Einschränkungen: (a) F ist konvergiert, A0 und σ0 wandern noch ~2–3 % je Runde (flaches Tal); (b) Untergründe wieder negativ
  (−51 / −7 985 / −5 709 / −5 149 Counts); (c) in Ausschnitt 4 eine fragwürdige Verbindung: gerade Brücke von ~47 nm durch
  einen dunklen Bereich; (d) 2 ist schlechter als mit den Handlinien.
- Entschieden (Nutzer, 2026-11-11): verbinden MIT Tiefenkriterium (RECON_AUTO_LINK_DEPTH True); Untergrund ist nur relativ
  (Schwarzwert des Detektors, Bild bei 0 abgeschnitten) → negativer Untergrund ist kein Fehler, keine Schranke; Schwellen 15 nm / 10 % bleiben.
- Lauf 6 (aktueller Stand der Ausgabe; 15 Runden, 9 min + Tests): 773 → 589 Fasern. A0 40 050 Counts, σ0 5,16 nm. χ²/Pixel Hand →
  automatisch 1: 2,42 → 2,55; 2: 1,99 → 2,06; 3: 4,15 → 1,47; 4 (Test): 2,91 → 1,85. Ausschnitt 4 mit demselben Renderer und den
  UNVERBUNDENEN Linien: 1,75 (34 statt 28 Stäbchen) → das Verbinden verbessert die Bildwiedergabe nicht (leicht schlechter).
  Tiefenänderung durch das Verbinden: Median 2 nm, 90 % 13–16 nm.
- Brücken (`links_crop_4.png`): die gerade Brücke durch die dunkle Mitte (2 + 37 + 10 nm) entsteht mit UND ohne Tiefenregel; mit
  Tiefenregel zusätzlich eine zweite (4 + 11 + 27 + 4 nm). Ursache ist die erlaubte Lücke (bis 54 nm in Stufe 4), nicht die Tiefe.
- 3D-Seite Ausschnitt 4 (unverbunden / verbunden / Hand, Brückenbild): https://claude.ai/artifact/CxTnNoqteHDYMzWUFLqz8W, lokal
  HTML_Seiten/19 (Bauskript und Vorlage im Sitzungs-Scratchpad, Daten `RECON_AUTO_OUT/model3d.json`).
- Entschieden (Nutzer, 2026-11-12): Brücken nur, wo das Bild entlang der Brücke hell ist, Lücke höchstens 15 nm
  (`fibres_iter.bright_bridge`, `fibrils.link(accept=…)`, Test `test_bright_bridge_links_only_under_a_brighter_fibril`;
  RECON_AUTO_BRIDGE_*; „hell“ = 10-%-Quantil des geglätteten Bildes entlang der Brücke ≥ 0,9 × dunkleres Faserende, PROPOSED).
- Lauf 7 (aktueller Stand der Ausgabe; 17 Runden, 31 min, davon Runde 1 mit Sprüngen 27 min): 773 → 675 Fasern (Median 33 nm).
  A0 33 200 Counts, σ0 5,27 nm. χ²/Pixel Hand → automatisch 1: 2,42 → 3,15; 2: 1,99 → 2,14; 3: 4,15 → 1,51; 4 (Test): 2,91 → 1,78;
  Ausschnitt 4 unverbunden mit demselben Renderer 1,74 (34 statt 31 Stäbchen). Tiefenänderung durch das Verbinden: Median 0,4 nm, 90 % 4,4 nm.
  In Ausschnitt 4 bleiben 2 kurze Brücken (11 nm unter einer kreuzenden Faser, 1 nm); die langen durch dunkle Bereiche sind weg.
- Auffällig: Ausschnitt 1 schwankt zwischen den Läufen stark (2,27 / 7,39 / 2,33 / 2,55 / 3,15) – wenige Stäbchen mit sichtbarer
  Achse, helle Randfasern; A0 und σ0 wandern am Abbruch noch leicht.
- 3D-Seite Version 2 (dieser Lauf): https://claude.ai/artifact/CxTnNoqteHDYMzWUFLqz8W, lokal HTML_Seiten/19.
- OFFEN (Nutzer): (1) Schwelle „hell“ 0,9 (PROPOSED); (2) die Regel in die Faserverknüpfung der Serie (fibrils.link in pipeline,
  fibres_iter) übernehmen? (3) Renderer-Eichung auf größeren Ausschnitten / ganzem Bild statt der drei kleinen (Ausschnitt 1 instabil).

## A15. Renderer-Eichung auf dem ganzen Bild (Nutzer, 2026-11-13: „der unterschied ist nur marginal evtl ändert sich das mit
einer Eichung auf größerer Fläche“)

- [x] `sparse.FullFit(fit_knots=False, k_fixed=…)` (reiner Renderer-Schritt, k fest), Test
      `test_sparse_renderer_step_recovers_width_and_brightness` (A0 40 007 / 40 000, σ0 5,194 / 5,2 nm, Knoten unverändert).
- [x] `scripts/reconstruction/renderer_calibration_image.py` (Ausgabe `RECON_IMG_OUT`): Bild 013, 4 × 4 gebinnt (384 × 256 px,
      2,16 nm), Sparse-Renderer auf der GPU, gleiche Entscheidungen wie A14 (exp, k = 0, eine Breite, nur helle lange Stäbchen
      eichen: ≥ 15 nm, ≥ 10 % des hellsten; Umgebung der übrigen 9 nm maskiert). Je Liniensatz 12–13 Runden, ~3 min (Ausschnitte: 30 min).
- Ergebnis: Renderer praktisch unabhängig vom Liniensatz – unverbunden (773 Stäbchen, 562 eichen): A0 an der obersten Lage
  65 800 Counts, σ0 5,84 nm; verbunden (675, 497 eichen): 64 500 Counts, 5,83 nm. χ²/Pixel ganzes Bild 11,31 gegen 12,06
  (verbunden leicht schlechter); Fenster der Ausschnitte 1–4: 9,73 / 6,60 / 4,26 / 4,65 gegen 13,57 / 6,63 / 4,23 / 4,91.
  Mit dem Renderer des jeweils anderen Satzes: 11,49 / 12,38. Tiefen 10 / 50 / 90 % in beiden Sätzen 4 / 11 / 34 nm (Fit-Maß).
- Befund: Auch auf der großen Fläche bleibt der Unterschied durch das Verbinden marginal (und geht in die falsche Richtung).
  Die Eichung selbst ist jetzt stabil (500–560 statt 6 Eich-Stäbchen). σ0 steigt beim Abbruch noch um ~0,02 nm je Runde.
- Hinweis: χ² hier ist nicht mit A14 vergleichbar (gebinnt: 16× weniger Rauschen je Pixel, Modellfehler treten stärker hervor).
  χ² ≈ 11 heißt: systematische Abweichungen dominieren (u. a. eine Breite für alle Fasern). Untergrund-Median −620 … −870 Counts.
- Entschieden (Nutzer, 2026-11-13): Verbinden für den Renderer weglassen (RECON_AUTO_LINK False; die Verbindungsregel bleibt für
  Kontur- / Persistenzlänge); Renderer übernehmen: exp, k = 0, σ0 5,84 nm, A0 an der obersten Lage 65 771 Counts für Bild 013
  (`RECON_RENDERER_*`; A0 gilt nur für 013, hängt von Kontrast / Helligkeit des Detektors je Bild ab).
- Effizienz (gemessen, RTX 3060 Ti, float64): 542 000 Einträge, 1,42 Mio. Verdeckungspaare (ungebinnt 8,7 Mio. / 22,9 Mio.),
  2 422 Parameter; eine Auswertung mit Gradient 32 ms (vorwärts 11 ms). Eichung 13 Runden ≈ 3,3 min ≈ 5 800 Auswertungen; mit
  festem Renderer braucht ein Bild nur den z-Schritt: 300 Iterationen ≈ 15 s (erste Ganzbild-Anpassung: 1 289 s).
- Noch nicht umgesetzt: der übernommene Renderer ist in der Serie (pipeline.run_array, Gesetz lin, Breite je Stäbchen, k frei) noch
  NICHT eingebaut; A0 je Bild muss dort weiter angepasst werden.
- OFFEN (Nutzer): Serie auf diesen Renderer umstellen (ändert alle nachfolgenden Ergebnisse und Caches)?

## A16. Zeitprofil der Rekonstruktion am Hauptbild 013 (Nutzer, 2026-11-13: „wie wird der Renderer und die Konstruktion
effizienter … gehe dazu das Hauptbild durch und zeige die Zeit an – dann mache Vorschläge“; Serie erst danach umstellen)

Gemessen (RTX 3060 Ti, Sitzungs-Skript `profile_main_image.py`, nichts im Repo geändert), neuer Weg = Linien in voller Auflösung,
Anpassung 4 × 4 gebinnt mit dem übernommenen Renderer:
- Linien finden 48,0 s: Hessian 0,23, Schwelle + Grat 0,25, Skelett 1,93, Verknüpfen 0,15, **Feinjustierung je Linie 45,4 s**
  (`centerlines.refine` glättet das GANZE Bild für jede der ~800 Linien neu).
- Linien auf dem gebinnten Bild: 1,6 s, aber nur 493 statt 773 Linien (16,9 statt 33,8 µm; 62 % der Länge) → nicht brauchbar.
- Stäbchen-Geometrie 1,19 s, Sparse-Bild 0,17 s, Startwerte 0,12 s.
- z-Schritt 300 Iterationen 16,9 s (306 Auswertungen à 31 ms; ~40 % der Zeit ist L-BFGS-Verwaltung). Konvergenz gegen 1 500 Iterationen
  (79,8 s): Startwerte Median |Δz| 5,1 nm / 90 % 15 nm; 50 It. 0,27 / 5,9; 100 It. (4,7 s) 0,11 / 2,2; 200 It. (9,6 s) 0,04 / 0,83;
  300 It. 0,02 / 0,36. Maximum 200–290 nm: einzelne unsichtbare Stäbchen laufen ohne Grenze weg.
- Eine Auswertung: vorwärts 9,4 ms (Rendern 5,6, davon Verdeckungspaare 2,2; Score 3,5), rückwärts 21,5 ms. float32 auf der GPU
  25,7 statt 30,9 ms (F gleich bis 4e-8); CPU float64 141 ms, float32 74 ms.
- Kreuzungen 0,16 s, **Tiefenskala aus Kreuzungen 12,9 s** (3 Dicken-Varianten × Nelder-Mead mit 8 Starts + 61 Profilpunkten),
  Fibrillen + Persistenz 0,46 s, Abbildungen 1,63 s. Summe ≈ 82 s.
- Vorschläge (an den Nutzer, nichts umgesetzt): (1) Bild in `refine` einmal glätten (−45 s, Ergebnis gleich); (2) Tiefenskala nur
  für die gewählte Dicke (−9 s); (3) z-Schritt mit Abbruchkriterium statt fester 300 Iterationen (−7 … −12 s); (4) Tiefe unsichtbarer
  Stäbchen begrenzen; (5) später: direkter linearer Ansatz für die Amplituden statt L-BFGS; (6) float32 / float16 lohnt nicht
  (17 %), CPU 4,6× langsamer; (7) Linien nicht auf dem gebinnten Bild suchen. Mit (1)–(3) ≈ 20 s je Bild.

## B. Pausierte Aufgabe: Gesamtsimulation (Netzwerk → SEM → HyPoPy → Diffusion)

Auf Wunsch des Nutzers am 2026-10-12 pausiert. Nicht ohne Auftrag fortsetzen.

Erledigt:
- Netzwerkgenerator (Port von `3D_Print_Hydrogel`, periodisch), SEM-Modell (`hydrosim/sem.py`),
  HyPoPy-Brücke, Referenz (11 CPT-Bilder, Lauf 20261008_205336, Werte reproduzieren den Lauf exakt),
  GPU-Abstandsfeld (Fehler ≤ 0.006 nm), 3D-Geometrie, BD-Diffusion (1.7·10⁹ Schritte/s),
  10 Validierungstests bestanden (`tests/test_validation.py`).
- Parameterstudie `scripts/historical_fits/sem_parameter_fit.py` (Cache `sem_sweep.pkl`) und Verfeinerung
  `scripts/historical_fits/sem_parameter_refine.py` (Cache `sem_refine.pkl`); Figuren
  `sem_fit_measures_vs_densification.pdf`, `sem_fit_score.pdf`, `sem_fit_refinement_score.pdf`.

Befunde:
- Bei 20 mg/mL (φ = 1.48 %) bedecken Fibrillen in 33 nm Tiefe nur ~4 % des Bildes; gemessen ~85 %.
  Passend ist eine Verdichtung q = φ_SEM/φ_nass ≈ 30 (φ_SEM ≈ 0.45), z. B. durch CPT-Schrumpfung.
- Lose Kategorie passt bei q ≈ 20, restriktive bei q ≈ 30: kein einzelnes q trifft beide.
- Formabweichung (Zirkularität, Solidität) verschwindet weitgehend, wenn die simulierten Bilder
  wie die Referenz vorverarbeitet werden (Median: Blur 3.1 px, Sharpen 1.9, CLAHE 0.04).
- Gewählt (PROPOSED, offen): q = 30, Lp = 500 nm, oberste Lage 5.5 nm (Rand des getesteten Bereichs).

Offen / nächster Schritt:
- `scripts/historical_fits/network_states.py` (beide Zustände: nass, sem_fit) ist geschrieben; ein verkleinerter
  Rauchtest lief bis zum HyPoPy-Batch und wurde dann pausiert. Danach `scripts/figures/figures.py`
  (fig_sem, fig_pores, fig_diffusion, fig_ratio, fig_network noch nicht an echten Daten getestet).
- README.md mit Methode, Validierung und Ergebnissen fehlt.
- Offene Entscheidungen für den Nutzer: Zielgrößen und Gewichte des Fits; Vorverarbeitung ja/nein
  für den Vergleich; Wahl q / Lp / Tiefe der obersten Lage; Brinkman-Modell ist für φ > 0.394
  undefiniert (betrifft sem_fit); Durchmesserverteilung 12.5 ± 0.75 nm (erster Start).

## Hinweise für die Umgebung
- `.venv` (Python 3.12): numba-cuda (GPU-Kernel), torch 2.11 cu128, HyPoPy wird nur gelesen
  (`../HyPoPy/software`), Hydrogel-Data-Analysis nur gelesen (DLS-Labels, SIZE_COLORS, Stil).
- Windows-GPU-Watchdog: CUDA-Kernel unter ~1 s pro Aufruf halten (siehe `diffusion.py`, `max_iter`).
- Der PC ging während langer Läufe in den Ruhezustand (02:58–09:44); lange Läufe im Hintergrund
  starten und den Fortschritt im Log prüfen.
- Ergebnisse nie ins Repo schreiben; die SEM-Rohdaten bleiben unverändert.


## A18. Erster Strukturversuch, durch A19 korrigiert

Die 52 Skriptimplementierungen wurden nach Aufgaben verschoben. Der erste Versuch behielt
52 Weiterleitungsdateien und ergänzte sieben Re-Export-Module. Der Nutzer beanstandete dies
als keine ausreichende Bereinigung. Diese zusätzlichen Schichten sind in A19 entfernt.

AGENTS.md und CLAUDE.md wurden nicht geändert; eine vorherige automatische Prüfung lehnte
Änderungen an diesen Arbeitsanweisungen ab. Aktuelle physische Pfade stehen in scripts/README.md.

## A19. Korrektur: echte Dateien statt zusätzlicher Verweisschicht (2026-11-14)

Auftrag/Korrektur: docs/task_repository_cleanup.md. Nutzer verlangt das verworfene Fourier-Experiment vollständig zu entfernen und beanstandet die Weiterleitungsschicht.

- [x] 52 zusätzliche Weiterleitungsskripte und ihre drei alten Ordner entfernt; zuvor jede echte Implementierung gegen den vorherigen ausführbaren AST geprüft.
- [x] Sieben reine Re-Export-Module entfernt; die ursprünglichen mathematischen Module bleiben direkt erhalten.
- [x] Experiment vollständig aus Code, Skripten, Konfiguration, Tests und spezieller Dokumentation entfernt. Keine übersprungenen Experimenttests verbleiben.
- [x] Alle 52 tatsächlichen Skriptmodule erfolgreich importiert; fünf Strukturtests bestanden.
- [x] Dokumentschichten ohne Weiterleitungen/Fassaden berichtigt. Aktuelle Einstiegspunkte direkt unter scripts/<Fachgebiet>/.
- [x] Wissenschaftliche Funktionen, Signaturen, aktive Parameter sowie Cache-/Ergebnispfade unverändert. Die ausdrücklich verworfenen Experimenteinstellungen sind gelöscht.
- [x] Abschließender Gesamttest: **57 bestanden**, keine übersprungenen Tests, 11 bestehende Warnungen, 244,45 s.
- [x] Abschließende Pfad-/Syntax-/Verweiskontrolle bestanden: zehn echte Skript-Fachordner, keine alten Weiterleitungsordner, keine aktiven Experimentverweise oder defekten Dokumentationslinks.

Die erste Änderung war eine Umsortierung mit zu viel Kompatibilitätsschicht, keine inhaltliche
Entflechtung des gesamten numerischen Codes. Das ist ausdrücklich so dokumentiert.
Vorhandene algorithmische Varianten (z. B. Renderer und FullFit gemeinsam in sparse.py) sind
nicht wissenschaftlich verändert oder automatisch zusammengelegt worden.

Bestehende fachliche Punkte bleiben: neue Renderer-Eichung noch nicht in Serie übernommen;
network_statistics_20mg.json wird im alten Hauptlauf nicht selbst erzeugt. Ergebnisdateien auf E:
und die fremden Repositories bleiben unverändert. Keine neuen Produktionsläufe.


## A20. Vorhandene Funktionsdefinitionen tatsächlich aufteilen (2026-11-15)

Nutzerpräzisierung wörtlich in docs/task_repository_cleanup.md: neue Module erlaubt, Funktionen nicht ändern, nach Bereichen aufteilen, leere Dateien löschen. Keine zusätzlichen Fassaden.

- [x] 30 vorhandene Definitionen/Konstanten physisch verschoben; Signaturen, Defaults, Formeln und Bedingungen beibehalten, nur Verweise/Importe auf neue Orte verdrahtet.
- [x] recon/initial_guess.py: tatsächliche Ausschnitt-Startwerte (rod_brightness, background_start, start_scene).
- [x] recon/initial_guess_full.py: tatsächliche Gesamtbild-Startwerte (start_values).
- [x] recon/renderer_sparse.py: tatsächlicher Sparse-Vorwärtsrenderer/Geometrie/Bildbewertung; alter sparse.py-Pfad gelöscht. Dichter Renderer bleibt renderer.py.
- [x] recon/z_placement.py: tatsächliche FullFit-Klasse sowie Block-Kovarianz und Farbgruppen. Crop-Fit/Wechselschleifen bleiben optimize.py.
- [x] recon/uncertainty.py: tatsächliche Hessian-/Laplace-/Profil- und Renderer-Ziehungsfunktionen aus optimize.py.
- [x] recon/backend_full.py: vorhandene Geräte-/Datentypauswahl und _t. Gemeinsamer veränderlicher Zustand bleibt erhalten, insbesondere CPU-Kachelprozesse; keine voneinander abweichenden DEVICE-Kopien.
- [x] hydrosim/transport_analysis.py: acht tatsächliche Messstatistik-/Amsden-/Exponentenfunktionen und zwei vorhandene Fit-Konstanten aus scripts/diffusion/amsden_fit.py.
- [x] hypopy_bridge.cross_sections: Originalfunktion aus scripts/diffusion/cube_complete_run.py; benutzt unverändert HyPoPy-eigene Funktionen.
- [x] Alle Aufrufer/Importe angepasst, 52 tatsächliche Skriptmodule erfolgreich importiert. Kein alter Kompatibilitätspfad für sparse.py ergänzt.
- [x] Strukturvergleich über 1320 ausführbare Anweisungsblöcke einschließlich der ursprünglichen Validierungstests bestanden. Nur dokumentierte Referenzverdrahtung, Importe und Docstrings werden normalisiert. Die Prüfung erkannte zwei fehlende Abhängigkeitsimporte; diese wurden vor numerischer Nutzung ergänzt.
- [x] Sechs gezielte Strukturtests bestanden, einschließlich gemeinsamem CPU-Backend mit realem Startwert-/Render-/Fit-Aufruf.
- [x] README-Dateien und vollständige Funktions-/Skriptkataloge auf tatsächliche Definitionsorte aktualisiert.
- [x] Abschließende vollständige Suite: **58 bestanden**, keine übersprungenen Tests, 11 bestehende Warnungen, 307,42 s (2026-11-15).
- [x] Drei temporäre Umbau-/Dokumentationshilfen, die ersetzte alte Prüffixture und Bytecode für den entfernten sparse.py-Pfad gelöscht. Dokumentationslinks, Syntax und Diff-Format geprüft; keine defekten Links.

Rod/Crop-Datenklassen, Scene und Network behalten ihre bisherigen Module. Die bestehenden Skripte speichern für die verlagerten Fit-Schritte Zustands-Dictionaries/Arrays. Keine Änderungen an gemessenen Daten, Ergebnisordnern, wissenschaftlichen Caches oder fremden Repositories. Keine Produktionsläufe gestartet.
Die Übernahme der neuen Renderer-Eichung in die Serie und die Erzeugung von network_statistics_20mg.json bleiben separate fachliche Punkte.


## A21. Vorschlag: drei Ordner mit maximal fünf Startskripten (2026-11-15)

Auftrag: docs/task_three_folder_proposal.md. Nutzerpräzisierung: „Nur ausführbare Skripte begrenzen; Bibliotheksmodule separat“. Ergebnis: docs/proposal_three_script_folders.md.

- [x] Alle 52 ausführbaren Skripte sowie Bibliothek/Tests statisch erneut geprüft: Definitionen, Referenzen mit Modulauflösung, identische AST-Körper und Aufgaben-/Datenabhängigkeiten.
- [x] Zwei öffentliche Definitionen ohne erkennbaren Repository-Aufrufer gefunden: report_batch.fig_depth_statistics und report_batch.connectivity. Dies ist kein Nachweis fachlicher Überflüssigkeit/externer Nichtbenutzung. Empfehlung: Tiefenabbildung je Bedarf entfernen oder einbinden; Konnektivität eher in die Summary aufnehmen.
- [x] Zusammenführungskandidaten belegt: _wq (pipeline/report_recal), cache(stage) (cube_complete_run/figures_cube), user_amsden (zwei Figuren-Skripte), _crop (bei beibehaltener Crop-Konfiguration). Unterschiedliche globale OUT/CACHE/LOG und Geräte-Kontexte ausdrücklich ausgeschlossen von blindem Dedup.
- [x] Ähnlich benannte Funktionen mit unterschiedlichem Verhalten geprüft: locate bool vs Gleichheitsanteil, stats SD/n vs mean_se SE, unterschiedliche STL-/Poren-Randbedingungen.
- [x] Historische Fits, Zylindervergleich, iterative Fibrillen und Apartment-Benchmark separat bewertet; keine Entfernung ohne fachliche Entscheidung. Zylindervergleich wird tatsächlich noch aufgerufen und getestet.
- [x] Konkretes Ziel: 14 Startskripte, verteilt 5/5/4 auf 1_reconstruction, 2_simulation und 3_evaluation. Vollständige Zuordnung 52→14 mit Assertions auf vollständige/eindeutige Abdeckung geprüft. Keine zusätzlichen Archiv-/Weiterleitungsordner eingeplant.
- [x] Bedeutung von Varianten, Prozessisolation, gemeinsamem Gerätezustand und bisherigen Cache-/Ausgabewegen im Vorschlag erläutert.
- [x] Nur Vorschlagsdokumente und PLAN geschrieben; keine Berechnungen, Parameter, Tests oder Startdateien geändert. Deshalb kein numerischer Neulauf nötig.

Offene fachliche Entscheidungen vor Umsetzung: historische Verdichtungsfits noch neu rechnen? Tiefen-/Neigungsplot benötigt? Konnektivität regulär auswerten? Optionale Modell-/Benchmarkzweige weiterhin behalten (Vorschlag: zunächst ja). Nutzerentscheidung/Weiterarbeit abwarten; keine eigenmächtige Löschung.
