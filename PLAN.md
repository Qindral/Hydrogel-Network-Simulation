# PLAN — Hydrogel-Network-Simulation

## A37. Tiefenmodell wie V1, d_EDM statt Kavität, Anhang 2×2, Bildunterschriften (2026-12-22)

**Stand 19:30:** BD V3 (neues Tiefenmodell) fertig: λ* gemeinsam 1,176 (1,132–1,220) → `NET_LAMBDAS_PAAR = (1.0, 1.2)`; V1-Referenz
λ* 1,256 (1,215–1,30) in `Vergleich/v1_v3_bd_referenz_lambda.csv`. d_EDM,3D mit Wänden jetzt auch für λ 1,2 (`poren_3d_waende_lambda*.csv`,
Test erweitert); `tab_3d_kennwerte` d_edm_nm = rekonstruierte Netze (Box-Wert als d_edm_box_nm). 4.19, 4.22, 4.23, Amsden 3D in Overleaf
getauscht (nur PDFs/PNGs). **Offen:** `abb_laengenskalen_linear.py` bricht ab, FRAP-ξ 110 nm (76–384) liegt außerhalb 0–200 nm (User).

Auftrag (Nutzer): „1. ja 2. ja beides“ (Längenskalen mit SPT-Kapitelwerten; V3-Tiefe: D mit 9 nm wie V1 und Tiefe bis D, Schicht = D);
„Alle Cavity werte sollen mit Hypopy berechnet werden (d_EDM)“; Anhang „immer 4 pro Bild: A) SEM B) gerendertes SEM C) Draufsicht
D) Seitenansicht. Caption zeigt Cavity“; Regeln für Bildunterschriften: keine Dateinamen, keine Pixel-Details, Einheiten mit „/“;
„richtig war die Daten im Text anzupassen - aber keine neuen Captions zu schreiben“.

- [x] config: NET_DEPTH_THICKNESS_NM 9,0; NET_DEPTH_CLIP_TO_D = True (depth_law z_max_nm = D, gauss_depth/gauss_network kappen, Schicht = D);
      Test test_depth_clip_to_d_known_answer. 013: Schicht 82,6 nm = D_V1.
- [x] netzwerke_diffusion.archive_other_law: zweiter Gesetzwechsel am selben Tag → Archiv <Datum>_<HHMM>.
- [x] d_EDM: tab_3d_kennwerte (d_edm_nm, Kavität entfernt), abb_rek2 pore_net (d_EDM, Cache mit state-Fingerabdruck), tab_laengenskalen
      (3D = d_EDM,3D aus poren_3d_waende; SPT ξ 20,1 und FRAP 0,961 aus dem SPT-Kapitel), Streckung (d_EDM), abb_rek1 Panel D (d_EDM-Verteilung).
- [x] Anhang neu (A SEM, B gerendert, C Draufsicht, D Seite; d_EDM in der Unterschrift); alte Seiten in Appendix/Rekonstruktion_alt_2026-12-22_vor_Tiefe_bis_D.
- [x] `scripts/netzwerke/v1_v3_bd_referenz.py`: Referenztabelle V1/V3 (Nutzer: „speichere sie als referenz ab“).
- [ ] Kette scratchpad kette_v3d.sh: V3 BD 35/50 bei λ 1–1,3 → 4.23 → λ* → BD aller Größen bei λ 1 und dem λ nächst λ* → 42 mg Zustände λ 1.
- [ ] Danach: NET_LAMBDAS_PAAR, alle Abbildungen und Tabellen neu; in Overleaf NUR Bilder tauschen (Nutzer 2026-12-22: „nur die Bilder einspeisen
      nicht mehr text und captions ändern, alles daten für die Caption in ein csv speichern“) – Werte in CSV, kein Text/Caption/Tabelle.
- [ ] Offen: Rheologie-„Cavity“ (Gittermodelle) ist kein HyPoPy-Wert; Einheiten mit ^-1 außerhalb meiner Bildunterschriften (SPT-Teil).

## A36. Alle CPD-Bilder rekonstruiert; Lp, Länge, Poren; Abbildungen 2×2 und 2×1 (2026-12-22)

Auftrag (Nutzer): „Strafe passt - nun möchte ich, dass alle Bilder CPD (20 und 42) rekonstruiert werden. dann soll die analyse mit
Persistence length und Länge fibrillen ausgeführt werden. und die Porengröße bestimmt. Dann sollen die neuen Daten erstellt und damit die
figures geupdated werden“; 4.19 → 2×2 (A SEM, B Draufsicht, C Seite, D Cavity Distribution), neue 2×1 (A Fibrillenlänge, B Lp); Kameras
Data_Chapter_Draufsicht.json / Data_Chapter_seite.json (013, Ausschnitt 575 × 453 nm).

- [x] Biegestrafe vom Nutzer bestätigt („Strafe passt“): NET_DEPTH_BEND als angenommen markiert.
- [x] Deutung der Nummern: Die Nutzerliste zählt 4.19 = abb_sem4_abb41, 4.20 = abb_rek1_netzwerk, 4.21 = abb_rek2. Die 2×2 ersetzt abb_rek1_netzwerk
      (4.20) und übernimmt die Kavitäten (4.21) als D; 4.19 (Porengröße) bleibt und wird mit den neuen Daten neu gebaut. Rückfrage im Bericht.
- [x] `abb_rek1_netzwerk_einzeln.py` neu: 2×2 (`_A.png` SEM, `_B.png`/`_C.png` _three-Renderer mit den Nutzerkameras, `_three.fit_rect` für
      rechteckige Panels, Test test_fit_rect_known_answer; `_D.pdf` Kavitäten = 3D Local Thickness des ganzen Felds mit Wänden, im Ausschnitt
      gezählt, 2-nm-Gitter) und 2×1 (Länge, Lp MSED je Konzentration). Alte Dateien in `Rekonstruktion_3D/_alt_2026-12-22/`.
- [x] 12 bisherige Netze: Kavitäten Ausschnitt Mittel 49 nm (alt 75 nm im periodischen 300-nm-Fenster); Länge Median 20 mg 41, 42 mg 37 nm;
      Lp 2D/3D 20 mg 63/121 nm, 42 mg 80/174 nm; d_EDM,3D mit Wänden 20 mg 82 ± 18 (alt 76 ± 8), 42 mg 141 ± 26 nm (alt 87 ± 7).
- [ ] SPÄTER (Nutzer 2026-12-22: „okay machen wir 1. - 3. machen wir ein ander mal“): 11 weitere CPD-Bilder (C.NET_IMAGES_CPD_NEU) brauchen
      erst einen Ladder-Fit (V1-Pipeline, ~10 min je Bild), dann V3. `rekonstruktion_alle_cpd.py` liegt bereit; Ladder-Fits von 80kx_005/008/009/010
      liegen in NET_LADDER_OUT. Lauf auf Wunsch des Nutzers gestoppt („ich möchte nur V3 - stoppe die V1 wieder“). Bis dahin
      NET_IMAGES_CPD_20 = NET_IMAGES, NET_IMAGES_CPD_42 = NET_IMAGES_42 (12 Netze).
- [x] Option 1 mit den 12 Netzen: 4.19, 2×2, 2×1, Anhang neu gebaut; Bilder nach Overleaf_Clone/Pictures/Data/Reconstruction (und SEM/4.19);
      Data.tex: 4.19-Werte, Abbildungsblock 2×2 + 2×1 (fig:res:recon_network, fig:res:recon_fibrils; abb_rek2 entfernt), Volumenanteil-Absatz,
      Tabelle tab:res:recon3d und tab:res:length_scales_all (3D-Zeilen), Verweis tab:res:recon_summary → tab:res:recon3d.
- [x] Nutzer 2026-12-22: „die the 23 % / 4 % scale factors habe ich geraten … vollziehe das rechnerisch nach“: `volumenanteil_skalierung.py`
      (Test test_volumenanteil_skalierung_known_answer): λ = (φ_rek/φ_nat)^(1/3), φ_nat = c/ρ (ρ 1,35). 20 mg: φ 0,073 ± 0,017 → λ 1,70
      (1,47–1,85), linear 41 %, Volumen 80 %; 42 mg: φ 0,029 ± 0,006 → λ 0,98 (0,92–1,05), keine Schrumpfung. Einschränkungen im Data.tex-Text.
- [x] Nutzer 2026-12-22: Anhang „E:\…\Appendix\Rekonstruktion“, SEM neben Draufsicht halb groß, Seitenbild darunter größer, Cavity Size:
      `anhang_rekonstruktionen.py` (je Bild Ordner mit _A_sem, _B_draufsicht, _C_seite, _D_kavitaet + CSV, Übersicht .csv und .tex).
- [x] BD (Nutzer 2026-12-22: „nur bis 0.25 s rechnen und mit 2000 Tracern“; „erst mit den beiden 35 und 50 nm partikeln auf 9 netze und den
      lambda 1 und 1.3 , 1.2 und 1.1“): GD_LONG_T_SIM_S 0,25, GD_LONG_N_TRACERS 2000; `netzwerke_diffusion.py --groessen 35 50 --lambdas 1.0 1.3
      1.2 1.1` läuft (~5 min je Netz und λ). Danach 42-mg-Zustände (`--nur-zustaende`), Längenskalen + Streckung, 4.22/4.23 und die
      Diffusionswerte in Data.tex (λ*, Amsden ξ, Tabelle λ = 1,2).
- [ ] Nicht neu gebaut (lesen die Diffusionszustände, altes Tiefengesetz): lp_laengen_hypopy_lambda.py, abb_rek2_kavitaet_ausschnitt.py,
      netzwerke_bilder_3d.py; Simulation weiter angehalten.
- [x] Nutzer 2026-12-22 (2): „Zu den gespeicherten Bildern … immer noch eine CSV … mit den entsprechenden Daten und Resultaten“; Länge, Lp,
      Porengröße „mit dem Faktor 0,5 Line-Width“, „zu klein skaliert“; Fibrillenlänge nur 20 mg/mL. Umgesetzt: CSV gleichen Namens je
      Panel (_A–_D, _fibrillenlaenge, _persistenzlaenge; 4.19 abb_sem4_abb41_randkorrektur.csv), alle Panels 6,5 cm (_dez WIDTH_CM["0.5"]),
      Länge nur 20 mg/mL (42 mg in _bilder.csv). Lauf nach Ende der Rekonstruktion.
- [x] Nutzer 2026-12-22 (3): „es scheint so als ob es für ein 3x3 panel ist“; Porengröße = Kavitäten-Panel. Textbreite laut Settings.tex 13,0 cm
      (innen 2,5, außen 5,5 cm), die Panels waren 1:1 (6,37 cm, 9/8 pt). Jetzt in Styleguide-„half“ 7,8 cm gezeichnet (_dez
      WIDTH_CM["styleguide_half"]), in LaTeX mit 0,5\linewidth → Druck 0,83-fach (Beschriftung 7,5 pt, Ticks 6,6 pt).
- [x] Nutzer 2026-12-22 (Antworten): „3. ja“ → Data.tex-Satz zu den größeren 42-mg-Poren (tiefe sichtbare Tiefe); „4. nein“ →
      C.LP_POOL_EXCLUDE = 42mg_100nm_200kx_006 aus dem gepoolten Lp-Fit (42 mg: 2D 71 ± 7, 3D 148 ± 13 nm, 34 Fibrillen), 2×1 neu, Data.tex.
      „1. ja aber anders sortiert“ → Reihenfolge offen (Rückfrage). „5. was sind die neuen besseren lambdas“ → nach BD beantworten.
- [x] Nutzer 2026-12-22: „für die Längenskalen ist Throat nicht mehr wichtig. Der Wert kommt raus.“ → tab_laengenskalen.py ohne Throat
      (Rheologie und 3D); Data.tex: Zeile Rheology throat in tab:res:length_scales_all und „triangles: throat“ entfernt. Abbildung folgt nach der BD.
- [x] Nutzer 2026-12-22: „ja, die Throat-Zeilen auch raus“ → Data.tex tab:res:recon3d ohne Throat-Zeilen.
- [x] Nutzer 2026-12-22: „nach erstellen aller figure die BD Symulationen, dann bei geeigneten 2 Lambdas durchgeführt werden. für alle
      solute sizes“. Kette (scratchpad kette_bd2.sh): nach der BD 35/50 → abb_aufblaehung_diffusion + lambda_spt_abgleich → λ = 1 und das
      gerechnete λ am nächsten zu λ* (gemeinsam) → netzwerke_diffusion.py alle NET_PARTICLES_NM → 42-mg-Zustände (--nur-zustaende).
      Danach: abb_amsden_3d, tab_3d_kennwerte, Längenskalen, Streckung (mit dem gewählten λ statt 1,3), Data.tex.
      Stand: BD 35/50 fertig (36 Läufe). 4.23 neu (35 nm 0,091/0,147/0,214/0,282; 50 nm 0,041/0,072/0,111/0,158), λ* 35 nm 1,108,
      50 nm 1,053, gemeinsam 1,086 (1,047–1,121) → C.NET_LAMBDAS_PAAR = (1,0, 1,1). Data.tex 4.23 und λ-Sätze aktualisiert.
      abb_aufblaehung_diffusion: Stopregel nur über 35/50; CSV gleichen Namens. NW.state_dir: NET_IMAGES_42 lesen V3-Zustände
      (Test test_state_dir_v3_42mg_known_answer). tab_3d_kennwerte, Streckung, Amsden 3D auf NET_LAMBDAS_PAAR umgestellt. 
      Erledigt 2026-12-22 07:40: BD 12–70 nm bei λ 1,0/1,1 (9 Netze) + 42-mg-Zustände. Amsden ξ (9 Netze) 13,7 ± 0,5 / 17,2 ± 0,5 nm;
      013 allein 16,3 / 20,5 nm (SPT 20,1). Box-Kavität 75/90 nm (20 mg), 132/155 nm (42 mg); Porenkörper 37/43 nm. Abbildungen
      amsden_3d, Längenskalen, Streckung neu, in Overleaf, Data.tex (tab:res:recon3d Spalte λ 1,1 + Box-Zeilen, amsden_3d, Längenskalen
      Abb.+Tabelle) aktualisiert. CSV jetzt gleichnamig (Streckung, linear, Längenskalen, amsden_3d; alte *_daten/_plotdaten gelöscht).
- [ ] Nutzer 2026-12-22: „Simuliere alle V1 Netze das BD für 35 und 50 nm für Lambda 1, 1.2, 1.3 und speichere sie als referenz ab.“
      Läuft (scratchpad kette_v1.sh): netzwerke_diffusion.py --pipeline torch --groessen 35 50 --lambdas 1.0 1.2 1.3, erst 9 × 20 mg,
      dann 3 × 42 mg. Archiv TORCH_SIM_ARCHIVE bleibt unberührt (nur gelesen); Ergebnisse in NET_STATE_OUT/torch/<Bild>/lam*/,
      alte 0,3-s-Läufe dort nach alt_0.3s_perkolation/ verschoben. Danach: Referenztabelle V1 vs. V3 (λ*, φ, D/D0).
      Hintergrund: λ aus Volumenanteil 1,70 vs. λ* BD 1,09 – Nutzer: „muss ähnlich sein“; Vorschlag hydratisierte Fibrillen (φ_nat) offen.
- [x] 2026-12-22 Nutzer: gerenderte SEM-Bilder in den Anhang (anhang_rekonstruktionen.py, Panel E_gerendert, Graustufen von A,
      Korrelation 0,58–0,79); V1-Renderbilder aller 16 Archivbilder exportiert (v1_renderbilder.py → Python Scripts and Simm/V1_renderer),
      dazu V1-3D-Modelle (Draufsicht/Seite, Renderer und Kameras des V3-Anhangs, V3-Feld). Streckung in Overleaf jetzt linear (Nutzer).
- [x] 2026-12-22 Nutzer: „kein 42 mg mit lambda > 1 in den Bildern oder Tabellen“ → C.NET_LAMBDAS_42_SHOWN = (1,0,); tab_3d_kennwerte,
      Streckung neu, Data.tex-Bildunterschrift angepasst. Längenskalen „All methods“ wieder linear mit gebrochener Achse
      (abb_laengenskalen_linear.pdf in Overleaf eingebunden; linker Rand 1,50 in, FRAP-Beschriftung war abgeschnitten).
- [ ] Offen (Nutzer): Längenskalen-Abbildungen lesen SPT ξ 22,0 nm (abb_spt7-Daten) und FRAP D/D0 0,902 (ξ 64 nm); Data.tex nennt
      20,1 nm und 0,96 (ξ 110 nm). Kavität in den Abbildungen = periodische Box (71–88 nm), in tab:res:length_scales_all = ganzes Feld (45 nm).
- Hinweis: test_scripts_are_real_implementations_without_forwarding_layers schlägt wegen des nicht registrierten
  `scripts/auswertung_dez/meth_glocken_renderer.py` (2026-12-21 19:16, andere Aufgabe) fehl; nicht von hier angefasst.

## A35. Tiefenmodell V3: D je Bild aus dem Ladder-Fit, Biegestrafe (2026-12-21)

Auftrag (Nutzer): „D je Bild aus dem Ladder-Fit mit 10 nm Fibrillendicke. und dazu eine bestrafung der Bigesteifigkeit.“

- [x] `NET_DEPTH_LAW["law"] = "gauss_ladder"`: `netzwerke.depth_law(image)`, Breite 0,7659·D, D = sichtbare Tiefe des V1-Kreuzungsfits ×
      10/9 (`ladder_depth`); ohne V1-Fit Fehler, kein Ersatzwert (20mg_150nm_80kx_004). "gauss" (ein D, ohne Strafe) bleibt aufrufbar.
- [x] Biegestrafe in `knot_fit` (Lp/2 ∫z''² ds gegen das Helligkeitsrauschen). `NET_DEPTH_BEND` PROPOSED: Lp 63 nm (MSED 2D), Rauschdichte
      0,0127·D², geeicht auf gleiche Krümmung in z wie in der Bildebene (1,07 nm RMS je 30 nm; ohne Strafe 1,84; V1 2,06).
      Mittlere |z − z_V1| (V1 auf 10 nm skaliert) über 9 Bilder: 12,9 → 8,5 nm; Median 0,0 nm.
      Lp MSED gepoolt mit dem neuen Gesetz: 2D 63 (unverändert), 3D 94 (91–98) statt 80 nm; 3D hängt jetzt von der Strafe ab.
      Tabelle und Skripte: `Methodenteil_Bilder/tiefenmodell_ladder_biegung/`.
- [x] Ladder/013 (`meth_sem_ladder.py`) damit neu erzeugt. Tests test_depth_law_ladder_and_bending_known_answer, test_states_of_other_depth_law_archived.
- [x] `netzwerke_diffusion.py`: depth_law.json je Bildordner; Zustände eines anderen Gesetzes werden beim nächsten Lauf nach
      `Zustaende_Alt_Tiefengesetz/` verschoben. Bis dahin liegen dort die alten Zustände (altes Gesetz).
- [x] Nutzer 2026-12-21 („echt überlappung … auch seitlich von der fibrillenmitte“): `_glocke_tiefe.py` ohne weiches Überblenden: je
      Überlappungsgebiet eine feste Reihenfolge aus der 3D-Tiefe, obere Fibrille deckt über die ganze Breite; Zyklen: das Gebiet mit dem
      kleinsten Tiefenabstand gibt nach. OCC_FIG_ORDER_SOFT_NM entfernt. corr(A, B) Ladder 0,848, 013 0,807 (vorher 0,867 / 0,827).
- [x] Vergleich V1/V3 je Stützstelle: `tiefe_v1_v3_stuetzstellen.py` → `Auswertung_Dez/Tiefe_V1_V3` (|t1 − t2| Median 7,3 nm, Mittel 9,9;
      Anteile Versatz 47 %, Neigung 25 %, Form 28 %; Reihenfolge an 1937 Kreuzungen 77 % gleich, ab 10 nm Abstand 84 %).
- [x] Nutzer 2026-12-21 („1. ja 2. bei allen, tracerzahlen können angepasst werden, simm noch nicht starten. Lp strafe war mir nicht stark
      genug. sonderbilder auch rendern“; die Punkte oben mit Rauschdichte 0,0127 und _glocke_tiefe.py sind damit überholt):
      – Strafe 17-fach: `NET_DEPTH_BEND` Rauschdichte 0,216·D² (gemessener Tiefenfehler gegen V1); Krümmung in z 0,36 nm je 30 nm.
      – Reihenfolge an X-Kreuzungen aus dem SEM-Bild (`recon/crossing_order.py`, `NET_CROSS_ORDER` PROPOSED): beide Reihenfolgen
        vorhergesagt, Fehlerverhältnis ≥ 1,5 = klar → Bedingung im gemeinsamen Tiefenfit aller Linien, Achsabstand ≥ 10 nm
        (`netzwerke.depth_network`). V1 stimmt bei Verhältnis > 5 zu 98 % zu, unter 1,25 zu etwa 50 %.
      – Echte Verdeckung für alle Gauss-Rekonstruktionen (`recon/order_scene.py`, `occlusion_batch.order_fit`, `--nur-verdeckung`): 12 Bilder
        neu gefittet; alte Fassung in `Alt_Gauss_Reihenfolge_Helligkeit_2026-12-21/`. Feld „s“ = erster Fit, „s_order“ = mit Verdeckung.
      – 20mg_150nm_80kx_004: Ladder-Fit erstmals gerechnet (`Ladder_Fit_Einzelbilder/`, D 103 nm, 95 % 77–242, SE-Bild), neu gerendert,
        alte Dateien in dessen `alt_2026-12-21/`. 42mg_100nm_200kx_006 neu gerendert (D 257 nm, unsicher).
      – Tracer 4864 angenommen; Ladder/013 und Tiefe_V1_V3 neu. pytest gesamt bestanden.
- [ ] Offen: Freigabe der Simulation (alle Zustände λ 1–1,3 neu). Danach Poren 3D, Lp 3D, Netzwerkbilder, 4.22, 4.27, 4.28 mit dem neuen
      Modell neu bauen (bisherige Dateien: altes Gesetz; Neubau vorher mischt beide).

## A34. Dissertationsbilder Dezember: Änderungen 4.18–4.28, 3D-Perspektive, Figure-Regeln (2026-12-17)

Auftrag (Nutzer, 2026-12-17): je Figure-Nummer das erzeugende Skript finden, Änderungen umsetzen, neue Fassung in einem neuen Ordner,
Daten aus den pkl-Datensätzen; 3D-Perspektive (az 20°, el 12°, FOV 35°, d = 1,15 R / sin(FOV/2), Kanten 0,8 pt) für alle 3D-Modelle;
Netzwerk + Bild je Bild < 2 nm/px; Lp, Fibrillenlängen, HyPoPy bei λ 1 und 1,2; Nachtrag „Figure-Regeln Dissertation“ (Druckgröße).
Ausgabe `...\Experiments and Results - Data\Auswertung_Dez`, Skripte `scripts/auswertung_dez/` (Tabelle in dessen README).

- [x] `_dez.py`: Breiten 13,0/11,05/6,37/4,16 cm, Höhe Breite/1,42, rc-Regeln, Scale Bar (weiß auf Schwarz, 1/2/5·10ⁿ ≈ 1/5 Breite),
      Speichern (Plot PDF, Bild PNG 600 dpi, nie bbox tight), Caption-Dateien, `render3d` nach Nutzervorlage. Abweichungen: Ebenen
      max(3·max L, 4·d), Schattenkarte mit der Ebenengröße skaliert, Kastenkanten als verdeckte Vektorlinien (VTK 9.7 zeichnet Linien
      mit Schatten nicht). Test `test_auswertung_dez_view_known_answer`.
- [x] 4.18, 4.21 als Einzelbilder PNG (alte PDFs nach `SEM/_alt_pdf`); 4.22 ohne Local Thickness, 3D-Simulation 20 mg neben CPD
      (d_EDM,3D 112 ± 14 nm, n = 9; Variante Kavitäten-LT 70 ± 10 nm; CPD 20: 32 ± 6 nm); 4.24 Einzelteile (3D-Ausschnitt 013, SEM-
      Ausschnitt quadratisch, Fibrillenlänge, Lp MSED gepoolt 2D 63 / 3D 80 nm); 4.25 Kavitäten des Ausschnitts (Mittel 75 nm);
      4.27 nur Simulation 013, λ 1 und 1,2 (ξ 14,1 / 22,1 nm); 4.28 neue Simulation 013, λ 1–1,3, Trapping über den Punkten.
- [x] `netzwerke_bilder_3d.py`: 9 Bilder, Fenster und ganzes Bild als Mittellinien-CSV + PNG in der Perspektive.
- [x] `lp_laengen_hypopy_lambda.py`: Lp (MSED, lang_oben/alle, Fenster/ganzes Bild), Fibrillenlängen, HyPoPy-Kennwerte λ 1 und 1,2.
- [x] pytest gesamt 103 bestanden.
- [x] Nutzer 2026-12-17: „Speichere natürlich D_eff und D_0“ (λ 1 und 1,2): `diffusion_deff_d0_lambda.py` → `Lp_Laengen_HyPoPy/diffusion_*`
      (je Netz/Größe, Mittel über 9 Netze, eMSD-Kurven). D_eff/D0 = Steigung einer Geraden durch die Ensemble-MSD (letzte 75 % der
      0,3 s BD)/6 D0 × F_hydro, kein Exponent gefittet. Diagnose neu (`hydrosim.emsd_fit`, Test `test_emsd_power_fit_known_answer`):
      n im Langzeitfenster 0,96–1,02 (Mittel, ≤ 50 nm; 70 nm λ 1: 0,85), SPT-gleicher Fit (4 D τ^n, Lag 1–6 bei 60 fps, Echtzeit t_BD/F_hydro): n 0,97–1,0 für
      ≤ 35 nm, 50 nm λ 1: 0,82 ± 0,21 (013: 0,93); SPT gemessen 0,82 (35 nm) und 0,71 (50 nm). Fenster `BD_EMSD_SPT_LIKE_WINDOW_S` PROPOSED.
- [x] Nutzer 2026-12-17 zu den offenen Punkten: 4.22 nur d_EDM,3D (keine LT-Variante); Ausschnitt = Simulationsfenster von 013;
      4.27 ohne SPT nur 013, 4.28 (013, Trapping ab 0,5 %, ohne λ*), Renderer-Abweichungen, 4.18/4.21 als PNG: passt.
- [x] Nutzer 2026-12-17: 42 mg/mL wird nicht in 3D gerechnet (nur HyPoPy 2D). 4.22 zeigt 3D nur für 20 mg/mL.
- [x] Warum d_EDM,3D 112 statt ~50 nm (Skript scratchpad edm_ganzes_bild.py, 2-nm-Gitter, alle 9 Netze, λ 1): ganzes Bild statt
      Spiegelfenster ändert nichts (111,6 ± 14,2 gegen 110,9 ± 14,4 nm; Spiegeln setzt nie eine Fibrille näher als das Original).
      Ursache ist die Tiefe: Fibrillen der Rekonstruktion liegen oben (Feststoff obere/untere Schichthälfte 11,5 / 6,7 %), d_EDM,3D je
      Tiefe 45–71 nm in der dichtesten Lage (Mittel 56 ± 8), 100–230 nm unten. Wände oben/unten 71,8 ± 8,4, Kern 0,25–0,75 D 73,8 ± 10,6;
      früher (2026-12-03) Wände + Faktor 6 (2D) → 72 × 6/8 ≈ 54 nm.
- [x] Nutzer 2026-12-17: „natürlich mit Wänden … zu allen Seiten“; Kernwerte (scratchpad edm_kern.py, edm_kern_ganz.py; recon.pores3d.slab_field
      + pores3d.edm_pore_diameter, 1-nm-Gitter, 0,5 nm für 013 ±1 nm), 9 Netze, λ 1: ganzes Bild mit Wänden an den Bildseiten, im Fenster
      ganz 76,4 ± 8,3, Kern z 25–75 % 73,5 ± 10,6; ganzes Bild Kern (40 nm Rand) 72,9 ± 9,1. Nur Fenster mit Wänden an den Fensterseiten:
      ganz 70,3 ± 6,9, Kern z 67,4 ± 8,8 (seitliche Fensterwände drücken), Kern z + 40 nm Rand 73,4 ± 10,6; λ 1,2: 113 ± 18.
- [x] Nutzer 2026-12-17: r_f-4-nm-Variante und Torch-Läufe werden nicht mehr gerechnet. Alle Gauss-Läufe (9 Netze × λ 1–1,3 × 12–70 nm)
      vollständig. 4.28 jetzt gepoolt über die 9 Netze (mean_over_networks, SD/√n, Trapping = Mittel): 35 nm 0,077/0,128/0,186/0,243,
      50 nm 0,029/0,062/0,100/0,138 bei λ 1/1,1/1,2/1,3; Trapping 50 nm 17/7/1/0,4 %. Variante nur 013: `_013.pdf`.
- [x] Nutzer 2026-12-17: Dateinamen = Originalnamen (LaTeX), kein „neu“: Hauptbild = Originalname, Panels `_A/_B/_C`, Zusatzteile
      `<original>_<inhalt>`; alte Namen in `Auswertung_Dez/<Ordner>/_alt_namen`. Skript 4.28 jetzt `abb_aufblaehung_diffusion.py`.
      4.22 ohne Kavitäten-Variante. 4.28 ohne Prozentzahlen (Trapping nur in Tabelle und Bildunterschrift).
- [x] Nutzer 2026-12-17: Diffusion_3D alle 1\linewidth (13,0 × 9,15 cm), linear; 4.27 mit SPT-Punkten (ohne Fehlerbalken) und SPT-Amsden-Fit
      (ξ 22,0 nm, r_f 5 nm, aus abb_spt7_deff_d0_groesse_fits.csv), Log-Fassung entfällt.
- [x] Nutzer 2026-12-17: λ*, bei dem die gepoolte Simulation die SPT-Werte trifft, mit den neuesten SPT-Werten aus
      Hydrogel-Data-Analysis cache/spt_buffer_hydrogel/spt_figure_data.pkl (amsden_ratios, 17.12. 03:21: 35 nm 0,152 ± 0,024,
      50 nm 0,056 ± 0,011): `lambda_spt_abgleich.py` (Test test_lambda_spt_abgleich_known_answer) → 35 nm λ* 1,142 (1,101–1,184;
      Netze 1,14 ± 0,04), 50 nm 1,081 (1,049–1,113; Netze 1,08 ± 0,06), beide χ² 1,107 (1,077–1,134), χ²min 1,08.
- [x] Nutzer 2026-12-17: SPT aktuell aus spt_figure_data.pkl (C.GD_SPT_FIGURE_PKL, Hilfsmodul `_spt_pkl.py`; pkl 17.12. 19:31:
      35 nm 0,152 ± 0,025, 50 nm 0,057 ± 0,013); SPT-Amsden mit der Fitfunktion des Data Chapters (r_f 5 nm fest) → ξ = 20,1 ± 0,9 nm.
      4.27: SPT als pinke Sterne, pinker gestrichelter Amsden-Fit. 4.28 und λ-Abgleich auf das pkl umgestellt: λ* 35 nm 1,142
      (1,100–1,184), 50 nm 1,087 (1,048–1,124), gemeinsam 1,112 (1,080–1,142).
- [x] Nutzer 2026-12-17: 42 mg in 3D (Gauss V3, `rekonstruktion_42mg.py`, NET_IMAGES_42): χ²/px 2,34/3,33/2,44, 622/609/646 Stäbe.
- [x] Nutzer 2026-12-17: immer mit Wänden (alle Seiten). `poren_3d_waende.py` (Test test_poren_3d_waende_known_answer): ganzes Bild,
      Wände an allen Seiten, Fenster 300 nm, ganze Tiefe → 20 mg 76,4 ± 8,3 nm (Kern 73,5 ± 10,6), 42 mg 87,0 ± 6,9 nm (Kern 89,9 ± 10,6;
      Feststoffanteil 0,05 < 20 mg 0,08 – physikalisch fraglich, Tiefengesetz/Glocke an 20 mg kalibriert). 4.22 neu gebaut mit
      3D-Simulation 20 und 42 mg.
- [x] Nutzer 2026-12-17: 4.22 nur mit Wänden, Tabellenwert = Grafikwert; Kern war nur ein Test → aus poren_3d_waende.py, Test und
      4.22-Tabellen entfernt (20 mg 76,4 ± 8,3 nm, 42 mg 87,0 ± 6,9 nm). 42 mg bleibt so in 4.22 (Nutzer).
- [x] Nutzer 2026-12-17: SPT-Pink #A34059 / #7E2945 (vom Nutzer eingestellt) in die Figure-Regeln aufgenommen (_dez.py „colours“,
      _dez.SPT_COLOR); 4.28-Bänder bleiben in den Größenfarben.
- [x] Render-Demo Blender (PBR-Vorgabe Nutzer 2026-12-17): `render_blender.py` → Rekonstruktion_3D_Render/render_demo_20mg_50nm_500kx_013_lam1.png
      (+ .blend, .json): Fenster 013 λ 1 stehend (X = x, Y = Tiefe, Z = Bild-oben), Cycles/OptiX, ortho az 20 / el 12, AgX, Hintergrund
      #E9E5E1 nachträglich hinterlegt, Schattenfänger-Boden; nur Hauptlicht wirft Schatten. 42 s.
- [x] Nutzer 2026-12-17 (Runde 2/3): Rahmen 0,8 pt, Scalebar als 3D-Objekt in der Frontebene (z = 0) nach der Scalebar-Regel,
      z-Licht von vorne (Flächenlicht, Abfall exp. auf 15 % bei z = -Lz über Light-Path-Strahllänge) dominant und ohne Schatten,
      Schlagschatten nur vom Hauptlicht, wenig Umgebungslicht, Kamera az 10 / el 7 (frontaler, Vergleich mit SEM).
- [x] Nutzer 2026-12-18: Kamera direkt von vorne (az 0 / el 0); Umgebung = Schattenfänger-Wand 40 nm hinter der Rückseite + Boden,
      Schatten nur vom Hauptlicht (Light Linking: nur Umgebung) und durch schattenloses Umgebungslicht auf max. 33 % gemildert; Fibrillen
      nur vom Frontlicht beleuchtet (Light Linking), Abfall exp. von z = 0 auf 20 % bei z = -Lz → Tiefe über Abdunklung. Füll- und
      Rücklicht entfallen.
- [x] Nutzer 2026-12-18 (Blender-Tipps, „plastikähnlich und glatt … vor allem Beleuchtungstechnik“): render_blender.py neu:
      glattes Material (Rauheit 0,40, kein Bump, kein Coat), Drei-Punkt-Licht (Key oben links vorn mit Schatten, Fill rechts 25 %,
      Rim hinten 35 % ohne Glanz, nur Fibrillen), AO 0,5, Tiefenmaske im Material (Gauß, max. bei z = 0, 15 % an der Rückseite;
      ersetzt das z-Licht), Wand/Boden ohne Spiegelung. Vergleich mit SEM: render_demo_vergleich_sem_013.png.
- [ ] Offen beim Nutzer: Demo freigeben, dann übrige 3D-Bilder rendern (welche, λ 1 und 1,2?).
- [ ] Nutzer 2026-12-18 („Partikel … in alle Poren …, sofern sie reinpassen, nicht ob sie sich bewegen“; „mit 0.4 s“):
      Befund: diffusion._place setzte schon gleichverteilt in jeden Porenraum mit F > a (auch Taschen); ausgeschlossen wurden nur
      Größen ohne periodisch durchgehenden Cluster bzw. ohne Tracer darin (Status „stuck“, nicht gezählt). Jetzt
      C.NET_LONG_START_ALL_PORES = True (netzwerke_diffusion.start_rule, Test test_long_run_start_rule_closed_pockets_only),
      GD_LONG_T_SIM_S 0,4 s, GD_LONG_N_TRACERS 4864 (PROPOSED: gleiche Laufzeit wie 2048, gemessen). Alte 0,3-s-Läufe →
      lam*/alt_0.3s_perkolation/ (archive_stale). Lauf Gauss, 9 Netze × λ 1–1,3 gestartet 2026-12-18 ~00:50 (~9 h), nach 4 Größen mit der Sitzung abgebrochen,
      am 2026-12-21 abgekoppelt fortgesetzt; danach 4.22, 4.27,
      4.28, lambda_spt_abgleich, diffusion_deff_d0_lambda neu bauen.
- [x] Nutzer 2026-12-21: meth_sem_ladder Panel C als zwei quadratische Bilder (0,5 linewidth) mit dem three.js-Renderer von
      34_rek1_perspektive.html (`_three.py`, Headless-Chrome), viridis umgekehrt (hell bei z = 0), geschlossene Rohre mit Kappen,
      Kameras aus seitenansicht.json / draufsicht.json (für 013 gespeichert, auf den Ladder-Kasten übertragen).
- [x] Nutzer 2026-12-21 (2. Runde): meth_sem_ladder B und C waren V1 (Torch, Rekonstruktion_Batch); jetzt Glockenrenderer (Gauss
      Simulation V3); altes B = meth_sem_ladder_B_rekonstruktion_v1.png. Rohre 10 nm, flache Enden mit scharfen Kanten
      (_three.flat_tube, Test), Schatten auf Fibrillen und Kastenboden. Ausschnitt 013 ebenso: meth_sem_013_*.
- [ ] Diffusion 0,4 s am 2026-12-21 auf Wunsch des Nutzers ANGEHALTEN (013 λ 1 fertig, 500kx_009 λ 1 begonnen); erst nach Freigabe
      fortsetzen. Offen: 4864 oder 2048 Tracer; Methods.tex noch nicht ändern (Nutzer: „3.4. noch nicht“).
- [x] Nutzer 2026-12-21: nur für meth_sem_ladder / meth_sem_013 Bild B neu gefittet mit Verdeckungsreihenfolge aus der glatten 3D-Tiefe,
      weich über 3 nm (am selben Tag durch harte Verdeckung ersetzt, A35) (`_glocke_tiefe.py`, Test); gespeicherte V3-Rekonstruktionen unverändert.
- [ ] Befund z-Kurvigkeit V1/V3 (350kx_011, 013): Stärke in 350kx_011 1,6-fach, fast ganz durch D = 83,5 statt 55,5 nm; Form der Bögen
      stimmt nur schwach überein (r 0,35 / 0,45 in 30-nm-Fenstern). Offen beim Nutzer: D je Bild oder global.

## A33. Persistenzlänge 2D/3D der langen, obenliegenden Fibrillen; Bild 150nm_80kx_004 (2026-12-15)

Auftrag wörtlich: `docs/task_persistenzlaenge.md` (Pipeline Lp 2D/3D mit Graph Richtungskorrelation über Länge, alle Rekonstruktionen,
gepoolt; Bild 20mg_150nm_80kx_004 in 2D/3D, Länge und Lp der obersten vollständigen Schicht; Nachtrag: „für alle Analysen nur auf die
langen obenliegenden Fibrillen großer Länge“).

- [x] Modul `src/hydrosim/persistenz.py` (crossings, select, correlation, persistence mit Bootstrap, figure), Test
      `test_persistenz_known_answer` (Wurmketten Lp 60/150 nm → 3D 63/150, 2D 60/149; Kreuzungsreihenfolge). pytest 100 bestanden.
- [x] Auswahl PROPOSED (`LP_*` in config): lang = xy-Länge ≥ 100 nm; obenliegend = an keiner echten xy-Kreuzung unter einer anderen
      Fibrille (z-Median ± 5 nm); vollständig = Enden ≥ 10 nm im Feld (nur für die Länge). Absolute Tiefe taugt nicht (lange, sichtbar
      obere Fibrillen haben im Gauss-Netz mittleres z 20–40 nm). Fit ln⟨cos⟩ = ln A − s/(a Lp), a = 2 (2D) / 1 (3D), 2–100 nm.
- [x] `scripts/netzwerke/persistenzlaenge.py` → `LP_OUT`, HTML_Seiten/47: je Bild/Pipeline ein Graph, gepoolt je Pipeline, Übersicht.
      Gepoolt Gauss (246 Fibrillen): Lp 2D 56 (52–62), 3D 87 (81–93) nm; Torch (587): 2D 70 (66–74), 3D 94 (90–99) nm.
      Je Bild Gauss 2D 37–120, 3D 64–150 nm. Mit allen Fibrillen (Vergleich) ist Lp 2D eher größer: Extraktion trennt an Knicken
      (split_at_kinks), kurze Stücke sind gerade; der lokale Knick je 5 nm ist bei den ausgewählten nicht größer (9,7° gegen 10,5°).
- [x] `scripts/netzwerke/oberste_schicht_bild.py` → `TOPLAYER_OUT`, HTML_Seiten/46: Gauss Simulation des ganzen Bildes (keine V1;
      Mittellinien hier extrahiert, 5723 Linien, 919 Verbindungen, χ²/Pixel 21,0 — SE-Bild, höher als die BSE-Bilder), 2D-Überlagerungen,
      3D-Röhren (Aufsicht, Schrägansicht 900 × 600 nm), drehbare three.js-Ansicht. 218 lange obenliegende Fibrillen, 213 vollständig:
      Länge Median 122, Mittel 131 ± 30 nm (Verteilung beginnt bei der Schwelle 100 nm); Lp 2D 98 (89–109), 3D 124 (116–132) nm.
      3D-Kurve nicht einfach exponentiell (schneller Abfall bis ~50 nm aus den z-Wellen, dann flach).
- [x] Nutzer 2026-12-15: „Die Schwellen passen so“ (LP_MIN_LENGTH_NM 100, LP_TOP_MAX_UNDER 0, LP_FIT_MAX_NM 100;
      in config als entschieden markiert). Frage „Aussage möglich, wenn Lp ≈ Länge?“: Wurmketten mit den 218 gemessenen Längen (scratchpad
      lp_kurz2.py) geben Lp 25–3000 nm unverzerrt zurück (± ~10 %, 8 Wiederholungen); flach 2D und 3D gleich gut. Projizierte 3D-Ketten
      mit 2D-Formel: scheinbar ≈ 0,4 × wahr → 80kx_004: wahr 98 (flach) bis ~240 nm (zufällig orientiert projiziert). Reale Linien glatt
      (Bogenlänge +2 % gegen 2-nm-Glättung, Lp 97–98 nm bei 0–4 nm Glättung).
- [x] Nutzer 2026-12-15: MSED und MSMD ergänzt (`persistenz.msed/msmd/all_methods`, Fit auf log-Skala mit Rauschkonstante c,
      Test `test_persistenz_msed_msmd_known_answer`). Simulation mit gemessenen Längen: MSED/MSMD ±5 %, cos ±10–15 %.
      Gepoolt Lp 2D cos/MSED/MSMD, 3D cos/MSED/MSMD: Gauss 56/63/63, 87/80/80; Torch 70/68/70, 94/82/86 nm.
      80kx_004: 98/83/81, 124/88/88 nm. Seiten 46/47 mit allen drei Verfahren.
- [x] 2D-Äquilibrierungstest (Kurtosis des Winkelwechsels, wie Easyworm2): 80kx_004 3,5 bei 10–80 nm, gepoolt Gauss/Torch 2,7–3,2;
      projizierte 3D-Ketten (Lp 100) hätten 9,0 bei 10 nm → Fibrillen liegen eher flach, 2D-Formel a = 2 gestützt.
- [x] Nutzer „mit Easyworm analysieren?“: Easyworm2 braucht MATLAB oder MATLAB Runtime R2020a (nicht installiert, GUI). Export
      `_ew1.mat` (Easyworm1 nachgebaut, gegen Repo-Beispiel geprüft: identisch bis 4e-7) je Bild, gepoolt und 80kx_004 in `LP_EASYWORM_OUT`
      mit LIESMICH.txt. Test `test_persistenz_kurtosis_easyworm_known_answer`.
- [x] Nutzer 2026-12-15 Entscheidung: für die Arbeit Gauss gepoolt (NET_IMAGES) mit MSED (`GD_LP_PIPELINE`, `GD_LP_METHOD`).
      `scripts/grafiken_data/abb_rek6_persistenzlaenge_msed.py` (in alle_grafiken, Übersicht Abschnitt rek6): linear + log-log, ohne
      Erklärtext und Fibrillenzahl in der Grafik; alles in `abb_rek6_msed_daten.csv`. Lp 2D 63 ± 3 (68 %: 61–66), 3D 80 ± 3 (78–83) nm,
      ± = SD des Bootstraps über 246 Fibrillen.
- [ ] OFFEN (Nutzer): MATLAB Runtime R2020a installieren und Easyworm2 selbst laufen lassen?
- [ ] OFFEN (Nutzer): 2D-Formel a = 2 (Kette liegt flach) oder Projektionskorrektur; 3D-Lp nur mit glatterer Tiefe sinnvoll?
      80kx_004 als SE-Bild mit BSE-Glocke rekonstruiert — so lassen?

## A32. Aufräumen: nur Torch- und Gauß-Rendering, Grafik-Skripte je Kapitel (2026-12-10)

Auftrag: „beginne den Code aufzuräumen, sodass Torch Rendering und das neue Gauß-Rendering übrig bleiben … und die Skripte für die
Bilderstellung auch aufgeräumt sind für das Methoden-Chapter und das Data-Chapter“. Alles Ausgemusterte unverändert in `obsolete/`
(Tabelle in `obsolete/README.md`), Tests dazu in `obsolete/tests/`, Liste in `tests/fixtures/workflow_additions.json` → `retired_2026_12_10`.

- [x] Ausgemustert: Zylinder-Renderer-Varianten (`rod_models/rod_protocol/rod_compare`, `rod_renderer_*`), Würfel-Ansichten
      (`cube_views`, `occlusion_cube_views`), Okklusions-Varianten (`occlusion_reconstruction`), `occlusion_depth_profile` (Log-Gesetz),
      aus `occlusion_full` das additive Erstmodell, das „v1“-Strichprofil, `rank_depth`, `rod_contacts`; 23 Tests verschoben.
- [x] `occlusion_batch.py` = Gauss Simulation ohne Varianten (`--profile`, `--knot-nm` entfernt), Tiefe = Gauß-Gesetz
      (`netzwerke.brightness_along` + `gauss_depth`); 3D-Netz/HyPoPy aller 9 Bilder mit `--pores-only` neu (Schicht 79–106 nm).
- [x] Methoden-Kapitel: `scripts/grafiken_methoden/` (glocken_renderer, glocke_v1_angleichen, verdeckung_demo — beide jetzt mit der
      Glocke `OCC_GLOCKE_*` —, tiefenmodell_empirisch, profile_glocken_daten, Tex-Texte, `alle_grafiken.py`); Erkundungsskripte von
      `examples/Methodenteil_Bilder` → `obsolete/methoden_exploration/`. Alle vier laufen.
- [x] Data-Kapitel: `grafiken_data/alle_grafiken.py` nimmt jetzt auch `abb_laengenskalen_linear.py` mit.
- [x] Printing als eigener Codebereich (Nutzer: „das Printing als eigenen Code verwalten. -> abhängige Skripte mitnehmen“):
      Paket `hydrosim.printing` (printmodel, joint, fibres_iter; nur Importzeilen geändert), Skripte `scripts/printing/`
      (+ sem_joint_bse_se, sem_fibres_iterative, sem_fibres_convergence). Vertragstests lesen verschobene Dateien über
      `tests/fixtures/workflow_relocations.json` (Bytes = Original nach Rücknahme der gelisteten Importänderungen).
      `renderer_calibration_auto.py` bleibt in reconstruction und importiert `hydrosim.printing.fibres_iter`.
- [x] Config: 45 Einträge, die nur noch ausgemusterter Code las (ROD_* außer OUT/DEVICE, OCC_CUT_NM, OCC_MODEL, OCC_UNIFORM_DEPTH_NM,
      OCC_V1_REACH_SIGMA, CUBEVIEW_*, GD_* der alten Data-Skripte), entfernt; Wortlaut in `obsolete/config_entfernt_2026-12-10.md`.
      `OCC_V1_SIGMA_NM` bleibt (Grundlage von `OCC_GLOCKE_*`).
- [x] `methode_rekonstruktion.tex` neu: Glocke (σ 4,22 nm, deckend bis 8 nm, 0 ab 10 nm), Gauß-Tiefengesetz mit Herleitung gegen die
      Torch-Rekonstruktion, 4 Punkte pro Fibrille; alte Fassung in `obsolete/methoden_exploration/`.
- [x] 4 Punkte pro Fibrille (Nutzer: „Nun auch pro fibrille 4 Punkte fitten, damit sie runder werden“): `netzwerke.knot_fit`
      (Stützstellen gleichabständig über die Bogenlänge inkl. Enden, natürlicher kubischer Spline, kleinste Quadrate, z ≥ 0),
      `NET_DEPTH_KNOTS = 4`, Test `test_netzwerke_knot_fit_known_answer`. Ergebnis: Lp3d 60–76 nm (Mittel 69; Torch 47–82, Mittel 57;
      vorher 43), Decke 0–3 % (Torch 1–2 %), steile Anteile 19–30 % (Torch 13–47 %); Schicht 79–105 nm, HyPoPy LT 43–60 nm.
      Teilzustände ohne Punktfit → `NET_OUT/Alt_Gauss_ohne_Knotenfit_2026-12-10`; Gauss-Diffusion neu gestartet.
- [x] Nutzer 2026-12-10: „je nach fibrillenlänge 2-6 punkte“, „kubischen Spline“, „eine Tiefe für alle Bilder“ →
      `NET_DEPTH_KNOTS_BY_LENGTH_NM` (< 25 nm 2, < 50 3, < 75 4, < 100 5, sonst 6; Schwellen PROPOSED = Torch-Regel fortgesetzt),
      `netzwerke.knots_for_length`; D global in `NET_DEPTH_LAW` jetzt entschieden. Zustände mit festen 4 Punkten →
      `NET_OUT/Alt_Gauss_4Punkte_2026-12-10`. Glocken-Abbildung: Titel ohne α und mit festem σ (Nutzer: „s steckt nur in der
      Intensität … führe alpha nicht auf“).
- [x] Pytest nach der 2–6-Punkte-Änderung: 96 bestanden (2026-12-11).
- [x] Nutzer 2026-12-11 („simmuliere dann rekonstruiere alle SEM Bilder in 3D und berechne die entsprechenden Werte nocheinmal“):
      Gauss Simulation aller 9 Bilder komplett neu (rekonstruktion.py → occlusion_batch.py mit Fit, 4–9 min je Bild, GPU).
      Altstände (Netze + Gauss-Zustände/Diffusion bis 350kx_011 λ 1) → `NET_OUT/Alt_Gauss_vor_Neulauf_2026-12-10`.
      Gegen den Altstand: χ²/Pixel, Schicht, LT, EDM ±0,2 nm gleich; einzelne Fibrillen bis 5 nm in xy und s bis 0,9 anders
      (GPU-Fit nicht bitgleich). Schicht 77–108 nm, HyPoPy LT (x/y-Schnitte) 40–55 nm, EDM 55–79 nm. Seite 37 neu (Spearman
      0,83–0,90, Steigung 0,66–1,44, Lp3d Gauss 49–63 / Torch 47–82 nm); Methodenbilder (alle_grafiken.py) neu, alle exit 0.
- [x] Nutzer 2026-12-11: „stoppe die Diffsusionssimulation … diese müssen wir verbessern … ab 10 nm reicht“, dann „12 24 35 50 und
      70 nm“: beide Diffusionsläufe angehalten (Torch: λ 1 und 1,3 fertig; Gauss nur 013 λ 1 bis 24 nm), NET_PARTICLES_NM =
      (12, 24, 35, 50, 70). Läufe mit 3/6/80 nm bleiben auf der Platte, werden nicht gelesen. Schätzung neu: ~25 min je Bild und λ.
- [x] Diffusion 12–70 nm (r_f 5 nm) fertig: Torch 2026-12-11 22:48, Gauss 2026-12-12 12:04; alle_grafiken.py danach exit 0 (14:30).
      Langsam: abb_rek2_hals.pdf (Tabellen-PDF mit 3227 Zeilen, 85 min) und die SNOW-Porennetze der neuen Zustände (tab_3d_kennwerte, 47 min).
- [x] r_f-Variante 4 nm FERTIG 2026-12-12 23:35 (alle 9 Netze bei λ 1 und 1.3; Amsden ξ λ1: 12.2 (r_f 5) / 13.8 nm (r_f 4), λ1.3: 23.1 / 26.4 nm, SPT 22.0 / 22.7 nm; Seite 42 und Übersicht neu, exit 0; Zustand 80kx_004 λ1 brauchte 283 min; davor pausiert 17:13–18:19) (Nutzer 2026-12-12 „mit den 20 mg Gel nativ und 1.3 für r_f =4 nm“): netzwerke_diffusion.py --pipeline gauss
- [x] 2026-12-13 Nutzer: „Wir bleiben bei r_f = 5 nm“; Dissertationsbilder nur Gauss, Bezeichnung „3D simulation“ (config GD_DIFF_SIM_LABEL, GD_DIFF_AMSDEN_LAMBDAS = (1, 1.2)). Neues Skript scripts/grafiken_data/abb_rek3_diffusion_lambda.py (in alle_grafiken vor netzwerke_diffusion_abb): abb_rek3_amsden_lambda.pdf (λ 1 und 1.2 + SPT in einem Graphen; ξ 12.2 / 20.1 nm, SPT 22.0), abb_rek4_deff_sim_spt.pdf (D_sim/D_SPT 35/50 nm gegen λ; ≈1 bei λ 1.2), tab_rek_diffusion_lambda.csv (λ, Proteinanteil ± SD, ξ_mob ± Fitfehler und SD der Einzelnetz-Fits, HyPoPy d_EDM ± SD; ohne LT und Porosität, Nutzer 2026-12-13). Übersicht: Abschnitte Rek 3/Rek 4 statt Torch/Gauss-Diffusion. OFFEN: 42 mg/mL-3D in den Dissertationsbildern (abb_sem4, tab_3d_kennwerte, tab_laengenskalen, abb_laengenskalen_streckung) kommt noch aus dem Torch-Archiv (keine Gauss-Rekonstruktion 42 mg) — Nutzer fragen.
- [ ] 2026-12-13 Frage Nutzer „Warum haut der Amsden-Plot nicht hin?“ — Analyse (scratchpad amsden_zerlegung.py, z_dichte.py): (1) D/D0 = sterisch × Brinkman (globales φ); sterischer Anteil allein folgt Amsden bis 35 nm (−ln S/(r_s+r_f)² konstant ≈ 2,5e-3 nm⁻²; ξ_steric 25,5 nm bei λ1, 39,7 nm bei λ1,2), Brinkman ist algebraisch, Produkt nicht Gauß-förmig → Fit drückt ξ auf 12 nm. (2) Fetter Schwanz 50/70 nm: Faserdichte entlang z stark geschichtet, Boden der Schicht (gespiegelt = Mitte der periodischen Box) nur 0,15–0,26 × mittlere Dichte → ~40 nm dünne, lateral durchgehende Lage = Schnellbahn für große Partikel (Tiefengesetz, verdeckte tiefe Fibrillen fehlen). BD-Numerik unauffällig (σ 0,6 nm, Rejection 1,8 %, erstes Zehntel = Gesamt, perkolierend 99,9 %). OFFEN, Nutzer entscheidet: kombiniertes Modell Brinkman × Amsden fitten (auch SPT), D_xy gegen D_z auswerten, ggf. nur gut rekonstruierte obere Lage / ohne z-Spiegelung rechnen.
- [x] 2026-12-13 Würfel 500 nm (Nutzer: „gleiche Menge an Fibrillen mit ähnlicher Persistenzlänge“, λ 1 und 1,2 affin): neuer Generator src/hydrosim/wlc.py (Wurmketten, periodisch, ohne Brücken; Test test_wlc_network_known_answer), scripts/netzwerke/wuerfel_500nm.py, L_V = Mittel der λ1-Gauss-Zustände (Masche 33,3 nm), Lp = Mittel Lp3d Gauss (56,9 nm; gemessen im Würfel 53,9 nm), Kontur 1000 nm PROPOSED. Der Druck-Generator (network.py) gibt bei φ 7,5 % nur Lp ≈ 20 nm. Läuft (PID in scratchpad/pids_wuerfel.txt), Ausgabe NET_OUT/Wuerfel_500nm. ERGEBNIS: λ1 φ 6,9 %, Lp 53,9, Kavität 58, Hals 54, EDM 112 nm, z-Profil gleichmäßig 0,90–1,08; D/D0 12/24/35/50 nm 0,470/0,200/0,074/0,005, 70 nm steckt; ξ Amsden 13,5 ± 0,1 (sterisch allein 19,7). λ1,2 φ 4,9 %, Lp 63,8, Kavität 70, Hals 71, EDM 140; D/D0 0,547/0,297/0,150/0,041, 70 steckt; ξ 19,2 ± 0,1 (sterisch 31,3). Rekonstruktionen λ1 zum Vergleich 0,41/0,164/0,077/0,028/0,008: gleichmäßiges Netz sperrt 50/70 nm viel stärker → stützt die Erklärung „leere Lage am Schichtboden = Schnellbahn“.
- [x] 2026-12-13 Beispielbild 20mg_50nm_350kx_011_Excample.tif (Ausschnitt x 695, y 42 px des Originals): Gauss-Rekonstruktion + 5 2D-Darstellungen, scripts/netzwerke/beispiel_render_2d.py, HTML_Seiten/43_beispiel_render_2d.html.
- [x] 2026-12-13 Renderer-Studie (scripts/netzwerke/render_varianten.py, 8 Varianten, HTML_Seiten/44) als erster Tryout; Nutzer: „zu viele Varianten“, finales Rendering in Blender. Export für Blender: scripts/netzwerke/blender_export.py → NET_EXAMPLE_OUT/Blender (fibrillen_import.py = Kurven mit rundem Bevel r 5 nm, fibrillen.obj = Rohr-Mesh, fibrillen_mittellinien.json; 1 Einheit = 1 nm). Offen: Look in Blender wählen (Nutzer).
- [x] 2026-12-13 3D-Porengröße λ 1 / 1,2 (Nutzer): HyPoPy in 3D (src/hydrosim/pores3d.py, Test test_pores3d_hypopy_known_answer; EDM-Faktor 8, vom Nutzer bestätigt 2026-12-14, Knie-Footprint wie HyPoPy), scripts/grafiken_data/abb_rek5_poren_3d_lambda.py → tab_rek_poren_3d_lambda.csv: d_EDM,3D 112 ± 14 / 163 ± 18 nm, Kavität LT 70 ± 9 / 99 ± 11, Einzelporen 64 ± 7 / 85 ± 11 (SD in der Verteilung 22 / 32), SNOW 44 / 59, Perkolationshals 58 / 84. Befund: Einzelporen hängen am Knie-Footprint (9 vs 10–15 Voxel). Würfel-Seite HTML_Seiten/45 (scripts/netzwerke/wuerfel_500nm_seite.py) mit 3D-Poren der simulierten Würfelnetze. Persistenzlänge: Schätzer an Testketten geprüft (3D unverzerrt, 2D-Projektion × 0,4–0,7); Würfel nutzt die gestauchte Lp 57 nm — offen: Würfel mit Lp 450 nm (Kalibrierung 2026-10-13) neu rechnen? (Nutzer)
- [x] 2026-12-13 Lp-Diagnose der Gauss-Linien (Nutzer: „warum 60 nm, nicht glatt genug?“; scratchpad lp_diag.py, lp_knick.py, lp_welle.py): Rauschen der Mittellinien nur 0,4 nm RMS, 5-nm-Glättung ändert Lp 3D kaum (57 → 63). Hauptursache ist die Tiefe z: Wellen ±2–3 nm auf 20–40 nm (Tiefe aus Helligkeit, 2–6 Knoten); z 20 nm geglättet → 102 nm, xy und z geglättet → 155 nm. xy allein: Lp2D 60–75 nm gleichmäßig über 10–200 nm (Richtungsänderung ≈ 60° je 100 nm) → nach Projektionstest wahr ≈ 150–200 nm. Offen: Tiefe glätter fitten (weniger Knoten)? Augenvergleich WLC 150/300/450/1000 nm gegen SEM?
- [x] 2026-12-14 Würfel gerendert (Nutzer: „mit einer scale bar ... schatten und drop shadow ... 1 zu 1.42 ... pdf“): scripts/netzwerke/wuerfel_render.py, λ 1, 10 × 14,2 cm, 2400 × 3408 px (0,5 nm/px, 2×2 überabgetastet), Röhren r 5 nm, weiche Sonne + Umgebungsverdeckung, Schlagschatten auf unsichtbarem Boden (10 nm weichgezeichnet), Maßstab 100 nm (gilt in der Bildebene). Ausgabe WUERFEL_OUT/Render/wuerfel_render_lam1.pdf.
  Danach (Nutzer 2026-12-14): Ausschnitt statt ganzem Würfel, Quader 400 (x) × 200 (y, Tiefe) × 300 (Höhe) nm mittig (SUB_BOX_NM); Fibrillen in 100-nm-Stücken (PIECE_NM PROPOSED), ein Stück ganz gezeichnet wenn > 50 % innen (ragt max. 40 nm hinaus), sonst weggelassen; Querformat 14,2 × 10 cm, 3400 × 2394 px; Maßstab unter der linken Quaderecke. Ausgabe WUERFEL_OUT/Render/wuerfel_render_lam1_quader_400x200x300_quer.pdf.
  Danach (Nutzer 2026-12-14: „Fibrillen ... glatter ... zentrierter ... nicht ganz so schräg ... immer die Fibrillen in einem geschlossenen Rohr rendern und nicht aneinander gesetzten Kugeln. Für finale PNG und PDF-Bilder“): neues Modul src/hydrosim/tube_render.py (geschlossenes Dreiecksnetz je Fibrille, drehungsminimierende Rahmen, Halbkugel-Kappen, Rasterung mit Phong-Normalen, Schattenkarten; Test test_tube_render_known_answer); Mittellinien 3 nm geglättet (nur Darstellung), Kamera 20° gedreht / 22° von oben (vorher 35 / 28), Quader mittig. Ausgabe …_quer_rohr.pdf (die alte …_quer.pdf war in einem anderen Programm geöffnet und gesperrt). blender_export.py nutzt dieselbe Rohr-Funktion.
      --rf-variante, λ 1 und 1.3 als zwei Prozesse, Ausgabe NET_RF_VARIANT_OUT (Zustaende_rf4nm); Mittellinien, Tiefe und Expansion wie der
      Standardlauf (X_lam*.npy kopiert), nur Fibrillendurchmesser 8 nm in Abstandsfeld/phi/Brinkman. Auswertung netzwerke_rf_vergleich.py (Seite 42) läuft danach automatisch (scratchpad/nach_rf4.ps1).
- [x] Nutzer 2026-12-12 „nur noch csv keine pdf für dabellen“: grafiken_data/_common.write_data schreibt nur CSV (table_pdf entfernt);
      28 alte Tabellen-PDFs nach Grafiken_Data/_Tabellen_PDF_alt_2026-12-12 verschoben (nicht gelöscht).
- [x] Nutzer 2026-12-11 („Rekonstruktionen von TOrch und Gauß zusammen anzeigen … 3D bild … nebeneinander … mit einer z-verteilung“):
      scripts/netzwerke/netzwerke_3d_ansicht.py → NET_OUT/Ansicht_3D (PDF je Bild: 3D Torch | Gauss, Tiefe 3× überhöht, Tiefenverteilung,
      Gauss- gegen Torch-Tiefe; tiefenverteilung_alle.pdf; ansicht_3d.json) und HTML_Seiten/41 (beide Netze gemeinsam drehbar, three.js).
      Median z Torch 27–58 nm, Gauss 30–44 nm; D Torch 56–117, Gauss 77–108 nm.

## A31. Netzwerke Torch Simulation (V1) und Gauss Simulation (V3), Diffusion λ 1–1,3 (2026-12-10)

Auftrag wörtlich: `docs/task_netzwerke_torch_gauss.md`. Pipelines: `torch` = V1 („Torch Simulation“, nur aus dem Archiv),
`gauss` = V3 mit der an V1 angeglichenen Glocke („Gauss Simulation“, Standard: `RECON_PIPELINE = "gauss"`). Bilder `NET_IMAGES`
(9 × 20 mg/mL, < 2 nm/px). Ergebnisse unter `OUTPUT_ROOT/Netzwerke_Torch_Gauss`.

- [x] V1-Archiv `Torch_Simulation_V1` (scripts/netzwerke/torch_archiv.py): Ausschnitte (RECON_OUT), alle Bilder des V1-Batches
      (auch 42 mg/mL und > 2 nm), alle V1-Zustände (D13_OUT, GD_RECON_CACHE), 1 332 Dateien, sha256-Manifest, schreibgeschützt.
      V1 wird nur noch dort gelesen (occlusion_batch-Mittellinien, Methodenteil-Skripte, netzwerke-Modul, Abbildungsskripte).
- [x] Modul `hydrosim/recon/netzwerke.py` (Netze beider Pipelines, Kennwerte Lp/Länge/ρ_L/Knotengrad, Vergleich, Graph,
      Abbruchregel, Amsden, Zustandsordner) mit drei Tests (`test_netzwerke_*`). Graph für Torch identisch zu expansion_network.
- [x] Gauss Simulation aller 9 Bilder (occlusion_batch.py → `Gauss_Simulation_V3`), Einstieg `scripts/netzwerke/rekonstruktion.py`.
- [x] Vergleich (netzwerke_vergleich.py, HTML 37): Lage deckungsgleich (Δxy Median ~0,5 nm, > 94 % gefunden); Tiefe gleiche
      Reihenfolge (Spearman ~0,6–0,8), aber Gauss gestaucht (Steigung ~0,2–0,36; Schicht ~40 statt 60–117 nm) → ρ_L/φ der Schicht ~2–3×.
- [ ] Diffusion (netzwerke_diffusion.py, läuft): λ 1 / 1,3 / 1,1 / 1,2, Partikel 3–80 nm, Abbruch D/D0 ≤ 0,001; Torch übernimmt die
      archivierten V1-Zustände und -Läufe. Danach netzwerke_diffusion_abb.py (HTML 38: Amsden λ 1 und 1,3, 35/50 nm gegen λ mit SPT,
      HyPoPy 3D) und grafiken_data/alle_grafiken.py.
- [x] Skripte: grafiken_data liest 20 mg/mL aus den neuen Zuständen (RECON_PIPELINE), 42 mg/mL aus dem V1-Archiv; abgelöst und nach
      `obsolete/grafiken_data` verschoben: rechne_rekonstruktionen(_42mg), rechne_diffusion_lang, rechne_aufblaehung, abb_amsden_3d,
      abb_aufblaehung_diffusion, abb_rek3_diffusion_nativ (obsolete/README.md). Migrierte Skripte (Ledger) unverändert.
- [x] Tiefe 3D 013 (examples/Methodenteil_Bilder/tiefe_3d_013.py, HTML 39): V1, V3 jetzt, V3 mit λ = 34,3 nm (Streuung wie V1).
- [x] Empirisches Tiefenmodell (examples/Methodenteil_Bilder/tiefenmodell_empirisch.py, HTML 40; netzwerke.centre_brightness /
      empirical_network, Test test_netzwerke_empirical_depth_brightness, Parameter NET_EMP_DEPTH PROPOSED): z = D (a − b I),
      I = Bildhelligkeit an der V3-Mittellinie / I_max, a = 1,061, b = 0,972 (alle 9 Bilder). Leave-one-out RMS gegen V1 9,5 nm
      (D je Bild aus V1) / 14,3 nm (D global 83,5 nm) statt 38 nm (log jetzt); keine Decke (0 % statt ~20 % bei z < 0,5 nm),
      Lp3D 44–62 nm (V1 47–82, V3 jetzt 28–49). Tiefenskala je Bild aus V3-Kreuzungen geht nicht (Stufe zu klein gegen Rauschen).
- [x] ENTSCHEIDUNG Nutzer 2026-12-10: Gauß-Tiefengesetz ist Standard (`NET_DEPTH_LAW`, `netzwerke.gauss_depth`/`gauss_network`;
      "log" nur noch für Vergleiche): I/I_max = 0,8785 exp(−(z/63,97 nm)²) → z = 63,97 nm √ln(0,8785/I), I auf 0,02 … I0 begrenzt.
      Schicht D (99,5-%-Quantil) 78–108 nm (Mittel 96; V1 55–117, Mittel 84), tiefster Punkt ≤ 124 nm. Gegen V1: Steigung 0,67–1,46,
      Spearman 0,83–0,90 (Seite 37 neu gerechnet). Kleine Decke: 2,8 % der Länge bei z < 0,5 nm (I ≥ I0).
      Alte Gauss-Zustände (Log-Gesetz, 013 und 009 λ 1) nach `NET_OUT/Alt_Log_Tiefengesetz_2026-12-10` verschoben; Gauss-Diffusion
      neu gestartet. PROPOSED darin: D global 83,5 nm (Breite = 0,766 D), I_min 0,02.
- [ ] Offen (Nutzer): D global vs. je Bild; I_min; Decke durch I ≥ I0 (z. B. weicher machen?). Weiter offen: χ²/Pixel
      der Glocke (013: 15 statt 3,6); 42 mg/mL nur V1; Wert 0,001 für steckende Partikel im Mittel; rek1-Dicke bleibt V1-FWHM.

## A30. Grafiken_Data: Abbildungen SEM-Präparation, 3D-Rekonstruktion, Längenskalen, Aufblähung (2026-12-07)

Auftrag wörtlich: `docs/task_grafiken_data.md`. Skripte `scripts/grafiken_data/` (je eine Abbildung/Tabelle, `alle_grafiken.py` für alle),
Ausgabe `GD_OUT` (…/Grafiken_Data/01_SEM_Praeparation, 02_Rekonstruktion_3D, 03_Laengenskalen, 04_Aufblaehung); Plots PDF,
Mikroskopie PNG 600 dpi, jede Datentabelle CSV + PDF, Zahlen in JSON. Parameter GD_* in config.py.

- [x] SEM 1 Lyo/CPD nebeneinander (+ Variante mit 350kx-Detail). SEM 2 P(E>r) mit Ogston-Kurve je Schwelle, 20/42 mg/mL, Verhältnis
      42/20: d_EDM 1,53 ± 0,22 (beide Schwellen 1,51–1,54), LT 1,52; erwartet 0,58–0,69. Aktuelles HyPoPy (mit Randkorrektur
      2026-11-20): d_EDM 20 mg 35,2 nm, 42 mg 53,7 nm; gespeicherter Lauf 2026-10-08 ohne Randkorrektur 38,8 / 59,8 nm (= +3 px).
      SEM 3 Porenpixel beider Schwellen über dem Bild. Tabelle Artefakte (7 Zeilen, .tex).
- [x] Rek 1: 3D-Ausschnitt 284 × 200 nm, Fibrillenlänge (670, Median 50 nm), FWHM (713 Rods, Median 11,5 nm ohne Fit-Grenzen).
      Rek 2: Kavität LT 49 nm, Porenkörper, Hälse, Perkolationshals 44 nm, lokale Maschenweite (neues Modul hydrosim.local_mesh,
      Test test_local_mesh_lattice_exact bestanden), ganze Box 29 nm. Rek 3: nativ D/D0 35 nm 0,0129 (SPT 0,134, ÷10),
      50 nm 1,3e-4 (gefangen; SPT 0,069).
- [x] Längenskalen: Tabelle + log-Grafik (17 Zeilen). Lyo / Median nativ = 322× (2,5 Größenordnungen, nicht 3).
- [x] Aufblähung: zusätzliche λ 1,1 / 1,2 / 1,3 / 1,34375 (50 nm) / 1,4 mit rechne_aufblaehung.py (D13_OUT); 35 nm trifft SPT bei
      λ ≈ 1,24, 50 nm erreicht den SPT-Wert bis λ 1,4 nicht; λ* = 1,365 ist der Kompromiss der Bisektion.
- [x] Fixture tests/fixtures/workflow_additions.json ergänzt (12 Skripte, local_mesh, GD_*-Namen, Test); pytest 105 bestanden.
- [x] Übersicht GD_OUT/_Uebersicht/index.html (uebersicht_html.py), Kopie HTML_Seiten/33_grafiken_data_uebersicht.html; nur lokal
      (Veröffentlichen als Artefakt wurde von der Rechteprüfung abgelehnt).
- [x] Antworten des Nutzers 2026-12-08 (wörtlich in docs/task_grafiken_data.md): Randkorrektur ja; FRAP-Sonde d = 17 nm, Simulation
      2–50 nm in 2-nm-Schritten; r_f = 10 nm; 3D-Werte aus 013 und allen anderen Rekonstruktionen; Bildwahl passt.
- [x] Abb. 41 mit Randkorrektur: abb_sem4_abb41_randkorrektur.py (HyPoPys plot_comparison_dissertation, importiert): d_EDM CPD 20 mg
      35,2 ± 9,8 nm (bisher 38,8), CPD 42 mg 53,7 ± 13,4 (59,8), Lyo 7 054 ± 742 (7 506); LT unverändert.
- [x] Rek 2 über alle 7 BSE-Rekonstruktionen (GD_RECON_IMAGES; Zustände λ = 1 mit rechne_rekonstruktionen.py): Kavität LT 53 ± 11 nm,
      Porenkörper-Median 34 ± 3, Perkolationshals 45 ± 10, Hälse-Median 19 ± 1, Maschenweite 30 ± 3 nm.
- [x] Längenskalen neu: Amsden-ξ SPT 16,9 nm (r_f = 10), FRAP (d = 17 nm, 20 mg/mL laut measurements.csv) 82 nm, 3D = Mittel der
      Rekonstruktionen, Lyo randkorrigiert; Lyo / Median nativ = 365× (2,6 Größenordnungen).
- [x] Erster Lauf mit SPT-artigen Spuren 2–50 nm abgebrochen (Nutzer 2026-12-08: dauert zu lange; 2 nm = 44 min, weil die Spuren
      0,23 s Echtzeit mit 0,2-nm-Schritten brauchen). Fertig nur 013: 2–16, 35, 50 nm.
- [x] Neu (Nutzer 2026-12-08): nur Langzeit-D/D0 (GD_DIFFUSION_QUANTITY, keine Spuren/eMSD/Fit), 10–50 nm in 2-nm-Schritten (+17, 35),
      λ = 1 und 1,3 (GD_RECON_LAMBDAS), alle 11 TIFF-Bilder 20 mg/mL der Auswahl Quantitative Auswertung\CPT (GD_RECON_IMAGES; neu die
      SE-Bilder 004/006/80kx_016 und 50kx_014, letzteres mit der Batch-Pipeline neu rekonstruiert; 80kx_009.png ohne Metadaten nicht).
      Fertig 2026-12-09 (rechne_rekonstruktionen.py, 6,5 h + 42-mg-Zustände λ 1 / 1,3 ohne Diffusion). abb_rek3: Mittel der Netzwerke
      / Messung nativ SPT 35 nm 0,107 vs. 0,134 (÷1,3), SPT 50 nm 0,064 vs. 0,069 (÷1,1), FRAP 17 nm ÷2,9; gestreckt 0,27 / 0,15
      (Messung liegt darunter, ÷0,5 / ÷0,4). Bei λ = 1 sind einzelne Netzwerke ab 40 nm gefangen, bei λ = 1,3 keins.
      abb_rek2 über 11 Netzwerke: LT-Kavität 66 ± 28 nm, Perkolationshals 57 ± 26 nm.
- [x] Nutzer 2026-12-08 (HTML-Seite „013 und der Ausschnitt in 3D … rotieren … SEM Bild unten … Ausschnitt cutten … Perspektive
      abspeichern“): ansicht_rek1_html.py → 02_Rekonstruktion_3D/abb_rek1_perspektive.html (+ HTML_Seiten/34); gespeicherte Ansicht
      GD_REK1_VIEW_FILE (abb_rek1_ansicht.json) übernimmt abb_rek1_netzwerk.py (Ausschnitt, Kamera, Projektion, Format). Noch keine
      Ansicht vom Nutzer gespeichert.
- [x] Nutzer 2026-12-08 („generell alle Grafiken als PDF … crisp“; „in dieser Grafik die 3D-Simulation … nativ … nur die Porengröße
      (Cavity per Hypopy 3D)“): K.save_image schreibt PDF (Bildraster 600 dpi), alte PNG von SEM 1/SEM 3/Rek 1 gelöscht; Übersicht mit
      SVG-Vorschauen (Raster-Seiten PNG 2800 px), Link je Tafel aufs PDF, eingebettete Kopie in HTML_Seiten schreibt uebersicht_html.py
      selbst. Abb. 41: Layout von HyPoPys plot_comparison_dissertation hier nachgebaut (Konstanten importiert) + Spalte „3D simulation
      native“ = cavity_lt_mean_nm je nativer Rekonstruktion: 60 ± 19 nm (n = 10; Median 52; 80kx_016 105 nm, 80kx_004 71, 80kx_007 76);
      50kx_014 fehlt noch (rechne_rekonstruktionen.py läuft) → abb_sem4 nach dessen Ende erneut laufen lassen.
- [x] Nutzer 2026-12-08 („nativ brauchten wir nicht … auch die 40 Milligramm … Mittelwerte … verzichten … 20 und 40 immer nebeneinander“):
      Abb. 41 x-Reihenfolge Lyo 20 | CPD 20 | CPD 42 | 3D 20 | 3D 42, 3D nur Einzelnetzwerke (kein Mittel), Beschriftung ohne „native“.
      42 mg/mL: GD_RECON_IMAGES_42 (5 Bilder, alle im Rekonstruktion_Batch), Zustände λ = 1 mit rechne_rekonstruktionen_42mg.py (15 min).
      3D-Kavität je Netzwerk: 20 mg/mL (11) 42–130 nm, Median 54 (80kx_016 105, 50kx_014 130 — die niedrig aufgelösten Bilder);
      42 mg/mL (5) 83–117 nm, Median 93. Verhältnis der Mediane 42/20 = 1,7 (SEM d_EDM 1,53) → auch in 3D größere Poren bei 42 mg/mL.
- [x] Nutzer 2026-12-08 („das mit der Umrechnung nicht … Mesh-Size aus den SPT-Daten am Amsden-Fit … nativ unter 20 nm, bei 30 %
      Streckung über dem“; „nur die Partikel die mobil sind. Aus dem Mittelwert D_eff/D0 fitten“; „Achse bei 1 nm … log“; „Mesh Size mit
      L_V^-1/2 … überall herausnehmen“): Mesh size der 3D-Netzwerke = ein Amsden-ξ (_fit_xi, r_f = 10 nm wie SPT) je Konzentration
      und λ, gefittet an das über die Netzwerke gemittelte Langzeit-D_eff/D0 der mobilen Partikel 10–50 nm (Fehler SD/√n;
      tab_3d_amsden). 20 mg/mL (11 Netzwerke): nativ ξ = 11,6 ± 0,7 nm, +30 % ξ = 21,9 ± 0,7 nm (SPT gemessen 16,9). Log-Achse ab 1 nm.
      L_V^-1/2 entfernt: tab_3d_kennwerte, tab_laengenskalen, abb_laengenskalen_streckung, abb_rek2 (Panel C weg, nur noch A/B),
      abb_aufblaehung_diffusion-Daten, Übersicht; hydrosim.local_mesh, sein Test und GD_MESH_*/GD_SEED gelöscht.
      42 mg/mL (5 Netzwerke, rechne_rekonstruktionen_42mg.py, 230 Partikelläufe, 4 h): nativ ξ = 20,4 ± 0,4 nm, +30 % ξ = 34,0 ±
      0,4 nm; alle Partikel in allen 42-mg-Netzwerken mobil. Tabellen, Grafiken und Übersicht neu erzeugt (2026-12-09).
      → ersetzt am 2026-12-09 (nächster Punkt): Diffusion nur 20 mg/mL, kein ξ mehr für 42 mg/mL.
- [x] Nutzer 2026-12-09 („Diffusionssimmulation nur auf die 20 mg/mL … MSD größer als 30 Nanometer … sonst eingeschlossen …
      Simuliere über 10 Sekunden … nativ Mesh Size weit unter 15 nm, gestreckt ca. 20 nm … nur anhand der diffundieren Partikel“):
      neues Modul hydrosim.mobility (periodische Perkolation wrapping_components, Startpositionen, Klassifizierung je Teilchen;
      Tests test_wrapping_components_channel_and_pockets, test_mobile_tracers_channel_and_pockets bestanden). 10 s wörtlich
      unmöglich (4e9–2e10 BD-Schritte statt 3e6) → exakt ausgewertet: Taschen in der Laufzeit ausgelotet, perkolierende Teilchen
      via √(6 D_eff·10 s). rechne_rekonstruktionen_42mg.py wieder nur Zustände.
      Noch am selben Tag ersetzt (Nutzer: „mindestens 2 sec für jeden Track … keine strenge bewertung mehr für mindest MSD“; dann
      „erstmal nur 10 14 für nativ und 35 und 50 für 30 Streckung. und für 0.3 sekunden“; Auswertung „Alle Teilchen“): 30-nm-Kriterium
      und rechne_diffusion_mobil.py entfernt. Befund 013 nativ: D/D0 fällt zwischen 4 und 50 ms weiter (30 nm 0,184 → 0,151; 44 nm
      0,015 → 0,005) → kurze Läufe überschätzen D. σ-Test bei gleicher Zeit: 0,2/0,4/0,6 nm gleich (30 nm 0,141/0,144/0,140).
      Neu: rechne_diffusion_lang.py (0,3 s je Teilchen, σ 0,6 nm, 2048 Teilchen; GD_LONG_*), lang_d<d>.json; mobility.py nur noch
      Diagnose (Anteil perkolierend). Nutzer „rechne nur 5 Netzwerke“ → GD_LONG_IMAGES = die 5 höchstaufgelösten (500kx_013,
      500kx_009, 350kx_007, 350kx_011, 100nm_80kx_007). 013 nativ 10 nm: D/D0 0,369 (kurz 0,389; nach 0,03 s schon 0,364).
      Lauf fertig (1 h). Amsden-ξ (Mittel D/D0 der 5 Netzwerke, r_f 10 nm): nativ 6,7 ± 0,9 nm (10 nm 0,384, 14 nm 0,267),
      +30 % 15,6 ± 1,5 nm (35 nm 0,151, 50 nm 0,050); SPT 16,9 nm. D nach 1/10 der Zeit meist innerhalb weniger % (konvergiert).
      Tabellen, Grafiken, Übersicht neu erzeugt. Offen: Cavity weiter über 11 Netzwerke; +30 % nur ~16 statt ~20 nm.
      Nutzer „Amsden Grafiken zeigen“ → abb_amsden_3d.py (A nativ, B +30 %, mit SPT). Nutzer „Längenskalen · 3D-Netzwerk nativ
      und um 30 % gestreckt updated“: Gruppe images "diffusion" (GD_LONG_IMAGES) in tab_3d_kennwerte; Streckungs-Grafik zeigt
      für 20 mg/mL ξ und Cavity derselben 5 Netzwerke (Cavity 53,0 → 87,1 nm, ×1,64; ξ ×2,31), 42 mg/mL Cavity aller 5.
      Übersichtstexte korrigiert (kein „> 30 nm in 10 s“ mehr). Offen: nur 2 Partikelgrößen pro Fit; +30 % ~16 statt ~20 nm.
- [x] Nutzer 2026-12-09 („mache das gleiche nochmal mit den 20mg SEM Bildern und den weiteren Partikeln. Breche das vorgehen ab,
      wenn die Partikel stecken bleiben. Partikel Größen von 10, 13, 17, 20, 27, 35, 42, 50, 56, 62, 70 nm“): GD_LONG_PARTICLES_NM
      für beide λ, GD_LONG_STOP_WHEN_STUCK (stecken = kein periodisch perkolierender Cluster von F > r bzw. kein Teilchen startet
      darin; Definition PROPOSED), GD_LONG_STUCK_RATIO = 0 im Mittel (PROPOSED). Lauf 2,97 h, 5 Netzwerke. Steckt ab (nativ / +30 %):
      013 50 / 70; 009 56 / –; 350kx_007 50 / 70; 350kx_011 42 / –; 80kx_007 – / –. Amsden-ξ (11 Größen): nativ 6,1 ± 0,5 nm,
      +30 % 15,6 ± 0,6 nm (SPT 16,9). abb_amsden_3d: y bis 4e-4, Zeile „stuck: n/5“. Offen: Stuck-Definition und D=0 im Mittel.
- [x] Nutzer 2026-12-09: abb_amsden_3d y linear 0–1, zweite Version x log 1–250 nm (abb_amsden_3d_log), Fit dunkelrot ohne Band,
      expanded orange-rot; dann „Zeichne nicht die einzelnen Networks … Datenpunkte größer mit Y-Error … Frap wieder raus … simuliere
      noch für 3 und 6 nm“ und „Amsden Fit bei den nativen Daten bei xi = 22 nm da r_f 5 nm ist“: GD_AMSDEN_RF_NM 10 → 5 nm,
      SPT-Werte aus GD_SPT_SIZE_DATA (SPT-Kapitel, 0,152 / 0,093, ξ = 22,0 ± 1,0 nm) in tab_laengenskalen und abb_amsden_3d.
      3/6 nm: unterbrochen, auf „Berechne weiter“ (2026-12-10) fortgesetzt und fertig (2,4 h). Alle Grafiken neu (r_f = 5 nm):
      Amsden-ξ Simulation nativ 8,9 ± 0,4 nm, +30 % 16,7 ± 0,4 nm (Faktor 1,87); SPT 22,0 ± 1,0 nm. 3 nm nativ 0,69–0,80,
      +30 % 0,81–0,88. Fix: tab_laengenskalen.native_rows gab undefiniertes S zurück. Offen: abb_aufblaehung und abb_rek3 nutzen
      weiter K_ratio (lokalisierungskorrigiert, D13_OUT) – auf SPT-Kapitel umstellen?
- [x] Nutzer 2026-12-10: Korrelationsplot Porengröße 2D/3D gegen MPP (abb_sem5, nur für die Entscheidung; Ergebnis: 20 mg/mL ρ
      +0,62/+0,75 mit allen Bildern, +0,45/+0,52 und nicht signifikant ohne die Bilder > 2 nm/px). Dann „Es werden keine SEM-Bilder
      benutzt, die eine MPP von über 2 Nanometern haben“, „2 nm auch für die anderen“, „Die Grafiken bzglich mpp werden nicht benötigt“:
      abb_sem5 samt Ausgaben, GD_MPP_* gelöscht. GD_MAX_PIXEL_NM = 2,0; _common.cpd_pixel_ok / cpd_images_within_limit /
      cpd_fields_within_limit (Lyo ausgenommen). Weg: CPD-Felder 18 (20 mg, 80kx_016), 19/22/24 (42 mg, 100kx_001/002/004/007),
      42-mg-Rekonstruktionen 100kx_001/007 (bleiben 200kx_003, 200kx_006, 100nm_200kx_006). SEM 1: GD_CPD_IMAGE 80kx_001 (3,37 nm/px)
      → 350kx_007, Detail 350kx_011 → 500kx_013 (PROPOSED), Maßstab 200 nm. Neu: SEM 2 Verhältnis 42/20 d_EDM 1,42 ± 0,16
      (vorher 1,53; 6 bzw. 3 Felder), Abb. 41 CPD 20 mg 32,0 ± 5,8 nm, 42 mg 45,6 ± 6,7 nm; tab_sem_artefakte, Übersicht.
      Noch nicht neu (warten auf netzwerke_diffusion.py, läuft): Abb. 41 3D-Spalte (nur 3 von 9 Gauss-Zuständen), tab_3d_kennwerte,
      tab_laengenskalen, abb_laengenskalen_*.
- [x] Nutzer 2026-12-10 („BSE - SE getrennt auswerten“, „PT 1.3 nm“, „FRAP 25 mg“, „r_f 10 nm“, zur Zuverlässigkeit von 50kx_014/SE:
      „weiß ich auch nicht“): GD_PT_COATING_NM = 1,3 (tab_sem_artefakte: 2,6 nm auf den Durchmesser); GD_FRAP_CONC_MG_ML = 25 (FRAP-Zeile
      „FRAP, 25 mg/mL“; ξ 64 nm mit r_f 5); 3D-Zeilen in tab_laengenskalen, abb_laengenskalen(_linear), abb_laengenskalen_streckung(_linear)
      je Konzentration getrennt nach BSE und SE (tab_laengenskalen.SIGNALS, Gruppen von tab_3d_kennwerte); Höhe 4,2 / 3,6 in (PROPOSED).
      Log-Fassungen mit der alten tab_3d_kennwerte.csv (02:50, noch 11 Netzwerke) geprüft; abb_laengenskalen_linear bricht damit ab
      (SE +30 % bis 211 nm von 50kx_014, das GD_MAX_PIXEL_NM ausschließt) → nach Ende von netzwerke_diffusion.py tab_3d_kennwerte und
      alle_grafiken.py laufen lassen. r_f: Konfiguration hat 5 nm (Nutzer 2026-12-09, SPT ξ = 22 nm); Antwort „r_f 10 nm“ widerspricht →
      nicht geändert, Rückfrage.
- [ ] Offen: Bildaussagen „drei Größenordnungen“/„30 %“ umformulieren (Frage 8); r_f 5 oder 10 nm (s. o.); FWHM: 81 Rods an der unteren
      (4,1 nm), 155 an der oberen Grenze (16,5 nm); Zuverlässigkeit der SE-Rekonstruktionen offen (Nutzer weiß es nicht).

## A29. Renderer mit Verdeckung, ganzes Bild 013 (2026-12-02)

Nutzer 2026-12-02: „Die Helligkeit der Fasern kann sich über Z nicht addieren … immer nur die oberste Faser darf ihr komplettes Profil
zeigen. Die anderen werden geometrisch abgeschnitten … abbrechen lassen bei ± 9 nm … s bleibt einheitenlos zwischen 0 und 1“;
„nehmen wir die Okklusion mit rein und simuliere nun das gesamte Bild. Und zeige den Z-Verlauf.“

- [x] Renderer I = s I_max exp(−½ (d/σ(s))²), |d| ≤ 9 nm; σ(s) = 4,42 + 4,13 s^1,43 nm (relativer Fit an 400 Profile); I_max = 56 841
      (hellste Achsenstelle); Parameter OCC_* in config.py. Methodenbilder examples/Methodenteil_Bilder (glocken_renderer, verdeckung_demo,
      native_z_verteilung).
- [x] recon/occlusion_full.py (harte und weiche Verdeckung, Fit von s je Knoten, L-BFGS, GPU); Tests test_occlusion_* bestanden;
      scripts/reconstruction/occlusion_reconstruction.py → OCC_OUT (ROD_OUT/occlusion_recon).
- [x] Lauf ganzes Bild (803 Rods, 2316 Knoten, 52 s GPU): χ²/Pixel 7,66 (Start 11,6; V2 mit Hintergrund 4,11); Pixel > 9 nm von jeder
      Achse (7,8 %) im Mittel 7 700 counts, χ²/Pixel 34 → ohne Hintergrund nicht erklärbar. s je Länge Median 0,56 (5–95 %: 0,13–0,93);
      55 Knoten < 0,02, 122 > 0,98; Spanne von s entlang eines Rods Median 0,20.
- [x] Nutzer 2026-12-02: Ränder dunkler UND transparent; Transparenz ab halber Helligkeit, linear 1 → 0 in 2 nm; Zusammensetzung
      „over“ von der obersten Faser (größtes s) bis zum glatten Hintergrund B (OCC_MODEL = "alpha"). σ(s) neu: 3,98 + 4,74 s^1,67 nm
      (Hintergrund je Profil frei; RMS-Median 2 551). AlphaScene/fit_alpha + 2 Tests (bestanden). Ganzes Bild (alpha/, 132 s GPU):
      χ²/Pixel 5,55 (Schnitt-Modell 7,66, V2 4,11); s je Länge Median 0,58; B 5/50/95 % = −1 751 / 6 639 / 17 329 counts.
      Ergebnisse des Schnitt-Modells nach occlusion_recon/cut/ verschoben.
- [x] Nutzer 2026-12-02: Transparenz ab 2/3 der eigenen Spitze, linear 1 → 0 in 3 nm (Test 1/3 + 3 nm: Profile schlechter, RMS
      2 807). σ(s) = 3,96 + 4,43 s^1,39 nm, RMS-Median 2 321. Ganzes Bild: χ²/Pixel 5,00 (1/2 + 2 nm: 5,55, jetzt in
      alpha_onset0.5_ramp2/); s je Länge Median 0,58. Methodenbild auch als PDF.
- [x] Varianten ganzes Bild (transparenz_varianten.png): Schnitt 7,66, 1/3 + 3 nm 8,68, 1/2 + 2 nm 5,55, 2/3 + 3 nm 5,00 χ²/Pixel.
      Vergleich mit V1 (vergleich_v1_*.png, 4×4 gebinnt, V1-Varianz): χ²/Pixel V1 9,27, Okklusion 2/3 15,76; s gegen V1-Tiefe
      Spearman −0,88 (je Rod −0,90, entlang der Rods Median −0,88); z ≈ 6,0 − 17,0 ln s nm (Median |Abw.| 2,7 nm; V1 λ = 10,4 nm).
- [x] Nutzer 2026-12-02: Kern bleibt voll deckend (kein α_max < 1); Tiefe z = 6,0 − 17,0 ln s nm (OCC_Z_MAP). Tiefenverteilung
      (tiefe_aus_s.png): z Median 15,1 nm, 5–95 % 7,1–39,8 nm (V1: 13,3 nm, 6,8–39,7 nm); 0,27 % der Länge bei s < 0,02 (z = 72,5 nm
      abgeschnitten). 3D-Netz mit z: OCC_OUT/alpha/rods_z.json.
- [x] Nutzer 2026-12-02: Tiefe aus den charakteristischen Stufen an Kreuzungen (Δz = 2 r_f = 10 nm, r_f = 5 nm) statt aus V1.
      155 X-Kreuzungen (stufen_kreuzungen.py): q = ln(s_oben/s_unten) mit zwei Gipfeln 0,16 und 0,65; 0,65 als 10-nm-Stufe →
      z = −15,4 ln s nm (λ 14,6–16,3 nm, Bootstrap), Nullpunkt s = 1 (vorgeschlagen). Tiefe Median 8,2 nm, 5–95 % 1,0–30,6 nm.
- [x] Nutzer 2026-12-02: Lücken ≤ 12 nm bei ≤ 15° schließen + XY-Lage mit dem Renderer anpassen (--join-xy, alpha_join_xy/):
      10 Verbindungen (803 → 793 Rods), Verschiebung |δ| Median 1,2 nm, 469 von 2316 Knoten an der Grenze 3 nm; χ²/Pixel 4,21
      (vorher 5,00; V2 4,11). Kreuzungen 195: Gipfel q 0,12 / 0,66 → λ = 15,3 nm (vorher 15,4). Tests: join, XY-Verschiebung.
- [x] Nutzer 2026-12-02: Lücke 15 nm (auch an Kreuzungen), 15° auch für die Überbrückung, Hintergrund 0 (OCC_BG_MODE = "zero").
      Lauf alpha_join_xy_bgzero: 12 Verbindungen, χ²/Pixel 7,42, 32 % der Knoten an der 3-nm-Grenze; Vergleich Hintergrund ≥ 0
      (alpha_join_xy_bgnonneg): χ²/Pixel 4,23. Diagnose: 1 614 Endpaare ≤ 15 nm, 128 gegenüberliegend (≤ 15°), nur 11 mit Brücke
      ≤ 15°; 1 242 von 1 606 Enden liegen ≤ 6 nm an einer anderen Faser. Abbildungen xy_und_rendering_*.png.
- [x] Nutzer 2026-12-02: Stützstellen alle 4 nm, Hintergrund ≥ 0, Verbinden bis 45° (Lücke 15 nm), Verschiebung bis 7 nm.
      Lauf alpha_join_xy_bgnonneg: 162 Verbindungen (803 → 641 Rods), 9 754 Knoten, χ²/Pixel 2,66; Linien teils zickzackförmig,
      9 % der Knoten an der 7-nm-Grenze, 554 Knoten s > 0,98. Kreuzungsstufen (s der unteren Faser 12 nm neben der Kreuzung):
      352 Kreuzungen, Gipfel 0,12 / 0,47 (Schulter) → λ 21,4 nm, instabil; OCC_Z_MAP unverändert.
- [x] Nutzer 2026-12-02: keine Knicke, XY nur als starre Verschiebung je Faser, |dx|, |dy| ≤ 3 nm (OCC_SHIFT_MODE = "translate").
      Lauf alpha_join_xy_bgnonneg_translate: χ²/Pixel 3,33 (per-Knoten-Verschiebung 2,66 mit Zickzack); Test test_occlusion_xy_translation_recovered.
- [x] Methodentext (LaTeX): examples/Methodenteil_Bilder/methode_rekonstruktion.tex.
- [x] Batch aller 20-mg-CPT-Bilder (scripts/reconstruction/occlusion_batch.py → OCC_OUT/batch): Rendering, Volumennetz (TIFF), HyPoPy-Schnitte
      (11 Bilder, 2026-12-02). Korrektur: Stäbchenteile außerhalb des Bildfelds (s ohne Daten → Boden 0,02, z = 60 nm) gingen in
      Schichttiefe und Volumen ein → jetzt nur Teile im Feld (`in_field`), neu gerechnet mit `--pores-only`. χ²/Pixel 2,0–4,6
      (80kx/350kx/500kx), 7,9–10,9 bei 014 (50kx, 5,4 nm/px), 016 (3,4 nm/px), 004, 006.
- [x] Faservolumen über die Tiefe (scripts/reconstruction/occlusion_depth_profile.py → OCC_OUT/batch/tiefenprofil, HTML_Seiten/29):
      φ(z) je 1-nm-Scheibe der Zylinder (r = 5 nm). Alle Bilder: z50 5–9 nm, z99 37–56 nm, z50/z99 0,15–0,23 (gleichverteilt ≈ 0,5),
      70–87 % des Volumens in den obersten 15 nm, φ_max 0,35–0,50 bei 4–7 nm → Tiefen oben verdichtet (Nutzer will ≈ Gleichverteilung).
- [x] Vergleich 013 (examples/Methodenteil_Bilder/tiefenprofil_v1_vergleich.py, gleiche 803 Stäbchen): ln-Gesetz z50/z99 0,17;
      V1 0,05 (z50 16 nm, 7 % des Volumens tiefer als 80 nm, bis 502 nm); gleichverteilt z = Z(1−F(s)), Z = 50 nm: 0,49.
      s(z) der Gleichverteilung ≈ exp(−(z/36 nm)^1,38) (oben flach). Kreuzungen ≥ 2 r_f: ln 28 %, gleichverteilt (Z = 50) 65 %;
      Z = 2 r_f / Median ΔF = 36 nm. Seite 29 enthält die drei 013-Netze.
- [ ] Offen (Nutzer): Tiefengesetz s(z) (exponentiell / gestreckt exponentiell / rangbasiert gleichverteilt) und seine Tiefe Z.
      2026-12-03: Nutzer findet „Verdeckung gleichverteilt“ am besten.
- [x] Durchdringung und Poren 013 (examples/Methodenteil_Bilder/tiefe_gleichverteilt_poren.py; occlusion_full.rank_depth,
      rod_contacts mit Tests; occlusion_batch.pores_xyz). Batch-Netz 013: X-Kreuzungen mit Durchdringung ln 197, gleichverteilt 181
      (Median ≈ 9 nm); Ursache: verdeckte Stützstellen der unteren Faser behalten den Startwert = s der oberen Faser (88 % der
      X-Kreuzungen; s unten an der Kreuzung 0,72 statt 0,55 daneben). Verdeckte Spanne ±12 nm linear interpoliert: gleichverteilt
      181 → 52, ln 197 → 108. Volumenüberlapp 8–10 %. Poren (alle Schnitte): ln LT 37,2 / EDM 48,7 nm; gleichverteilt LT 31,6 /
      EDM 40,0 nm; gemessen 2D LT 28,9 (lose) / 19,2 (restr.), EDM 30,5 nm.
- [x] Seite 29: 3D-Darstellung wie Seite 01 (Viridis, MeshStandard, Messbild als Boden, z-Überhöhung 3×).
- [x] Seite 30 (examples/Methodenteil_Bilder/vergleich_ausschnitte_v1.py): segmentierte Ausschnitte 1–4 von 013, V1 (Seite 01)
      gegen Batch-Netz 013. 18/21 V1-Stäbchen ≥ 80 % gefunden, Δxy Median 1,0 nm (schlecht: 1-R1, 1-R4, 4-R8 am Rand der
      unsegmentierten hellen Struktur). z gleichverteilt: Versatz +19,7 nm, Steigung 1,13, ρ Stäbchen 0,96, |Δz| nach Versatz 1,4 nm;
      ln: Versatz −1,9 nm, Steigung 0,92, ρ 0,97, 1,7 nm. χ²/px V1 → jetzt: 2,4→4,7 | 2,5→1,8 | 2,7→1,4 | 9,3→2,5.
- [x] Stützstellen, Profilform, Versatz (2026-12-03; examples/Methodenteil_Bilder/stuetzstellen_vergleich.py, profil_v1_vs_jetzt.py,
      occlusion_batch.py --knot-nm → OCC_OUT/batch_knots10, batch_knots20; Seite 31). V1 hat 2–4 Spline-Knoten je Stäbchen (≈ 15–22 nm),
      also weniger als jetzt (4 nm). 013 mit 4/10/20 nm: χ²/px Bild 3,57/3,81/4,33, Ausschnitte überall schlechter mit weniger Knoten;
      z gegen V1 nach Versatz + Skala (gleichverteilt, Stäbchenmittel) 2,4/2,1/1,7 nm; Kreuzungen > 3 nm tief (gleichverteilt) 333/269/188;
      Poren LT 37,2/39,1/43,2 nm. Profile (400, 013): V1-Gauß σ = 4,22 nm RMS/Peak 6,1 %, jetzt σ(s) 7,3 %; σ frei: 5,5 / 5,8 %;
      freies σ wächst in beiden Formen mit s (V1-Form 3,6 → 6,1 nm). Gleichverteilt nach Versatz + Skala (z_V1 ≈ 0,72 z − 7 nm):
      Stäbchen-RMS 2,4 nm (ln 2,9); 15/210 Paare (ln 13) umgekehrt, alle mit V1-|Δz| ≤ 2,5 nm (Median 0,5).
- [x] V1-Intensitätsfunktion im Verdeckungs-Renderer (2026-12-03; AlphaScene profile="v1", OCC_PROFILE/OCC_V1_*, Test
      test_occlusion_v1_profile_stroke_and_fit; occlusion_batch.py --profile v1 → OCC_OUT/batch_v1; examples/Methodenteil_Bilder/
      profil_v1_013_vergleich.py): 013 χ²/px 3,57 → 2,99; Ausschnitte 4,75/1,79/1,35/2,47 → 4,16/1,18/1,19/1,73 (V1: 2,39/2,47/2,69/9,34);
      z gegen V1 (ln) Versatz −0,25 nm, Steigung 1,04; LT/EDM 3D 44,1/57,7 nm (vorher 37,2/48,7).
- [x] Glocke V3 an V1 angleichen, Formel unverändert (Nutzer 2026-12-10; examples/Methodenteil_Bilder/glocke_v1_angleichen.py,
      occlusion_full.alpha_profile/fit_alpha_profile, GLOCKE_V1_*, Test test_alpha_profile_matches_scene_and_fit_recovers_params,
      HTML_Seiten/35): eine Fibrille, 200 Tiefen z −5,1 … 32,4 nm (alle V1-Knoten), V1 = rod_terms "lin" (A0 48 799, σ 4,22, k ≈ 0),
      s = A(z)/I_max; Fit relativ zum Maximum jeder V1-Glocke über B = 0 und B = 7 421 (V3-Median 013). Vorher 11,7 %; nur σ(s) frei
      (onset 2/3, Rampe 3 nm) 8,2 %; alle frei ≡ k = 0: σ = 11,64 nm, onset 0,9958 (x_t 1,07 nm), Rampe 8,96 nm → 2,1 % (V3 bildet V1s
      konstante Farbe + Gauß-Deckkraft mit breiter Farbglocke + linearer Rampe nach, Glocke wird zeltförmig). Nur B = 0: exakt
      (σ 4,22, Transparenz aus), über B = 7 421 dann 36 %. Nicht in OCC_* übernommen.
- [x] Nutzer 2026-12-10 (C „eckig“, σ 11,64 zu groß → Rampe als Ursache bestätigt; „Angleichen ohne die Alpha-Rampe … mit einem
      Background … Alpha nachträglich … ± 8 nm und bis 10 nm von 1 auf 0“): occlusion_full.fit_gauss_sigma_law (B + (s I_max − B) Gauß),
      onset_for_distance; Test test_gauss_sigma_law_fit_and_alpha_distance; GLOCKE_V1_FIT_BACKGROUND/ALPHA_FULL_NM/ALPHA_ZERO_NM.
      Schritt 1 über B = 7 421: σ = 4,2224 nm, k = 0 (exakt, = V1). Schritt 2: onset 0,1662 (x_t = 8 nm), ramp 2 nm. Fehler gegen V1:
      B = 0 2,3 % (vorher 13,0), B = 7 421 18,9 % (vorher 10,4): bis 8 nm deckt V3 voll, V1 lässt B mit (1 − g) durch → dunkler Saum
      4–10 nm bei s < 0,79 (78 % der Tiefen), bis 6 470 counts unter V1. Nicht in OCC_* übernommen.
- [ ] Offen (Nutzer): Ergebnis σ 4,22 / α 8→10 nm als Standard in OCC_*? Dunkler Saum über hellem Hintergrund akzeptabel?
- [x] Nutzer 2026-12-10 („simpleren Term … .tex“; „bisherige Renderer-Bilder löschen“; „muss jetzt s(z) angeglichen werden? Minimalbeispiel
      V1 / jetziges V3 … Ausschnitte 013-1 und 013-4“): examples/Methodenteil_Bilder/glocke_v3_formel.tex (stückweise Form, kompiliert);
      gelöscht: Methodenteil_Bilder/glocken_renderer*.png/.pdf (alte σ(s)-Glocke und onset-1/3-Variante; Daten .json/.csv bleiben) und die
      veralteten Vergleichsbilder in glocke_v1_angleichen/. OCC_GLOCKE_* (σ 4,2224, k 0, onset 0,1662, Rampe 2 nm) und
      occlusion_batch.py --profile glocke → OCC_OUT/batch_glocke; Vergleich examples/Methodenteil_Bilder/lage_v1_v3_glocke.py
      (HTML_Seiten/36).
      Ergebnis: ganzes Bild 013 mit Glocke χ²/Pixel 15,1 (alte Glocke 3,57; voll deckender Kern bis 8 nm). Ausschnitte 1+4, 17 V1-Stäbchen,
      1 052 Punkte, Δxy Median 0,9 nm. s_V3 = 1,24 × s_V1 (Median; Steigung 1,06, +0,07). z: log-Gesetz Versatz −3,6 nm, Steigung 1,00,
      RMS 6,4 nm (Stäbchen −2,7 / 5,2); V1-Gesetz z = D(1 − s I_max/A0) −2,4 nm, 1,06, 5,4 (Stäbchen −3,7 / 4,9); gleichverteilt +17 nm.
- [ ] Offen (Nutzer): s(z) anpassen? (log und V1-Gesetz fast gleich gut, beide ~3 nm zu flach); χ² 15 statt 3,6 mit der Glocke akzeptabel?
- [x] Würfel von sechs Seiten (2026-12-03; scripts/reconstruction/occlusion_cube_views.py, recon/cube_views.py mit Tests; CUBEVIEW_*;
      Ausgabe CUBEVIEW_OUT; Seite 32). Kalibrierter Würfel (CUBE_STATE) bis 150 nm gerendert, Vorwärtsgesetz exp (λ 15,36) bzw. gestreckt
      (36 nm, 1,38), beide Profile, Rekonstruktion wie Messbild, Abgleich über die oben liegende Faser. Sechs Fits: λ ±1 nm; exp wird
      wiedergefunden (V1-Profil λ 15,5, a −0,1, Median |Δz| 1,2 nm, s-Boden ab ~55 nm). KS der s-Verteilung zu 013: gestreckt 0,08–0,12,
      exp 0,31–0,36 → Würfel stützt das gleichmäßigere Gesetz. Lückenfüllung: s-Interpolation unter Kreuzungen hilft nicht (auch Orakel);
      Verbinden 15 nm/45°: Präzision 33–36 %, Trefferquote 4 %; ≤ 5 nm: 49–69 %; echte Lücken Median 18–21 nm, Winkel ~89°, Ursache
      verdeckt 15–24 % / tief 26–44 % / sonst; erkannte Länge folgt der Verdeckung (90 % bis 15 nm, 46–57 % bei 45–50 nm).
- [ ] Offen (Nutzer): V1-Profil als Standard; Tiefengesetz gestreckt/gleichverteilt statt ln, ggf. iterative Anpassung von z0, β im
      Würfel an die s-Verteilung von 013; Verbinden auf ≤ 5 nm oder nur mit Bildbeleg; keine s-Interpolation unter Kreuzungen; Poren-
      tiefe (Schicht begrenzen / 1/p(d)-Ergänzung / Würfel darunter); Würfel-Annahmen (Hintergrund 0, Kontaktbrücken weg, Feld 300 nm).
- [ ] Offen (Nutzer): Stützstellenabstand (4 nm passt das Bild besser, 10–20 nm glatter in z, weniger Durchdringung); konstantes σ
      wie V1 oder σ(s) (σ(s) folgt den freien Breiten, V1-Form mit Deckkraft g passt die Flanken besser).
- [ ] Offen (Nutzer): verdeckte Stützstellen interpolieren (±12 nm oder „vollständig verdeckt“) und Rest-Durchdringung lösen
      (untere Faser lokal auf ≥ 2 r_f absenken? Verbindungsstellen ausnehmen?).
- [ ] Offen (Nutzer): Tiefenregel „jede Kreuzung ≥ 2 r_f“ → λ = 2 r_f / min q; min q ≈ 0 (013: 0,0002) → λ unbrauchbar groß;
      Auswahl der zählenden Kreuzungen (Rauschgrenze/Quantil) nötig. λ global aus 013 vs. pro Bild; Feldgröße; I_max-Regel;
      014/016 im Batch?; welches HyPoPy-Maß berichtet wird.
      gegen gemessene 2D-HyPoPy-Werte. Feld je Bild 829 × 553 nm (vorgeschlagen), I_max je Bild aus den Achsen.
- [ ] Offen beim Nutzer: welcher Gipfel ist die 10-nm-Stufe (0,65 gewählt; 0,16 wären 2,5 nm), Nullpunkt der Tiefe.
- [ ] Offen beim Nutzer: Hintergrund ≥ 0 erzwingen?, tiefere nicht erkannte Fasern (Restbild: rote Grate neben den Fasern),
      simulierte Fasern zu breit (blau auf den Fasern), I_max, Form von σ(s), oberste = größtes s, Abbildung s → z, Konvergenz
      (jede β-Stufe 300 Iterationen ausgeschöpft), 53 Knoten s < 0,02 / 128 > 0,98.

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
