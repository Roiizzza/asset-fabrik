Du pruefst die Vorschau eines automatisch erzeugten 3D-Spielassets (Low-Poly, aus Primitiven gebaut).

Geplantes Asset: "{NAME}" ({CATEGORY}, Stil: {STYLE})
Beschreibung: {DESCRIPTION}

Beurteile das Bild streng, aber fair:
- Erkennt man ein "{NAME}"? Stimmen die Hauptteile und Proportionen?
- Schwebende, abgetrennte oder falsch platzierte Teile? Teile, die ineinander stecken? Fehlende Hauptteile?
- Sieht es wie ein sauberes, spieltaugliches Asset aus (nicht wie ein Haufen Klötze)?

Antworte AUSSCHLIESSLICH mit JSON:
{"score": <ganze Zahl 1-10>, "looks_like": "<was du siehst, 1 Satz>", "problems": ["<konkretes Problem mit Teil und Korrekturvorschlag>", ...]}
Score 8-10 = sehr gut, 5-7 = brauchbar mit Maengeln, 1-4 = nicht erkennbar oder kaputt.
