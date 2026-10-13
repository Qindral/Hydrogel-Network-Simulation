# Auftrag (Nutzer, 2026-10-13): dynamisches Netz

> Als nächsten würde ich gern eine weitere dynamische Eingenschaft simmulieren - und zwar die beweglichkeit des netzes und dei dynamischen verbindungen.
> da alles viscoelastisch und damit temperatur abhängig ist, würde ich gern das sterischen Hydrogel scaffold vermeiden und eine dynamsiche komponente einfügen.
>
> dabei soll erstmal nur ein künstlichen zittern simmuliert werden des gels, das monte carlo die segmente und die Kugeln bewegt - zum andern sollen die verbindungen dynamisch sein aber nur mit einer kleineren Wahrscheinlichkeit aufgehen, als wenn sie gar nicht da wären

Entwurf des Agenten (dem Nutzer vorgelegt): Fasern als Perlenketten (3 nm) mit Biegesteifigkeit aus Lp, harte Abstoßung
Faser–Faser, Faser–Kugel, Kugel–Kugel; Monte-Carlo-Schritte für Perlen (Zitteramplitude) und Kugeln; Verbindungen des Netzes
als Bindungen, ein Schritt, der eine Bindung öffnet, wird nur mit Wahrscheinlichkeit p < 1 angenommen; Auswertung D/D0 und n
der Kugeln gegen das starre Netz.

Antworten des Nutzers (2026-10-13, Auswahl):
- Geöffnete Verbindung: „Neue Partner möglich“ – jede Berührung zweier Fasern kann eine neue Bindung bilden.
- Parameter: „Kleiner Scan“ – p = 0,01 / 0,1 / 1 (1 = ohne Bindung) und Zittern 0,25 / 0,5 / 1 nm pro Schritt, dazu das starre Netz.
