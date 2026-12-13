def build():
    # Ziel: Würfel ca. 0.15m Kantenlänge
    # Korpus: 0.15 x 0.15 x 0.13 (Höhe), Deckel: 0.17 x 0.17 x 0.01 (Überstand 0.01)
    cw, cd, ch = 0.15, 0.15, 0.13  # Korpus Breite, Tiefe, Höhe
    lw, ld, lh = 0.17, 0.17, 0.01  # Deckel
    tw = 0.001  # Klebebanddicke
    
    # 1. Karton-Korpus (Basis)
    corpus = box("corpus", (cw, cd, ch), (0, 0, ch / 2), mat="cardboard")
    bevel(corpus, width=0.001, segments=1)
    smooth(corpus, False)

    # 2. Karton-Deckel (flach, überstehend)
    lid = box("lid", (lw, ld, lh), (0, 0, ch + lh / 2), mat="cardboard")
    bevel(lid, width=0.001, segments=1)
    smooth(lid, False)

    # 3. Klebeband oben (rechteckig, mittig auf Deckel)
    tape_top = box("tape_top", (0.08, 0.04, tw), (0, 0, ch + lh + tw / 2), mat="foil")
    bevel(tape_top, width=0.0005, segments=1)
    smooth(tape_top, False)

    # 4. Klebeband vorne-links (senkrecht an Kante, verbindet Deckel & Seite, ca. 0.15m lang, 0.02m breit)
    # Als dünner Quader um die Kante gelegt (45° gedreht), deckt Vorder- und Seitenfläche ab
    tape_fl = box("tape_front_left", (0.028, 0.002, ch + lh), (-cw/2, -cd/2, (ch + lh) / 2), (0, 0, 45), mat="foil")
    bevel(tape_fl, width=0.0005, segments=1)
    smooth(tape_fl, False)

    # 5. Klebeband unten-links (senkrecht, untere linke Ecke an der Seite)
    tape_bl = box("tape_bottom_left", (tw, 0.05, 0.05), (-cw/2 - tw/2, -cd/2 + 0.025, 0.025), mat="foil")
    bevel(tape_bl, width=0.0005, segments=1)
    smooth(tape_bl, False)

    # 6. Dunkle Flecken / Wasserlaufspuren auf Vorderseite (Geometrie-Näherung, Material Karton)
    # Vorderseite liegt bei y = -cd/2
    stain_z = [0.03, 0.06, 0.09, 0.11]
    stain_x = [-0.04, 0.02, -0.01, 0.03]
    for i, (z, x) in enumerate(zip(stain_z, stain_x)):
        stain = box(f"stain_{i}", (0.03, 0.0005, 0.02), (x, -cd/2 - 0.00025, z), mat="cardboard")
        bevel(stain, width=0.0002, segments=1)
        smooth(stain, False)

    # 7. Tränennieten links & rechts an den Seiten (Korpus)
    nr, nh = 0.0015, 0.008
    notch_l = cylinder("notch_left", nr, nh, (-cw/2, 0, ch/2), (0, 90, 0), vertices=8, mat="plastic")
    bevel(notch_l, width=0.0005, segments=1)
    smooth(notch_l, False)
    notch_r = cylinder("notch_right", nr, nh, (cw/2, 0, ch/2), (0, 90, 0), vertices=8, mat="plastic")
    bevel(notch_r, width=0.0005, segments=1)
    smooth(notch_r, False)

    # 8. Innenration (passt in Korpus, leicht kleiner)
    iw, id_, ih = 0.12, 0.12, 0.10
    inner = box("inner_ration", (iw, id_, ih), (0, 0, ih/2), mat="cardboard")
    bevel(inner, width=0.001, segments=1)
    smooth(inner, False)

    # 9. Kunststofffolie um Innenration
    film = box("plastic_film", (iw+0.005, id_+0.005, ih+0.005), (0, 0, ih/2 + 0.0025), mat="plastic")
    bevel(film, width=0.001, segments=1)
    smooth(film, False)

    # 10. Folie-Versiegelungsstreifen (oben auf Folie)
    seal = box("foil_seal", (iw, 0.02, 0.0005), (0, 0, ih + 0.005), mat="foil")
    bevel(seal, width=0.0002, segments=1)
    smooth(seal, False)