"""Fixed text blocks of report.md (German, language of the user); numbers come from report.py."""
from __future__ import annotations

from .. import config as C

HEADER = """# SEM-Renderer für Stäbchen – Iteration 1: Kalibrierung des Bildgebungsmodells

Auftrag: `docs/task_sem_rod_renderer_iteration1.md` (Simulations-Repo). Entscheidungen des Nutzers vom
2026-10-12: Kalibrierung nur auf den Ausschnitten 1–3; Ausschnitt 4 erst danach als Test, zuerst mit
2 ausgewählten Stäbchen (Rest maskiert, Stufe 4a), dann mit allen Stäbchen (Stufe 4b); die kurzen
Randstücke in 1 und 3 sind eigene Stäbchen mit eigenem z-Profil.
Erzeugt von `scripts/1_reconstruction/sem_rod_calibration_iter1.py`; Code-Kopie unter `code/`.
"""

DATA = f"""## Daten

- 4 Ausschnitte (uint16, einkanalig) aus `20mg_50nm_500kx_013.tif` (FEI, Pixel {C.RECON_PIXEL_NM} nm, 2 kV,
  Detektor T1 Modus A+B, Signal laut Metadaten „BSE“, WD 4.17 mm, 12.5 pA, Dwell 5 µs).
- Die Segmentierung liegt als ImageJ-Overlay-Polylinien in den Ausschnitten. Die Pixelwerte werden aus
  dem Original gelesen: Die Ausschnitte sind pixelgenaue Kopien des Originals, außer 189 Pixeln einer
  eingebrannten ROI-Linie in Ausschnitt 1, die im Original nicht vorhanden ist. Damit muss nichts
  maskiert werden.
- XY-Mittellinie: Polylinie, alle {C.RECON_RESAMPLE_PX} px neu abgetastet. Enden, die weniger als
  {C.RECON_BORDER_PX:g} px vom Rand entfernt sind, verlassen den Ausschnitt und werden um
  {C.RECON_EXTEND_PX:g} px nach außen verlängert. Andere Enden sind echte Stäbchenenden (unscharfer Abschluss).
- Rauschmodell aus dem ganzen Original (zweite Differenzen, `reference.noise_model`):
  var = a + b·I. Die Rauschkorrelation zwischen Nachbarpixeln ist nahe 0 (weißes Rauschen).
- Abbildung: `segmentation_centrelines.png`.
"""

MODEL = f"""## Renderer-Modell

**Stäbchen.** Die XY-Mittellinie ist fest. Frei ist nur die Tiefe z(s) der Stäbchen-Oberseite entlang der
Bogenlänge s: ein natürlicher kubischer Spline durch 2–4 Knoten (L < 25 nm: 2 Knoten = Offset + Neigung,
also die Randstücke; 25–50 nm: 3; ≥ 50 nm: 4). z = 0 ist der höchste Punkt aller Stäbchen der
Trainings-Ausschnitte 1–3 (gemeinsame Referenz, weil alle Ausschnitte aus demselben Bild stammen).
Die Testausschnitte werden im selben Bezugssystem gefittet und dürfen z < 0 haben.

**Bildentstehung (Gauß-Strich, global für alle Ausschnitte).** Pro Stäbchen und Pixel mit Abstand d zur
Mittellinie:

- Breite σ(z)² = σ0² + (k·z)² (tiefer = breiter / unschärfer),
- Deckkraft α = exp(−d²/2σ²), an echten Enden mit Φ(u/σ) abgeschlossen,
- Emission E = A(z)·α mit A(z) = A0·exp(−z/λ) („exp“) oder A0·(1 − z/D) („lin“, das Gesetz aus
  `hydrosim/sem.py` mit D = 33 nm und Exponent 1),
- Verdeckung als „over“-Komposition: Ein Stäbchen wird von jedem höheren Stäbchen mit (1 − α) abgedeckt.
  Die Tiefenordnung ist weich, sigmoid(Δz/τ) mit τ = {C.RECON_ORDER_TAU_NM} nm, damit sie differenzierbar bleibt.
- Hintergrund b pro Ausschnitt: tiefere, nicht segmentierte Fibrillen; das ist eine Szenen-, keine
  Renderer-Größe. Er wird von allen Stäbchen abgedeckt: I = b·Π(1 − α_j) + Σ E_k·O_k.
- Detektor: linear. Unter 0 schneidet das Gerät ab (in Ausschnitt 3 sind 2 % der Pixel = 0), daher wird
  der zensierte Erwartungswert E[max(X, 0)] verwendet.

Globale freie Parameter: A0, σ0, k. Pro Stäbchen: 2–4 z-Knoten. Pro Ausschnitt: b.

**Warum ein Gauß-Strich und kein Zylinder.** Zuerst wurde ein physikalischer Zylinder getestet: Radius r,
Querprofil (1 − (t/r)²)^(β/2), das Projektionsdicke (β = 1, BSE-artig), flaches Profil (β = 0) und
SE-Kantenüberhöhung (β < 0) enthält; jeder Oberflächenpunkt wird mit seiner eigenen Tiefe gedämpft.
Bei freiem β lief β gegen ∞ (das Profil wird zur Gauß-Linie). Bei festem β fiel die Dämpfungslänge λ auf
0.3–0.65 nm (Tabelle unten). Der Fit benutzt die Tiefendämpfung der Flanken also, um ein spitzes Profil zu
formen, und vermischt dabei Profilform und Tiefe; z-Unterschiede zwischen Stäbchen würden zu Bruchteilen
eines nm. Das gemessene Querprofil ist gaußförmig mit σ0 = 4.2 nm (FWHM ≈ 9.9 nm, kleiner als der nasse
Durchmesser von 12.5 nm). Der Gauß-Strich trennt Form (σ) und Tiefe (A, σ-Zunahme) sauber und ist die
Startidee des Auftrags.

**Tiefenskala: was das Bild bestimmen kann.** Für den Gauß-Strich ist das Bild exakt invariant unter
(z, λ, k) → (c·z, c·λ, k/c). Getestet mit c = 0.5 und 2: Bilddifferenz 0 counts
(`test_rod_depth_scale_symmetry`). Helligkeit und Breite legen also nur die optische Tiefe τ = z/λ fest,
nicht z in nm. Mit freiem Exponenten ist auch das Potenzgesetz bei festem D praktisch invariant: Im
synthetischen Test lag die Skala je nach Rauschen um den Faktor 0.4–1.7 daneben. Deshalb ist die Skala
fest gesetzt. Für „exp“ gilt λ = 33 nm / ln 10 = {C.RECON_LAMBDA_NM:.2f} nm (VORSCHLAG: Das Signal fällt
bis zur vom Nutzer festgelegten sichtbaren Tiefe von 33 nm auf 10 %, etwa 3 Rausch-SD). Für „lin“ gilt
D = 33 nm. Alle z in nm skalieren linear mit diesem Wert; τ ist die gemessene Größe.
"""

SHAPE_DISCUSSION = """Der Gauß-Strich (3 globale Parameter) erreicht ein ähnliches F wie die Zylinder (5 freie Parameter),
ohne Tiefe und Profilform zu vermischen. Die Zylinder-Fits zeigen: Mit freiem λ wird λ unphysikalisch
klein (Spalte „Parameter“).
"""

SCORE = f"""## Bewertungsfunktion

S = (χ²_Profil + 2·Prior)/N_Bins + {C.RECON_W_NCC:g}·(1 − NCC) + {C.RECON_W_GRAD:g}·(1 − G), Gewichte vor dem Fit festgelegt.

1. **Querprofile entlang der Mittellinie (Hauptterm).** Pixel bis ±{C.RECON_PROFILE_HALF_NM} nm um jedes
   Stäbchen werden nach Bogenlänge ({C.RECON_PROFILE_BIN_S_NM:g}-nm-Abschnitte) und Abstand (1 px)
   gemittelt; gemessenes und simuliertes Mittel werden mit dem Detektorrauschen des Mittels verglichen (χ²).
   Begründung: Genau Helligkeit, Breite und Form des Querprofils entlang des Stäbchens tragen die
   z-Information. Die 4-nm-Mittelung glättet die Perlstruktur der Fibrillen. Alles, was nicht an einem
   segmentierten Stäbchen liegt, zählt nicht („nicht von weiteren Graustufen ablenken lassen“).
   χ²/N = 1 bei perfektem Modell.
2. **NCC auf geglätteten Bildern** (Gauß {C.RECON_SMOOTH_PX} px, im Fenster ≤ {C.RECON_WINDOW_NM} nm um die
   Stäbchen): Gesamtmuster, unempfindlich gegen Offset und Verstärkung, Rauschen unterdrückt.
3. **Gradientenähnlichkeit** G = Σ g_mess·g_sim / Σ |g_mess||g_sim| (Sobel auf geglätteten Bildern):
   Kanten, Enden und Kreuzungen (welches Stäbchen oben liegt) am richtigen Ort und in der richtigen Richtung.
4. **Glattheit von z(s)**: Prior der wurmartigen Kette (Lp/2)·∫z''² ds mit Lp = {C.RECON_PRIOR_LP_NM:g} nm
   (negative Log-Dichte der Biegung einer Kette mit dieser Persistenzlänge).

Für Fit und Unsicherheiten gehen die Ausschnitte mit N_Bins/2 gewichtet ein (F = Σ N·S/2). Damit ist der
Profilterm eine echte Gauß-Log-Likelihood; NCC und G wirken als zusätzliche Strafterme.
"""

OPTIMISATION = f"""## Optimierung

- L-BFGS (strong Wolfe) in PyTorch, float64, analytische Gradienten. Auf der CPU, weil die Ausschnitte
  klein sind; auf der GPU dominieren die Kernel-Starts (doppelt so langsam).
- Startwerte: z jedes Stäbchens aus seiner mittleren Helligkeit (Inversion von A(z)); b = 20. Perzentil.
  Multi-Start über k ∈ {C.RECON_K_STARTS} (Mehrdeutigkeit hell/scharf vs. dunkel/unscharf).
- Wechselschleife je Runde: z-Schritt (alle Stäbchen, Renderer fest; in Runde 1 mit Basin-Hopping je
  Stäbchen um {C.RECON_Z_HOPS_NM} nm), Renderer-Schritt (z fest), dann ein gemeinsamer Polierschritt.
  Begründung: Die reine Wechselschleife zickzackt im fast entarteten Tal. Im synthetischen Test lag F
  nach 2 Runden bei 1418, am Optimum bei 1055.
- Stopp: Test-Score verbessert sich über 2 Runden um < {C.RECON_STOP_REL:.0%}, höchstens {C.RECON_MAX_ROUNDS} Runden.
- Kreuzvalidierung leave-one-crop-out über 1–3: Renderer auf zwei Ausschnitten kalibrieren, auf dem
  dritten nur z und b fitten, dessen Score ist der Test-Score.
- Unsicherheiten: Hessian (autograd) des F am Optimum. Kovarianz = s²·H⁺, s² = reduziertes χ² des
  Profilterms (fängt Modellfehler und Fibrillentextur ab); die Eichrichtung (gemeinsame Verschiebung aller
  z) ist herausprojiziert. Dazu Profil-Likelihoods (Parameter fest, alles andere neu gefittet) für jeden
  Renderer-Parameter, die mittlere Tiefe jedes Trainings-Stäbchens und die Tiefenskala. Für Ausschnitt 4:
  bedingte Laplace-Kovarianz (Renderer fest) plus Streuung über {C.RECON_RENDERER_SAMPLES} Renderer-Ziehungen
  aus dessen Kovarianz.
- Validierung vorab (`tests/test_validation.py`, alle bestanden): Querprofil = geschlossene Form
  (Fehler 7·10⁻¹² counts), zensierter Mittelwert vs. Monte Carlo, Zylinder-Quadratur, Verdeckung an
  Kreuzungen, z-Rückgewinnung bei bekanntem Renderer (Fehler ≤ 0.36 nm), Kalibrierung aus unbekannten
  Startwerten (σ0, A0, k und mittleres z auf ≤ 0.05 nm), exakte Skalensymmetrie.
"""


CROSSINGS = """Lesart: Liegen zwei Stäbchen an einer echten Über-/Unterkreuzung übereinander, sind ihre Achsen
mindestens einen Fibrillendurchmesser auseinander. Δz < 1 nm (4-R4/4-R5) ist keine Kreuzung, sondern
eine Verschmelzung am hellen Fleck unten links in Ausschnitt 4. 1-R0/1-R4 (Untergrenze 19 nm, verträglich
mit 33 nm) betrifft das Randstück an der nicht segmentierten hellen Struktur und ist unzuverlässig. Die
drei übrigen Kreuzungen (1-R0/1-R1, 1-R0/1-R3, 4-R0/4-R6) hätten mit D = 33 nm nur 3–8 nm Abstand. Das ist mit 12.5 nm
Durchmesser nur verträglich, wenn die Skala mindestens 50–140 nm beträgt oder wenn die Fibrillen an
den Kreuzungen verschmolzen bzw. nach der CPT-Trocknung abgeflacht sind. Diese Prüfung ist die einzige
Information über die absolute Skala, die das Bild liefert, und sie spricht gegen D = 33 nm, wenn die
Kreuzungen frei sind.
"""


def determinability(results, scale, law):
    unc = results["unc"]
    dF = ", ".join(f"{s:.1f} nm: {d:+.1f}" for s, d in unc["prof_scale"])
    dFt = ", ".join(f"{s:.1f} nm: {d:+.1f}" for s, d in unc.get("prof_scale_tau", []))
    sym = "λ" if law == "exp" else "D"
    return f"""## Bestimmbarkeit von z

- **Absolute Tiefenskala: nicht bestimmbar.** Profil der Skala {sym} (alle anderen Parameter neu
  gefittet), ΔF: {dF}. Wird die numerische Ordnungstemperatur τ mitskaliert, ergibt sich ΔF: {dFt}.
  Das ist exakt der Prior P·(c² − 1) mit P ≈ 9: Die Daten selbst enthalten keine Information über die
  Skala. Die scheinbare Krümmung im ersten Profil kam allein von τ und vom Prior. Alle z in nm gelten
  nur unter {sym} = {scale:.0f} nm und skalieren linear mit diesem Wert.
- **Absolute Lage unter der Schnittfläche: nicht bestimmbar.** z = 0 ist das hellste Stäbchen, nicht die
  Probenoberfläche. Die Referenz fällt hier auf das 7.6-nm-Randstück 1-R4 neben einer großen, nicht
  segmentierten hellen Struktur und ist deshalb wacklig.
- **Relative Tiefen, statistisch:** extrem scharf. Die Profil-Likelihood der mittleren Tiefe steigt bei
  ±6 nm um ΔF > 500; Laplace-SD 0.1–0.4 nm, bei 4b inklusive Renderer-Unsicherheit 0.2–0.8 nm. Diese
  Zahlen sind Scheinpräzision: Das reduzierte χ² ist 11, das Modell erklärt die Profile also nicht im
  Rauschrahmen, und systematische Fehler dominieren.
- **Relative Tiefen, systematisch (die ehrliche Unsicherheit):**
  - Ausschnitte 2 und 3: Beim Auslassen des Ausschnitts (Renderer nur aus den anderen) ändert sich z um
    ≤ 0.2 nm, bei seitlicher Verschiebung der Mittellinie um ≤ 0.4 nm. Robust.
  - Ausschnitt 1: Beim Auslassen ändern sich die Tiefen um +14 bis −31 nm. 1-R1, 1-R2 und 1-R4 liegen
    am Rand einer großen, nicht segmentierten hellen Struktur; ihre Querprofile sind Helligkeitsrampen,
    keine Stäbchen (`profiles_training.png`). Ausschnitt 1 trägt damit zur Kalibrierung vor allem die
    Helligkeitsskala A0 bei, seine eigenen z sind nicht belastbar.
  - Ausschnitt 4: 4a und 4b stimmen überein (4-R0: 20.9 / 20.5 nm, 4-R6: 28.0 / 28.2 nm); die übrigen 10
    Stäbchen verschieben die beiden ausgewählten also kaum. 4b hat S = 23, weil große helle Bereiche
    (Ecken oben rechts, unten links) nicht segmentiert sind.
- **Breite als Tiefensignal:** k → 0 (Profil-Intervall k ≤ 0.016). Die scheinbare Breite wächst nicht
  messbar mit der Tiefe, das ganze z-Signal ist die Helligkeit. Die Mehrdeutigkeit hell/scharf vs.
  dunkel/unscharf tritt daher nicht auf. Zugleich fehlt damit ein zweites, unabhängiges Tiefenmaß.
"""


DISCUSSION = """## Zusammenfassung

- Ein globaler Renderer (A0, σ0, k bei fester Skala) beschreibt alle Ausschnitte desselben Bildes; die
  Kreuzvalidierung zeigt mäßigen Übertrag (Test-S 11.6–15.3 vs. Training 10.1–14.8). Das lineare Gesetz
  aus `sem.py` (D = 33 nm) ist knapp besser als das exponentielle (mittleres Test-S 13.6 vs. 14.1).
- Was ein Einzelbild über die Tiefe sagt, ist die relative optische Tiefe τ: welches Stäbchen weiter
  vorne liegt und um welchen Bruchteil der Skala. Die Rangfolge der Ausschnitte (1 vorne, dann 2 und 3)
  hängt an der Referenz in Ausschnitt 1 und ist deshalb vorsichtig zu lesen. Innerhalb von Ausschnitt
  2, 3 und 4 sind die relativen Tiefen robust.
- Die absolute Skala in nm kommt nur von außen. Die sterische Prüfung an Kreuzungen spricht für eine
  größere Skala als 33 nm, sofern die Kreuzungen frei sind.
"""


IMPROVEMENTS = """## Verbesserungsvorschläge

1. **Tiefenskala von außen festlegen.** Am direktesten: ein Kippserienpaar (z. B. ±5°) derselben Stelle.
   Die Parallaxe liefert z in nm, und τ aus dieser Iteration lässt sich daran eichen. Alternativ die
   Kreuzungen als Nebenbedingung (Δz ≥ Durchmesser) mit in den Fit nehmen; das legt die Skala fest,
   sobald man annimmt, dass die Kreuzungen frei sind.
2. **Nicht segmentierte helle Strukturen behandeln.** Der größte Modellfehler ist nicht der Renderer,
   sondern die Szene: Helle Nachbarstrukturen (Ausschnitt 1 links, Ausschnitt 4 Ecken) erscheinen als
   Helligkeitsrampen in den Profilen und ziehen Stäbchen nach oben. Entweder mit segmentieren (als
   breite Objekte) oder maskieren, oder den Hintergrund als glattes Feld statt als Konstante modellieren.
3. **XY freigeben (nächste Iteration ohnehin geplant).** Schon eine seitliche Verschiebung je Stäbchen
   senkt S in Ausschnitt 1 von 10.1 auf 8.2 und ändert z um bis zu 3.7 nm (1-R2). Danach Richtung und
   Krümmung frei, dann die Persistenzlänge.
4. **Breite pro Stäbchen.** Die Querprofile zeigen Stäbchen gleicher Helligkeit mit verschiedener Breite
   (3-R0 schmal, 3-R1 breit). Ein Radius pro Stäbchen (Durchmesserverteilung 12.5 ± 0.75 nm) bzw. eine
   Breite pro Stäbchen mit Prior würde das trennen und die z-Schätzung von der Breite entlasten.
5. **Perlstruktur.** Die Fibrillen sind perlschnurartig; die 4-nm-Mittelung glättet das nur. Ein
   Helligkeitsmuster entlang s (z. B. periodisch, als Störterm) würde das reduzierte χ² senken und die
   Unsicherheiten ehrlicher machen.
6. **Mehr und bessere Trainings-Ausschnitte.** Isolierte Stäbchen ohne helle Nachbarn über einen großen
   Helligkeitsbereich (hell bis kaum sichtbar), dazu einige echte Kreuzungen. Ausschnitt 1 als
   Kalibrier-Ausschnitt ersetzen oder dort nachsegmentieren.
"""

OPEN = """## Offene Entscheidungen für den Nutzer

1. **Tiefenskala**: D = 33 nm (deine sichtbare Tiefe, im linearen Gesetz) oder λ = 14.3 nm (VORSCHLAG,
   exp-Gesetz) gelten weiter als Konvention. Alternativen: aus Kreuzungen eichen (Annahme: freie
   Kreuzungen) oder ein Kippserienpaar aufnehmen.
2. **Helligkeitsgesetz**: lin (gewählt, knapp besser in der Kreuzvalidierung) vs. exp.
3. **Ausschnitt 1**: als Kalibrier-Ausschnitt behalten, nachsegmentieren (helle Struktur links) oder
   ersetzen?
4. **Referenz z = 0**: hellstes Stäbchen (jetzt das Randstück 1-R4) oder ein festes, gut isoliertes
   Stäbchen (z. B. 2-R0)?
5. **Score-Gewichte** (10 / 5) und Prior Lp = 500 nm sind VORSCHLÄGE.
6. **Nächste Iteration**: XY (zuerst seitliche Verschiebung, dann frei), Breite pro Stäbchen, Behandlung
   nicht segmentierter heller Strukturen; in welcher Reihenfolge?
"""


FILES = """## Dateien

- `segmentation_centrelines.png`: Ausschnitte mit Mittellinien
- `crop_1/2/3/4a/4b.png|pdf`: gemessen | simuliert | Residuum/Rausch-SD | z-Profil (Band = ±1 SD;
  gestrichelt bei 1–3: z beim Auslassen des Ausschnitts; schraffiert bei 4: 16–84 % über Renderer-Ziehungen)
- `crop_*.json`: Parameter und Unsicherheiten je Ausschnitt
- `profiles_training.png`, `profiles_crop4b.png`: mittlere Querprofile gemessen vs. simuliert je Stäbchen
- `cross_validation.pdf`, `profile_likelihood.pdf`
- `model3d.json`: Mittellinien mit Tiefe (für die 3D-Ansicht)
- `run_log.txt`, `cache/` (Zwischenstände), `code/` (Kopie des Codes)
"""
