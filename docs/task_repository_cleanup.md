# Repository aufräumen – Nutzerauftrag (2026-11-14)

Wörtlicher Auftrag; transportbedingte Backslashes und HTML-Leerzeichen bereinigt:

> okay Fourier funktioniert nicht
> aber es wäre gut, wenn der alte Algorythmus ausgereifter wird.
>
> könntest du die Skripte und funktionen durchgehen. Es sind hier verschiedene Aufgaben. der erste ist die Rekonstrukltion aufgeteilt in initial Guess, Render und z placement.
> dann gibt es expand und Diffusion simmulation und dann noch Hypopy bzw local thickness für die auswertung. zzgl andere Auswertungen.
>
> könntest du dieses Repository aufräumen! Die funktionen sollten nicht geändert werden, nur skripte und Architekture und Funktionen anordnung/Comments verbessert werden.

Umfang: fachliche Skriptordnung, eindeutige Importe, kompatible alte Einstiegspunkte,
Funktionszugänge, Kommentare und Dokumentation. Rechenverfahren, Signaturen, Parameter,
Cache-/Ergebnisnamen und Auswahl-/Fitregeln bleiben erhalten. Bestehende methodische Lücken werden
dokumentiert; die Strukturaufgabe integriert keinen neuen Renderer und startet keine neuen Messdatenläufe.

## Korrektur des Nutzers (2026-11-14, wörtlich)

> Es scheint so, als ob das Skript nicht aufgeräumt wurde, sondern lediglich Python-Skripte etabliert wurden mit einer Verlinkung zu den entsprechenden, in verschiedene Skripte. Und die Fourier-Analyse habe ich gelöscht, die soll ganz. Und die Skripte sind für mich jetzt noch nicht aufgeräumt. Ist das so richtig?

Korrektur: Zusätzliche Weiterleitungen/Re-Export-Module entfernen; das verworfene Experiment vollständig aus dem Repository entfernen. Tatsächliche wissenschaftliche Implementierungen und deren aktive Parameter bewahren. Gespeicherte Ergebnisdaten auf E: werden hierbei nicht gelöscht.

## Präzisierung des Nutzers (2026-11-15, wörtlich)

> Du darfst die Funktionen nicht ändern, aber sowohl ein neues Skripte platzieren als auch dann leere Skripte löschen. Ich möchte, dass es insgesamt übersichtlich ist und aufgeteilt ist in die verschiedenen Bereiche. Und falls du Skripte noch brauchst, wo du Modulen hineinplatzieren musst, darfst du natürlich das auch machen.

Umsetzung: vorhandene Definitionen physisch verschieben, Aufrufer/Importe anpassen und leere Altdateien entfernen. Signaturen, Defaults, Rechenanweisungen und aktiver gemeinsamer Zustand bleiben erhalten. Keine reinen Verweisfassaden.
