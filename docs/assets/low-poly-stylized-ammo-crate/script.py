def build():
    # Zielgroesse: 0.6 x 0.4 x 0.35 m (X, Y, Z)
    # Schlichte Holzkiste ohne Griffe, Metallbeschlaege, Nieten oder Schloss.

    # --- Korpus: geschlossenes Hauptvolumen hinter den eingelassenen Feldern ---
    body = box(
        "body_core",
        size=(0.54, 0.34, 0.30),
        loc=(0, 0, 0.15),
        mat="pine_wood"
    )
    bevel(body, 0.004)

    # --- Vier schmale, durchgehende Holz-Eckpfosten ---
    # Aussenmass des Korpus inklusive Pfosten: 0.58 x 0.38 m.
    # Der Deckel uebersteht dadurch auf jeder Seite um 0.01 m.
    corner_positions = [
        (-0.27, -0.17),
        (0.27, -0.17),
        (-0.27, 0.17),
        (0.27, 0.17)
    ]

    for i, (cx, cy) in enumerate(corner_positions):
        post = box(
            f"wood_corner_post_{i}",
            size=(0.04, 0.04, 0.30),
            loc=(cx, cy, 0.15),
            mat="pine_wood"
        )
        bevel(post, 0.002)

    # --- Flache, leicht eingelassene Seitenfelder ---
    # Die Felder reichen von der oberen Kante der Bodenleisten bis unter den Deckel.
    panel_height = 0.25
    panel_z = 0.175

    # Vorder- und Rueckseite: zwischen den inneren Kanten der Eckpfosten.
    for side, label in [(-1, "front"), (1, "back")]:
        box(
            f"recessed_panel_{label}",
            size=(0.50, 0.018, panel_height),
            loc=(0, side * 0.172, panel_z),
            mat="pine_wood"
        )

    # Linke und rechte Schmalseite.
    for side, label in [(-1, "left"), (1, "right")]:
        box(
            f"recessed_panel_{label}",
            size=(0.018, 0.30, panel_height),
            loc=(side * 0.272, 0, panel_z),
            mat="pine_wood"
        )

    # --- Untere horizontale Leisten, welche die Eckpfosten verbinden ---
    for side, label in [(-1, "front"), (1, "back")]:
        box(
            f"bottom_rail_{label}",
            size=(0.50, 0.026, 0.05),
            loc=(0, side * 0.174, 0.025),
            mat="pine_wood"
        )

    for side, label in [(-1, "left"), (1, "right")]:
        box(
            f"bottom_rail_{label}",
            size=(0.026, 0.30, 0.05),
            loc=(side * 0.274, 0, 0.025),
            mat="pine_wood"
        )

    # --- Flacher, leicht ueberstehender Deckel ---
    # Gesamte Deckelhoehe: 0.05 m, von Z=0.30 bis Z=0.35.
    lid_base = box(
        "lid_base",
        size=(0.60, 0.40, 0.022),
        loc=(0, 0, 0.311),
        mat="pine_wood"
    )
    bevel(lid_base, 0.003)

    # Mittiger Deckel-Einsatz; seine Oberflaeche liegt deutlich unter dem Rand.
    lid_insert = box(
        "lid_recessed_insert",
        size=(0.548, 0.348, 0.004),
        loc=(0, 0, 0.324),
        mat="pine_wood"
    )
    bevel(lid_insert, 0.001)

    # --- Erhabener Deckelrand aus vier einzelnen Holzleisten ---
    rim_height = 0.028
    rim_z = 0.336

    for side, label in [(-1, "front"), (1, "back")]:
        box(
            f"lid_raised_rim_{label}",
            size=(0.60, 0.025, rim_height),
            loc=(0, side * 0.1875, rim_z),
            mat="pine_wood"
        )

    for side, label in [(-1, "left"), (1, "right")]:
        box(
            f"lid_raised_rim_{label}",
            size=(0.025, 0.35, rim_height),
            loc=(side * 0.2875, 0, rim_z),
            mat="pine_wood"
        )

    return