Du schreibst ein Python-Skript, das in Blender (headless, Version 4.2) ein einzelnes 3D-Spiel-Asset aus Primitiven baut.

# Asset
{SPEC}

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

# Beispiel
```python
def build():
    box("seat", (0.5, 0.5, 0.06), (0, 0, 0.45), mat="wood")
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder("leg", 0.03, 0.45, (sx * 0.2, sy * 0.2, 0.225), mat="wood", vertices=8)
    bevel(box("back", (0.5, 0.05, 0.5), (0, -0.225, 0.73), mat="wood"), 0.01)
```

Antworte nur mit dem Codeblock.
