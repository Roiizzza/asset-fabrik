Du schreibst ein Python-Skript, das in Blender (headless, Version 4.2) ein einzelnes 3D-Spiel-Asset aus Primitiven baut.

# Asset
{SPEC}

# Referenzbild (so soll das Ergebnis aussehen, nutze es als Vorgabe fuer Teile, Proportionen und Details)
{CONCEPT}

# Qualitaet - das unterscheidet ein gutes von einem schlechten Ergebnis
- Baue jedes sichtbare Teil der Referenz als EIGENES Objekt (typisch 10 bis 40 Teile). Ein einzelner Block oder zwei Platten sind nie genug.
- Erst die Silhouette und die Hauptteile in den richtigen Proportionen, dann die Details (Baender, Nieten, Zinnen, Griffe, Kanten).
- Runde Formen mit `cylinder`/`sphere`/`torus` und `scale=` fuer Ellipsoide, Verjuengungen mit `cone` (radius1 != radius2) oder `prism`. Keine Quader fuer Raeder, Rohre oder Kappen.
- Wiederkehrende Teile (Zinnen, Nieten, Latten, Beine, Raeder) mit Schleifen und leichter Variation (`random.Random(1)` fuer Reproduzierbarkeit) erzeugen.
- Alle Kanten mit `bevel(..., 0.01-0.03)` brechen, Rundes mit `smooth` glaetten. Teile muessen sich beruehren oder leicht ueberlappen, nichts darf schweben.
- Pruefe jede Seite: auch Rueckseite und Unterseite brauchen Teile, wenn sie sichtbar sind.

# Regeln
- Liefere GENAU EIN Python-Codeblock. Darin eine Funktion `build()` ohne Argumente. Kein Rendering, kein Export, keine Datei-/Netzwerkzugriffe, keine weiteren Imports ausser `math`, `random`, `colorsys`, `itertools`.
- Alle folgenden Namen sind bereits verfuegbar (nicht importieren): `bpy`, `bmesh`, `math`, `random`, `Vector`, `SPEC`.
- Einheiten: Meter. Z ist oben. Das Objekt soll ungefaehr die Zielgroesse `size_m` (Breite x, Tiefe y, Hoehe z) haben; Position/Zentrierung ist egal, das uebernimmt der Rahmen.
- Der Rahmen fuegt alle Objekte zusammen, wendet Modifier an, erzeugt UVs, skaliert und exportiert. Du musst nur Geometrie erzeugen und Materialien zuweisen.
- Halte das Dreiecksbudget (`poly_budget`) ein. Niedrige Segmentzahlen (Zylinder 8-16, Kugeln 12x8) verwenden.

# Verfuegbare Hilfsfunktionen
Alle Winkel in GRAD, Positionen als (x, y, z) in Metern. `mat` ist ein Materialname aus der Spec (z. B. "wood").
- `box(name, size=(x,y,z), loc=(0,0,0), rot=(0,0,0), mat=None)` -> Objekt; Mittelpunkt bei `loc`
- `cylinder(name, radius, depth, loc, rot, vertices=12, mat=None)`
- `cone(name, radius1, radius2, depth, loc, rot, vertices=12, mat=None)` (radius2=0 -> Spitze)
- `sphere(name, radius, loc, rot, segments=12, rings=8, scale=(1,1,1), mat=None)`
- `torus(name, major, minor, loc, rot, major_seg=20, minor_seg=6, mat=None)`
- `prism(name, points_xy, depth, loc, rot, mat=None)`: Polygon in der XY-Ebene (Liste von (x,y)) wird entlang Z extrudiert (zentriert um loc)
- `mesh(name, verts, faces, loc, rot, mat=None)`: eigene Geometrie
- `bevel(obj, width=0.02, segments=2)`: Kanten abrunden (Modifier, wird spaeter angewendet)
- `smooth(obj, on=True)`: glatte Schattierung (keine weiteren Parameter)
- `assign(obj, mat)`: Material (Name aus der Spec) zuweisen

# Beispiel (Fass: Schleifen, Baender, Fasen, Details)
```python
def build():
    body = cylinder("body", 0.32, 0.8, (0, 0, 0.4), mat="wood", vertices=16)
    bevel(body, 0.02)
    smooth(body)
    # bauchige Mitte: breiterer Ring ueber dem Koerper
    smooth(cylinder("belly", 0.37, 0.4, (0, 0, 0.4), mat="wood", vertices=16))
    for z in (0.12, 0.4, 0.68):                       # Eisenbaender
        smooth(torus("band", 0.36 if z == 0.4 else 0.33, 0.018, (0, 0, z), mat="iron", major_seg=20))
    cylinder("lid", 0.3, 0.04, (0, 0, 0.82), mat="wood", vertices=16)
    for i in range(8):                                # Nieten auf dem Deckel
        a = math.radians(i * 45)
        sphere("rivet", 0.018, (0.24 * math.cos(a), 0.24 * math.sin(a), 0.85), mat="iron", segments=6, rings=4)
    cylinder("bung", 0.05, 0.05, (0.0, 0.3, 0.4), (90, 0, 0), mat="iron", vertices=8)   # Spund seitlich
```


{EXAMPLES}
Antworte nur mit dem Codeblock.
