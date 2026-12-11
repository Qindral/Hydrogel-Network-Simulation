(* ::Package:: *)

(* ::Title:: *)
(*Renderer-Querprofil an die gemessenen Glocken angleichen (Bild 20mg_50nm_500kx_013)*)


(* ::Text:: *)
(*Nutzer, 2026-12-01: "ich wuerde nochmal die Funktion angleichen, denn sie wird zu schnell zu breit".*)
(*Daten: sections.csv, 400 Querprofile (10 nm entlang x 18 nm quer), dieselben wie in glocken_renderer.py (Teilbild A).*)
(**)
(*Bisheriger Renderer (V2 manuell, Nutzer 2026-11-25):  I(x) = A(s)/(s Sqrt[2 Pi]) Exp[-1/2 (x/s)^2],  A(s) = b (s - s0),  b = 1.71*10^5, s0 = 2.8 nm.*)
(*Hier verallgemeinert, damit Hoehe und Breite getrennt eingestellt werden koennen:*)
(*   Flaeche   A(s) = b Ramp[s - s0]^p*)
(*   Breite    w(s) = w0 + k Ramp[s - s0]^g*)
(*   Profil    I(x; s) = c + A(s)/(w(s) Sqrt[2 Pi]) Exp[-1/2 (x/w(s))^2]*)
(*Die Startwerte b = 1.71*10^5, s0 = 2.8, p = 1, w0 = 2.8, k = 1, g = 1, c = 0 ergeben genau den bisherigen Renderer (w = s).*)
(**)
(*Zuordnung: jedes gemessene Profil bekommt das s, dessen Spitze I(0; s) seinem Maximum entspricht (wie in glocken_renderer.py).*)
(*Liegt das Maximum ausserhalb der erreichbaren Spitzen, wird s an den Rand gesetzt; diese Profile sind rot und werden gezaehlt.*)
(*Bezug "Maximum inkl. Hintergrund": Profile wie gemessen. Bezug "minus Randniveau": von jedem Profil wird sein Randniveau*)
(*(Mittel ueber 7.5 <= |x| <= 9 nm, Spalte edge) abgezogen, dann sollte c = 0 sein.*)
(**)
(*Guete: RMS (counts) zwischen gemessenem Profil und zugeordneter Renderer-Kurve ueber |x| <= 9 nm, Median und Mittel.*)
(*Breitendiagnose: Halbwertsbreite (FWHM) gegen Kontrast, fuer Messung und Renderer mit derselben Regel: Grundlinie = Mittel*)
(*ueber |x| >= 7.5 nm, Spitze = Maximum ueber |x| <= 1 nm, Breite zwischen den Schnittpunkten mit halber Hoehe. Profile, die*)
(*im Fenster nicht auf die halbe Hoehe fallen, haben keine FWHM (zu breit fuer das 18-nm-Fenster).*)
(*(Die Gauss-Fits in sections.csv werden nicht benutzt: mit freiem Offset sind viele entartet, sigma bis 649 nm.)*)
(**)
(*Knoepfe "optimieren": FindMinimum (PrincipalAxis) des mittleren RMS ueber die genannten Parameter, Start = aktuelle Regler.*)
(*Ausfuehren: Datei in Mathematica oeffnen und "Run All Code" (oder Get["<Pfad>/renderer_angleichen.wl"] in einem Notebook).*)
(*"Werte ausgeben" schreibt die Funktion mit den aktuellen Werten (auch als Python-Zeile) ins Notebook.*)


(* ::Section:: *)
(*Daten*)


datei = "E:\\PhD Data Analysis\\SPT 2025 II\\Visualizations\\PhD Dis Bilder\\Experiments and Results - Data\\Hydrogel_Simulation\\rod_renderer_013_image\\profile_sections_10x18\\sections.csv";

roh = Import[datei, "CSV"];
kopf = First[roh]; zeilen = Rest[roh];
spalte[n_String] := zeilen[[All, First@FirstPosition[kopf, n]]];
iSpalten = Flatten@Position[kopf, _String?(StringStartsQ[#, "I_"] &), {1}];
xs = N[ToExpression[StringReplace[#, {"I_" -> "", "nm" -> ""}]] & /@ kopf[[iSpalten]]];
profileRoh = N@zeilen[[All, iSpalten]];
maxRoh = N@spalte["peak"];
randNiveau = N@spalte["edge"];
streng = spalte["strict"] /. {"True" -> True, "False" -> False};
iMitte = First@FirstPosition[xs, _?(Abs[#] < 10^-6 &)];


(* ::Section:: *)
(*Farben: 4 Farbwerte, linear zum Verlauf gemischt (wie COLORS in glocken_renderer.py)*)


hex[s_String] := RGBColor @@ (FromDigits[#, 16]/255. & /@ StringPartition[StringDrop[s, 1], 2]);
farbWerte = {"#293B88", "#3B6E8C", "#D98C3D", "#A6672D"};
farben = hex /@ farbWerte;
verlauf[t_?NumericQ] := Blend[farben, Clip[t, {0., 1.}]];


(* ::Section:: *)
(*Modell*)


par0 = <|"b" -> 1.71*^5, "s0" -> 2.8, "p" -> 1., "w0" -> 2.8, "k" -> 1., "g" -> 1., "c" -> 0.|>;   (* bisheriger Renderer *)

breite[s_, q_] := q["w0"] + q["k"] Ramp[s - q["s0"]]^q["g"];
flaeche[s_, q_] := q["b"] Ramp[s - q["s0"]]^q["p"];
profil[x_, s_, q_] := With[{w = breite[s, q]}, q["c"] + flaeche[s, q]/(w Sqrt[2. Pi]) Exp[-0.5 (x/w)^2]];

sGitter[q_] := q["s0"] + Subdivide[0.001, 80., 4000];

(* s je Zielspitze; gibt {s-Liste, erreicht-Liste} *)
sigmaFuer[ziele_List, q_] := Module[{sg = sGitter[q], pk, imax, mx, idx, f, lo, hi},
  pk = profil[0., sg, q];
  imax = First@Ordering[pk, -1];
  mx = FoldList[Max, pk[[;; imax]]];
  idx = Join[{1}, 1 + Flatten@Position[Differences[mx], d_ /; d > 0, {1}]];
  If[Length[idx] < 2, Return[{ConstantArray[sg[[1]], Length[ziele]], ConstantArray[False, Length[ziele]]}]];
  f = Interpolation[Transpose[{pk[[idx]], sg[[idx]]}], InterpolationOrder -> 1];
  {lo, hi} = {pk[[First@idx]], pk[[Last@idx]]};
  {Map[Which[# < lo, sg[[First@idx]], # > hi, sg[[Last@idx]], True, f[#]] &, ziele], Map[lo <= # <= hi &, ziele]}];

grenzSpitze[q_] := Max[profil[0., sGitter[q], q]];

daten[bezug_, nurStreng_] := Module[{sel = If[nurStreng, Flatten@Position[streng, True], Range[Length[maxRoh]]]},
  If[bezug === "roh", {profileRoh[[sel]], maxRoh[[sel]]}, {(profileRoh - randNiveau)[[sel]], (maxRoh - randNiveau)[[sel]]}]];

guete[prof_, ziele_, q_] := Module[{sig, erreicht},
  {sig, erreicht} = sigmaFuer[ziele, q];
  <|"sigma" -> sig, "erreicht" -> erreicht, "rms" -> MapThread[Sqrt@Mean[(#1 - profil[xs, #2, q])^2] &, {prof, sig}]|>];


(* ::Section:: *)
(*Breitendiagnose (gleiche Regel fuer Messung und Renderer)*)


fwhmKontrast[y_List] := Module[{n = Length[y], base, top, half, l, r, xl, xr},
  base = Mean[Pick[y, Thread[Abs[xs] >= 7.5]]];
  top = Max[Pick[y, Thread[Abs[xs] <= 1.]]];
  If[top <= base, Return[Missing["flach"]]];
  half = (top + base)/2;
  l = SelectFirst[Range[iMitte, 1, -1], y[[#]] < half &, Missing[]];
  r = SelectFirst[Range[iMitte, n], y[[#]] < half &, Missing[]];
  If[MissingQ[l] || MissingQ[r] || l == iMitte || r == iMitte, Return[Missing["zu breit"]]];
  xl = xs[[l]] + (half - y[[l]]) (xs[[l + 1]] - xs[[l]])/(y[[l + 1]] - y[[l]]);
  xr = xs[[r - 1]] + (half - y[[r - 1]]) (xs[[r]] - xs[[r - 1]])/(y[[r]] - y[[r - 1]]);
  {top - base, xr - xl}];

messBreiten = fwhmKontrast /@ profileRoh;          (* unabhaengig vom Bezug: die Grundlinie wird abgezogen *)


(* ::Section:: *)
(*Optimierung*)


optimiere[bezug_, nurStreng_, q_, frei_List] := Module[{prof, ziele, f, v, start, res},
  {prof, ziele} = daten[bezug, nurStreng];
  f[w_?(VectorQ[#, NumericQ] &)] := Module[{qq = Join[q, AssociationThread[frei -> w]]},
    If[qq["b"] <= 0 || qq["w0"] < 0.3 || qq["k"] < 0 || qq["g"] < 0.05 || qq["p"] < 0.05, 10.^9,
     Mean[guete[prof, ziele, qq]["rms"]]]];
  start = N@Lookup[q, frei];
  v = Array[Unique["v"] &, Length[frei]];
  res = Quiet@FindMinimum[f[v], Evaluate[Sequence @@ Transpose[{v, start, 1.03 start + 0.01}]], Method -> "PrincipalAxis",
     MaxIterations -> 15, AccuracyGoal -> 3, PrecisionGoal -> 3];
  Join[q, AssociationThread[frei -> (v /. Last[res])]]];

ausgabe[q_] := Print[Column[{
    Row[{"A(s) = ", NumberForm[q["b"], 5], " Ramp[s - ", NumberForm[q["s0"], 4], "]^", NumberForm[q["p"], 4]}],
    Row[{"w(s) = ", NumberForm[q["w0"], 4], " + ", NumberForm[q["k"], 4], " Ramp[s - ", NumberForm[q["s0"], 4], "]^", NumberForm[q["g"], 4]}],
    Row[{"I(x; s) = ", NumberForm[q["c"], 5], " + A(s)/(w(s) Sqrt[2 Pi]) Exp[-1/2 (x/w(s))^2]"}],
    "Python: " <> ToString[StringForm["dict(b=``, s0=``, p=``, w0=``, k=``, g=``, c=``)",
       Sequence @@ (ToString[N[Round[#, 1/10000]], InputForm] & /@ Lookup[q, {"b", "s0", "p", "w0", "k", "g", "c"}])]]}]];


(* ::Section:: *)
(*Interaktiv*)


Manipulate[
 Module[{q, prof, ziele, gu, sig, err, sMin, sMax, norm, sKurven, xf, yMin, yMax, gMess, gRend, gBreite, bsp, modBreite, refBreite, mb},
  q = <|"b" -> bE5 10.^5, "s0" -> s0, "p" -> p, "w0" -> w0, "k" -> k, "g" -> g, "c" -> c|>;
  {prof, ziele} = daten[bezug, nurStreng];
  gu = guete[prof, ziele, q];
  sig = gu["sigma"]; err = gu["erreicht"];
  {sMin, sMax} = MinMax[sig];
  norm = If[sMax > sMin, (# - sMin)/(sMax - sMin) &, 0. &];
  sKurven = Subdivide[sMin, sMax, Max[nK - 1, 1]];
  xf = Subdivide[-9., 9., 180];
  yMin = Min[0, Min[prof]]; yMax = 1.05 Max[Max[prof], profil[0., sMax, q]];
  gMess = ListLinePlot[Transpose[{xs, #}] & /@ prof,
    PlotStyle -> MapThread[If[#2, Directive[verlauf[norm[#1]], AbsoluteThickness[0.5]], Directive[Red, AbsoluteThickness[0.8]]] &, {sig, err}],
    PlotRange -> {{-9, 9}, {yMin, yMax}}, Frame -> True, Axes -> False, ImageSize -> 330,
    FrameLabel -> {"x (nm)", "Intensitaet (counts)"}, PlotLabel -> "gemessen (rot: Maximum nicht erreichbar)"];
  gRend = ListLinePlot[Table[Transpose[{xf, profil[xf, s, q]}], {s, sKurven}],
    PlotStyle -> (Directive[verlauf[norm[#]], AbsoluteThickness[0.8]] & /@ sKurven),
    PlotRange -> {{-9, 9}, {yMin, yMax}}, Frame -> True, Axes -> False, ImageSize -> 330,
    FrameLabel -> {"x (nm)", None}, PlotLabel -> Row[{"Renderer: ", nK, " Kurven, s = ", NumberForm[sMin, 3], " - ", NumberForm[sMax, 3], " nm linear"}]];
  mb = Cases[messBreiten[[If[nurStreng, Flatten@Position[streng, True], All]]], {_?NumericQ, _?NumericQ}];
  modBreite[qq_] := Cases[fwhmKontrast[profil[xs, #, qq]] & /@ Subdivide[qq["s0"] + 0.01, Max[sMax, qq["s0"] + 2], 150], {_?NumericQ, _?NumericQ}];
  gBreite = Show[
    ListPlot[mb, PlotStyle -> Directive[GrayLevel[0.35], Opacity[0.6], PointSize[0.009]]],
    ListLinePlot[{modBreite[par0], modBreite[q]}, PlotStyle -> {Directive[Gray, Dashed, AbsoluteThickness[1.2]], Directive[hex["#D98C3D"], AbsoluteThickness[2.5]]}],
    Frame -> True, Axes -> False, ImageSize -> 330, PlotRange -> {{0, All}, {0, 18}},
    FrameLabel -> {"Kontrast im Fenster (counts)", "FWHM (nm)"},
    PlotLabel -> "Punkte: Messung, Linie: Renderer, gestrichelt: bisher"];
  bsp = Ordering[ziele][[Max[1, Ceiling[# Length[ziele]]]]] & /@ {0.05, 0.25, 0.5, 0.75, 0.95, 1.};
  Column[{
    Row[{gMess, gRend, gBreite}, " "],
    Grid[Partition[Table[Show[
        ListPlot[Transpose[{xs, prof[[i]]}], PlotStyle -> Directive[GrayLevel[0.3], PointSize[0.012]]],
        Plot[profil[x, sig[[i]], q], {x, -9, 9}, PlotStyle -> Directive[verlauf[norm[sig[[i]]]], AbsoluteThickness[2]]],
        Frame -> True, Axes -> False, ImageSize -> 165, PlotRange -> {{-9, 9}, All},
        PlotLabel -> Style[Row[{"s = ", NumberForm[sig[[i]], 3], " nm, RMS ", Round[gu["rms"][[i]]]}], 9]], {i, bsp}], 6]],
    Grid[{
      {"Profile", Length[prof], "nicht erreichbar", Count[err, False]},
      {"RMS Median (counts)", Round@Median[gu["rms"]], "RMS Mittel (counts)", Round@Mean[gu["rms"]]},
      {"s-Bereich (nm)", Row[{NumberForm[sMin, 4], " - ", NumberForm[sMax, 4]}], "Grenzspitze (counts)", Round@grenzSpitze[q]}},
     Frame -> All, Alignment -> Left]
    }]],
 {{bE5, 1.71, "b (10^5 counts nm)"}, 0.3, 6, Appearance -> "Labeled"},
 {{s0, 2.8, "s0 (nm)"}, 0, 6, Appearance -> "Labeled"},
 {{p, 1., "Exponent p der Flaeche"}, 0.3, 2.5, Appearance -> "Labeled"},
 Delimiter,
 {{w0, 2.8, "w0 (nm), Breite bei s0"}, 0.5, 10, Appearance -> "Labeled"},
 {{k, 1., "k, Breitenzunahme"}, 0, 2, Appearance -> "Labeled"},
 {{g, 1., "Exponent g der Breite"}, 0.1, 1.5, Appearance -> "Labeled"},
 Delimiter,
 {{c, 0., "Untergrund c (counts)"}, 0, 30000, Appearance -> "Labeled"},
 {{bezug, "roh", "Bezug"}, {"roh" -> "Maximum inkl. Hintergrund", "rand" -> "minus Randniveau"}},
 {{nurStreng, False, "nur streng isolierte (14)"}, {True, False}},
 {{nK, 44, "Kurven"}, 5, 150, 1, Appearance -> "Labeled"},
 Delimiter,
 Button["bisheriger Renderer", {bE5, s0, p, w0, k, g, c} = {1.71, 2.8, 1., 2.8, 1., 1., 0.}],
 Button["optimieren: Breite (w0, k, g)",
  With[{r = optimiere[bezug, nurStreng, <|"b" -> bE5 10.^5, "s0" -> s0, "p" -> p, "w0" -> w0, "k" -> k, "g" -> g, "c" -> c|>, {"w0", "k", "g"}]},
   {bE5, s0, p, w0, k, g, c} = {r["b"]/10.^5, r["s0"], r["p"], r["w0"], r["k"], r["g"], r["c"]}], Method -> "Queued"],
 Button["optimieren: alles ausser c",
  With[{r = optimiere[bezug, nurStreng, <|"b" -> bE5 10.^5, "s0" -> s0, "p" -> p, "w0" -> w0, "k" -> k, "g" -> g, "c" -> c|>, {"b", "s0", "p", "w0", "k", "g"}]},
   {bE5, s0, p, w0, k, g, c} = {r["b"]/10.^5, r["s0"], r["p"], r["w0"], r["k"], r["g"], r["c"]}], Method -> "Queued"],
 Button["Werte ausgeben", ausgabe[<|"b" -> bE5 10.^5, "s0" -> s0, "p" -> p, "w0" -> w0, "k" -> k, "g" -> g, "c" -> c|>]],
 ControlPlacement -> Left, ContinuousAction -> False, SaveDefinitions -> True]
