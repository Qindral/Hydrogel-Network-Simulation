# Auftrag: gestreckte Würfel, nur Fasermodell (2026-11-22)

Wörtlich:

> könntest du einen Würfel mit 30% streckung durchführen, sodass die Fasern sich verlängern und die verknpüfungspunkte weniger
> dicht sind.
>
> und eine zweite Version indem dieser verknüpfungsfaktor lambda von 20% (oben z=1) auf 45% (unten,z=0) linear anwächst
> gebe nur das faser modell aus.

> ich bin unterwegs auf meinem Laptop ... du solltest nur das Fasernetzwerk simulieren: mit den Parametern Charakteristiken wie man
> herausgefunden hat. Keine End zu end simulation von SEM bildern oder ähnlichem, nur die Würfel wie oben

> ich möchte, dass die begrenzung einem Würfel mit abgerundedet ecken folgt - aber Fasern sollen eine mindestlänge von 200 nm haben
> udn diese dürfen aus der Bergrenzung raus gehen, sodass die Oberfläche etwas diffus udn nicht streng ist.

Lesart:
- „30 % Streckung“ = linearer Expansionsfaktor λ = 1,30 (wie λ in expand.py), Variante „only junctions held“ (Kontakte hart,
  Länge/Krümmung geben nach → Fasern länger, Verknüpfungsdichte / λ³).
- „λ von 20 % oben auf 45 % unten“ = λ(zn) = 1,45 − 0,25 zn, lokal isotrop; als offener Block (Kegelstumpf), da periodisch nicht möglich.
- Ausgangsnetz = kalibrierter SEM-Würfel (CUBE_*, measured_20mg_D105).
- Begrenzung = Würfel mit abgerundeten Kanten/Ecken; Stücke, die sie schneiden, ≥ 200 nm (entlang der Faser nach außen verlängert).
