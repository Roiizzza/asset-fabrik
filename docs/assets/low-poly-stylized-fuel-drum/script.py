def build():
    rnd = random.Random(1)

    # --- Hauptkorper (Zylinder) ---
    # Breite 0.6 m (Radius 0.3), Korperhoehe 0.84 m, mit Deckel gesamt 0.9 m
    body = cylinder("body_main", radius=0.30, depth=0.84, loc=(0, 0, 0.42), vertices=16, mat="body")
    bevel(body, width=0.02, segments=2)
    smooth(body)

    # --- Drei horizontale Verstärkungsrippen (flache Ringe) ---
    rib_zs = (0.21, 0.42, 0.63)
    for i, z in enumerate(rib_zs):
        rib = torus(f"rib_{i}", major=0.305, minor=0.018, loc=(0, 0, z), rot=(0, 0, 0),
                    major_seg=16, minor_seg=3, mat="lid_handles")
        bevel(rib, width=0.005, segments=1)
        smooth(rib)

    # --- Deckel (etwas breiterer Zylinder) ---
    lid_z = 0.87
    lid = cylinder("lid", radius=0.33, depth=0.06, loc=(0, 0, lid_z), vertices=16, mat="lid_handles")
    bevel(lid, width=0.015, segments=2)
    smooth(lid)

    # --- Zentrale Einfüllöffnung ---
    fill = cylinder("lid_fill", radius=0.05, depth=0.02, loc=(0, 0, lid_z + 0.04), vertices=8, mat="lid_handles")
    bevel(fill, width=0.004, segments=1)
    smooth(fill)

    # --- Entlüftung auf dem Deckel ---
    vent = cylinder("vent", radius=0.04, depth=0.03, loc=(0.20, 0.0, lid_z + 0.025), vertices=8, mat="lid_handles")
    bevel(vent, width=0.004, segments=1)
    smooth(vent)

    # --- Vier Bolts am Deckelumfang ---
    bolt_r = 0.29
    bolt_z = lid_z + 0.03
    for i in range(4):
        a = math.radians(i * 90.0 + rnd.uniform(-5.0, 5.0))
        bx = bolt_r * math.cos(a)
        by = bolt_r * math.sin(a)
        bolt = box(f"lid_bolt_{i}", size=(0.02, 0.02, 0.04), loc=(bx, by, bolt_z), mat="lid_handles")
        bevel(bolt, width=0.003, segments=1)

    # --- Griffe links und rechts (Oese + Drahtschleife) ---
    handle_z = 0.42
    handle_x = 0.32
    for side in (-1, 1):
        hx = side * handle_x
        # Befestigungslasche / Oese am Korper
        lug = box(f"handle_lug_{side}", size=(0.04, 0.04, 0.08), loc=(hx, 0.0, handle_z), mat="lid_handles")
        bevel(lug, width=0.003, segments=1)
        # Drahtschleife / Bügelgriff, senkrecht zur Fasswand
        loop = torus(f"handle_loop_{side}", major=0.06, minor=0.008, loc=(hx, 0.0, handle_z),
                     rot=(0, 90, 0), major_seg=12, minor_seg=3, mat="lid_handles")
        bevel(loop, width=0.003, segments=1)
        smooth(loop)

    # --- Gefahrenschutzstreifen (diagonale Boxen um die Mitte) ---
    stripe_z = 0.42
    stripe_h = 0.09
    stripe_w = 0.05
    stripe_l = 0.85
    stripe_data = [
        (30.0, -0.12, 0.0),
        (-30.0, 0.12, 0.0),
        (30.0, -0.12, 0.10),
        (-30.0, 0.12, -0.10),
    ]
    for i, (ang, ox, oy) in enumerate(stripe_data):
        stripe = box(f"stripe_{i}", size=(stripe_l, stripe_w, stripe_h),
                     loc=(ox, oy, stripe_z), rot=(0, 0, ang), mat="body")
        bevel(stripe, width=0.002, segments=1)

    # --- Ablassstopfen am Boden ---
    plug = cylinder("drain_plug", radius=0.03, depth=0.04, loc=(0.28, 0.0, 0.04), vertices=8, mat="lid_handles")
    bevel(plug, width=0.004, segments=1)
    smooth(plug)

    return