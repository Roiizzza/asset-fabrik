def build():
    # --- Hauptkorpus (Leder) ---
    body = box("body", size=(0.24, 0.09, 0.145), loc=(0.0, 0.0, 0.0725), mat="leather")
    bevel(body, width=0.01, segments=2)
    smooth(body)

    # --- Rueckseite (Leder) ---
    back = box("back", size=(0.23, 0.01, 0.135), loc=(0.0, -0.05, 0.0725), mat="leather")
    bevel(back, width=0.005, segments=1)
    smooth(back)

    # --- Deckel / Klappe (Leder), gebogene Schale ueber die gesamte Vorderbreite ---
    flap = box("flap", size=(0.24, 0.08, 0.08), loc=(0.0, 0.06, 0.1125), mat="leather")
    bevel(flap, width=0.008, segments=2)
    smooth(flap)

    # --- Riemen seitlich (flacher Rechteckstreifen, Leder) ---
    strap = box("strap", size=(0.04, 0.1, 0.05), loc=(0.13, 0.0, 0.0725), mat="leather")
    bevel(strap, width=0.005, segments=1)
    smooth(strap)

    # --- Schnallenrahmen (Metallring, D-Form) ---
    buckle = torus("buckle", major=0.006, minor=0.0018,
                   loc=(0.155, 0.0, 0.0725), rot=(0, 90, 0),
                   mat="metal", major_seg=12, minor_seg=6)
    smooth(buckle)

    # --- Schnallenstift (Metallzylinder) ---
    pin = cylinder("pin", radius=0.001, depth=0.004,
                   loc=(0.155, 0.0, 0.0725), rot=(0, 0, 0),
                   vertices=6, mat="metal")
    smooth(pin)

    # --- Nieten (kleine Metallzylinder an spezifischen Positionen) ---
    rivet_positions = [
        ("rivet_flap_tl", -0.11, 0.095, 0.152),
        ("rivet_flap_tr",  0.11, 0.095, 0.152),
        ("rivet_flap_c",    0.0,  0.095, 0.140),
        ("rivet_body_bl",  -0.115, 0.045, 0.015),
        ("rivet_body_br",   0.115, 0.045, 0.015),
        ("rivet_strap",     0.145, 0.0,   0.050),
    ]
    for name, x, y, z in rivet_positions:
        riv = cylinder(name, radius=0.0025, depth=0.002,
                       loc=(x, y, z),
                       vertices=8, mat="metal")
        smooth(riv)

    # --- Gurten-Schlaufe auf der Rueckseite (duenner Torus, Leder) ---
    loop = torus("belt_loop", major=0.008, minor=0.0015,
                 loc=(0.0, -0.055, 0.06), rot=(90, 0, 0),
                 mat="leather", major_seg=10, minor_seg=4)
    smooth(loop)

    # --- Dekorative Nieten als winzige Kegel auf dem Deckel ---
    stud_positions = [
        ("stud_l", -0.06, 0.095, 0.130),
        ("stud_r",  0.06, 0.095, 0.130),
    ]
    for name, x, y, z in stud_positions:
        cone(name, radius1=0.0015, radius2=0.0005, depth=0.003,
             loc=(x, y, z), vertices=6, mat="metal")