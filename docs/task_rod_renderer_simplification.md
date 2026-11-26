# Auftrag: Vereinfachung des Rod-Renderers und Refit, angewendet auf Bild 013 (2026-11-24)

Nachricht des Nutzers: „wende nur auf dem sem013 an:“ mit dem eingefügten Plan (wörtlich unten). Der Plan verweist auf den Tab
„Programmierauftrag“ desselben Dokuments: https://claude.ai/artifact/Esy18jCy2jwFzchb3QiVbm (Tabs „Plan“ und „Programmierauftrag“;
gelesen am 2026-11-24, Revision 9). Der Programmierauftrag legt Konfiguration (YAML je Lauf), Ausgabestruktur
(`runs/<run_name>/config.yaml, params.csv, global.json, metrics.json, decisions.jsonl, decisions.md, figures/`,
`compare/<a>__vs__<b>/`, `compare.py <lauf_a> <lauf_b>`), Abnahmekriterien A1–D1, das Entscheidungsprotokoll (Abschnitt 4), die
Diagnosebilder mit sechs Auswahlregeln (Abschnitt 5, k = 5), die Tests (Abschnitt 6) und die offenen Punkte (Abschnitt 7) fest.

## Plan (wörtlich)

> Plan: Vereinfachung des Rod-Renderers und Refit
> 24. Nov. 2026 · @Jonas
>
> Ziel und Grundregeln
> Der Zylinder-Renderer (rod_terms) soll durch ein Gauss-Profil ersetzt werden, dessen Form nur von z abhängt: E(d, z) = P(z) · exp(−d² / 2σ_eff(z)²). Bewertet wird über Δz pro Fibrille in nm, nicht über Residuen, denn ein vereinfachtes Modell erzeugt naturgemäß etwas höhere Residuen.
> Zwei Leitlinien:
> • Beim Modellvergleich haben beide Modelle dieselben Rods. Sonst vergleicht man unterschiedliche Rod-Sets statt der Modelle.
> • Rods werden erst nach der Modellentscheidung hinzugefügt. Sonst werden Modellfehler, etwa durch die gecappte Tiefe oder die vereinfachte Form, als „Phantom-Rods“ erklärt.
> Für jeden Lauf gleich: ein Bild, gleicher Bildausschnitt, gleiche Startwerte, gleicher Optimierer mit gleichem Seed und gleicher Iterationsgrenze. Nur das Modell ändert sich.
> Ausgabe pro Lauf:
> • params.csv: pro Rod x, y, z in nm, Orientierung, Länge, Helligkeit, eventuell r
> • metrics.json: Loss, Laufzeit, Iterationen, Speicher, z-Unsicherheiten
> • render.png und residual.png
> Phase C läuft erst, wenn das Modell feststeht; die Schleife fügt Rods hinzu, bis kein Kandidat mehr signifikant ist.
>
> Phase A: Ausgangsmodell sauber machen
> Die initialen Rods bleiben in dieser Phase fest. Ergebnis ist Referenz+: das volle Zylindermodell mit freier Tiefe und den Korrekturen.
> 1. A1 – Baseline: Status quo unverändert fitten und alle Parameter ausgeben.
> 2. A2 – Bestandsaufnahme, ohne neuen Fit: ρ = r/σ(z) pro Rod. Unter etwa 0,7 ist die Vereinfachung praktisch sicher. Wie viele Rods liegen exakt bei z = 0 bzw. am Cap? Parameter, die am Startwert oder an einer Grenze hängen. Korrelationen r ↔ σ₀ ↔ Helligkeit. z-Unsicherheit pro Rod in nm, aus der Hesse-Matrix. Damit ist klar, ob „wenige nm“ überhaupt messbar sind.
> 3. A3 – Tiefe freigeben: clamp(z, min=0) ersetzen. Variante a: abs(z), also symmetrischer Defokus. Variante b: z frei, mit eigenem k ober- und unterhalb des Fokus. Lohnt sich nur bei asymmetrischer PSF. Ausgabe: Wie viele Rods verlassen den Cap? Wie groß ist Δz pro Rod? Nahe am Fokus bleibt z grundsätzlich schwach bestimmt, weil σ(z) dort flach ist. Bei Variante a ist das Vorzeichen nicht unterscheidbar.
> 4. A4 – Weitere Korrekturen am vollen Modell: σ pro Stützstelle: sig(zq) statt sig(z); positive Parameter über softplus bzw. exp; numerisch stabiles α über abs(d) bzw. erfc; Prüfen, ob die Stützstellen reichen: r·Δφ < σ
>
> Phase B: Vereinfachtes Modell gegen Referenz+
> Beide Modelle laufen mit denselben Rods und denselben Startwerten. Entschieden wird über Δz pro Fibrille in nm.
> 1. B1 – Profilkompression, ohne Fit: Mit den Parametern aus Referenz+ die Querprofile über z rendern und an jedes einen Gauss anpassen. P(z) und σ_eff(z) mit der Formel vergleichen (unten). Den Bereich von ρ prüfen.
> 2. B2 – Vereinfachte Renderer fitten: Momentenangepasst: σ_eff(z) und P(z), r und β bleiben als Parameter. Empirisch mit 4 Parametern: s₀, k, P₀, z_att. r steckt dann in s₀. Die freigegebene Tiefe aus A3 wird übernommen.
> 3. B3 – Vergleich über z: Δz pro Fibrille in nm: vereinfacht gegen Referenz+. Kriterium: |Δz| ≤ wenige nm für alle Rods und kleiner als die z-Unsicherheit aus A2. Plots: z_vereinfacht gegen z_Referenz+, Δz gegen z (Verzerrung nahe am Fokus?), Δz gegen ρ (versagt es bei dicken Rods?). Zusätzlich: Δx/Δy, Laufzeit, Iterationen, Speicher. Residuen nur qualitativ ansehen: nicht ihre Höhe, sondern ob sie strukturiert sind, z. B. Doppelkanten entlang der Rods. Solche Muster würden in Phase C falsche Rods erzeugen.
> 4. B4 – Entscheidung: Kriterium aus B3 erfüllt: Das vereinfachte Modell wird Standard. Sonst: Hybrid, also Zylinder nur bei Rods mit großem ρ.
> Formeln für das momentenangepasste Modell (F = Fläche des Querprofils, b(z) = Helligkeit):
> σ_eff(z)² = σ₀² + (k z)² + r²/(β+3),  P(z) = b(z) F / (√(2π) σ_eff(z)),  F = r √π Γ(β/2+1) / Γ(β/2+3/2)
> Für β = 0, 1, 2 ist F = 2r, πr/2 bzw. 4r/3. Bis ρ ≈ 1 liegt der maximale Profilfehler gegenüber dem Zylinder bei höchstens 1,2 % der Spitzenhelligkeit.
>
> Phase C: Refit mit zusätzlichen Rods
> Nach dem initialen Fit der Rod-Positionen werden zusätzliche Rods eingesetzt, vor allem in tieferen Ebenen, um verbliebene Fehler zu erklären. Das geschieht mit dem in B4 gewählten Modell.
> 1. C1 – Schleife zum Hinzufügen: Residuenbild berechnen. Kandidaten suchen, gezielt auch breite, schwache Strukturen, also tiefere Ebenen. Kandidat als neuen Rod mit geschätztem z einsetzen. Alle Rods gemeinsam nachfitten. Den Rod nur behalten, wenn er signifikant ist: ΔBIC bzw. Likelihood-Test und Mindestkontrast gegenüber dem Rauschen. Wiederholen, bis kein Kandidat mehr signifikant ist.
> 2. C2 – Kontrolle: Bleiben die z-Werte der ursprünglichen Rods stabil? Dafür Δz der alten Rods vor und nach der Schleife. Plausibilität der neuen Rods: Liegen sie tiefer, sind sie länglich, laufen sie nicht genau parallel neben bestehenden Rods? Ein Rod direkt neben einem anderen deutet auf einen Modellfehler hin, nicht auf eine echte Fibrille.
> 3. C3 – Gegenprobe (optional): Dieselbe Schleife mit Referenz+ laufen lassen. Werden dieselben Rods gefunden, mit gleicher Anzahl, Position und z? Zusätzliche Rods nur in einem Modell zeigen, wo die Vereinfachung Artefakte erzeugt.
> Ausgabe: Rod-Liste vor und nach dem Hinzufügen, Anzahl der neuen Rods, ihre z-Verteilung, Δz der alten Rods, Laufzeit pro Durchlauf.
>
> Phase D: Absichern
> Das ganze Protokoll auf 3–5 weiteren Bildern mit unterschiedlicher Dichte und Tiefe wiederholen. Erst dann gilt die Entscheidung aus B4 allgemein.
>
> Diagnosebilder und Entscheidungsprotokoll
> Jeder Lauf liefert gezielt ausgewählte Bildausschnitte, an denen der Unterschied zwischen den Modellen direkt sichtbar ist, und ein Protokoll, das jede Entscheidung des Fits mit Grund und Zahlen festhält. So bleibt kontrollierbar, was der Algorithmus tut und warum. Die genaue Spezifikation steht im Tab Programmierauftrag.
>
> Hinweise
> • Geschwindigkeit zählt vor allem in Phase C. Die Schleife fittet bei jedem neuen Rod alles nach. Dort zahlt sich der Gewinn von etwa Faktor n_nodes am stärksten aus.
> • z-Unsicherheit gegen Grenzwert prüfen. Liegt die Unsicherheit aus A2 selbst schon bei zehn oder mehr nm, ist „Δz ≤ wenige nm“ strenger, als die Messung hergibt. Dann ist „Δz kleiner als die Unsicherheit“ das sinnvollere Kriterium.
> • Schnellster Einstieg: A2, A3 und B1 sind billig. Sie zeigen sofort, ob die gecappte Tiefe ein Problem war und ob der Zylinder überhaupt etwas bringt.

## Lesart des Agenten

- „nur auf dem sem013“: Bild 20mg_50nm_500kx_013 (RECON_ORIGINAL), Phasen A–C; Phase D (weitere Bilder) entfällt.
- Der Zylinder-Renderer `rod_terms("exp-cyl-free")` wird im Repository nur auf den vom Nutzer segmentierten Ausschnitten von 013
  gefittet (sem_rod_calibration_iter1.shape_comparison); die Ganzbild-Pipeline nutzt bereits den Gauß-Strich (renderer_sparse).
  Bildausschnitt = die Ausschnitte 1–4 (ROD_CROPS; 1–3 wie im Status quo, 4 für mehr Rods), Status quo = das dortige Rezept
  (Gauß-Kalibrierung 2 Runden → 3 × (Renderer-Schritt, z-Schritt) + gemeinsamer Schritt, L-BFGS, β fest).
- Bestehende Funktionen bleiben unverändert; Varianten in recon/rod_models.py, Läufe in recon/rod_protocol.py, Vergleiche und
  Bilder in recon/rod_compare.py; Parameter in config.py (ROD_*), daraus die YAML je Lauf.
- Optimierer: L-BFGS (Status quo, deterministisch) statt des Adam-Beispiels; Seed für die Kontrollgruppe.
- gauss_moment: Fläche und Varianz des Querprofils mit der Dämpfung der Helligkeit über die Oberflächentiefe des Zylinders (beim
  Zylinder fällt die Helligkeit über h = r(1 − cos φ) mit exp(−h/λ)); ohne Dämpfung (λ → ∞) sind es genau die Formeln des Plans.
  α bleibt die analytische Zylinder-Deckkraft.
- gauss_empirical: z_att fest auf λ von Referenz+ (das Bild ist exakt invariant unter (z, z_att, k) → (c z, c z_att, k/c)).
- Offene Punkte aus Abschnitt 7 mit Vorschlägen (PROPOSED in config.py): β = 1 fest, dz_limit 1 nm, ΔBIC ≥ 10, Kontrast ≥ 1, höchstens
  10 neue Rods.

## Änderung des Nutzers (2026-11-25)

Auf die Frage, welche Ausschnitte verwendet werden: „Nein, es sollen immer die automatisch detektierten Fibrillen benutzt werden, nicht
mehr die vorsegmentierten, da dies nicht den Algorithmus positiv beeinflusst. Und dann soll das gesamte Bild benutzt werden, außerdem
soll auf dem GPU gerechnet werden.“

Umsetzung: Die Läufe auf den handsegmentierten Ausschnitten (OUTPUT_ROOT/rod_renderer_013, 2026-11-24) sind verworfen. Das Protokoll
läuft auf dem ganzen Bild 013, 4 × 4 gebinnt wie die Renderer-Eichung des ganzen Bildes (RECON_IMG_BIN), mit den automatischen
Mittellinien der Serie (unverbunden, ≥ 10 nm; 773 Rods), auf der GPU (renderer_sparse-Score, rod_models.render_image). Der Status quo
(A1) ist dasselbe Rezept wie auf den Ausschnitten (Gauß-Strich-Start, 3 × (Renderer, z) + gemeinsamer Schritt, L-BFGS) auf dem
ganzen Bild; die Reproduktionsprüfung gegen Iteration 1 entfällt (sie galt den Ausschnitten). z-Unsicherheit: Laplace in Blöcken
(Renderer-Parameter dicht, je Rod ein Block, marginal über die Renderer-Parameter). Läufe nacheinander (eine GPU), deterministische
Kernel. Phase C: höchstens 30 neue Rods / 60 Kandidaten (PROPOSED). Ausgabe OUTPUT_ROOT/rod_renderer_013_image.
