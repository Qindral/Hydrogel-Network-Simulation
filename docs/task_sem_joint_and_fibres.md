# Auftrag: gemeinsame BSE+SE-Anpassung und iterative Faserrekonstruktion (2026-10-15)

Wörtliche Aussagen des Nutzers.

Gemeinsame Anpassung (nach dem Vorschlag, die gleichzeitig aufgenommenen T1/T2-Bilder (BSE/SE) gemeinsam zu nutzen,
"Weg 1"):

> gerne

Iterative Faserrekonstruktion:

> nehme dir nun ein ersten SEM Bild zur auswahl und versuche hier mithilfe des verbesserten Algorythmus die Fasern
> Iterativ zu reconstruieren - mache 4 Iterationen
> als neue bedingung - versuche möglichst wenig Fasern zu verwenden, wobei die Fasern eine mindestlänge von 70 nm bis
> 800 nm haben können.
> Zeichne einen Graphen der die Residuen über die Iterationen anzeigt - und wieder auf die übliiche weise als html
> dargestellt.

Umsetzung und eigene Lesarten (dem Nutzer im Bericht genannt):

- Bild: Paar 013 (BSE) / 014 (SE), das Referenzbild der Arbeit; "verbesserter Algorithmus" = gemeinsame BSE+SE-Anpassung.
- "möglichst wenig Fasern": Stücke werden zu Fasern verbunden, danach wird jede Faser gestrichen, deren Wegfall die
  Anpassung weniger verschlechtert als eine BIC-Strafe 0,5·(Knotenzahl+1)·ln(Messpunkte).
- Länge 70–800 nm: Fasern > 800 nm werden in gleich lange Teile geteilt. Stücke < 70 nm: zwei Lesarten gerechnet –
  A (wörtlich) nicht angepasst, als Kandidaten für die nächste Iteration in der Reserve; B (unsichtbare Verlängerung)
  sichtbarer Teil einer Faser von mindestens 70 nm, Rest unter der sichtbaren Tiefe oder außerhalb des Bildes.
- Die Verbindungsbedingungen (Abstand, Winkel, Tiefensprung) werden von Iteration zu Iteration lockerer
  (`FIBRE_LINK_SCHEDULE`, PROPOSED).

Entscheidung des Nutzers zur Lesart der Mindestlänge (nach dem Vergleich A wörtlich / B unsichtbare Verlängerung,
2026-10-15):

> unsichtbare Verlängerung

Antworten auf die offenen Punkte (2026-10-15; 1 = gelockerte Verbindungsregeln je Iteration, 2 = sichtbare Tiefe 105 nm
aus der gemeinsamen Anpassung statt 60 nm, 3 = gemeinsame Anpassung für weitere T1/T2-Paare):

> 1. ja
> 2. okay, dann auf 105nm festlegen
> 3. ja tue das
>
> nutze aber ein subset des bildes - sodass die berechnung weniger Zeit dauert

Antworten (2026-10-16) auf: 1 = Würfel-Ergebnisse (gerechnet mit sichtbarer Tiefe 60 nm) mit 105 nm neu rechnen,
2 = die drei Bilder, bei denen die Serie das SE-Bild rekonstruiert hat, mit vertauschten Rollen rechnen:

> 1. ja 2. ja
