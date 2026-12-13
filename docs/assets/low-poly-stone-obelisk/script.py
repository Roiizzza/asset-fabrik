def build():
    mat = "stone"

    # --- Sockel (ca. 20% der Gesamthoehe) ---
    base_low = box("base_low", (1.0, 1.0, 0.2), (0, 0, 0.1), mat=mat)
    bevel(base_low, width=0.02, segments=2)
    smooth(base_low, False)

    base_up = box("base_up", (0.9, 0.9, 0.4), (0, 0, 0.4), mat=mat)
    bevel(base_up, width=0.02, segments=2)
    smooth(base_up, False)

    # --- Schaft (ca. 70% der Gesamthoehe) als 4 gestufte vierseitige Frustums ---
    shaft_segments = [
        (0.60, 1.125, 0.40, 0.35),
        (1.125, 1.650, 0.35, 0.30),
        (1.650, 2.175, 0.30, 0.25),
        (2.175, 2.700, 0.25, 0.20),
    ]
    for i, (z_bottom, z_top, r_bottom, r_top) in enumerate(shaft_segments, start=1):
        height = z_top - z_bottom
        z_center = (z_bottom + z_top) * 0.5
        seg = cone(
            f"shaft_{i}",
            r_bottom,
            r_top,
            height,
            (0, 0, z_center),
            (0, 0, 0),
            vertices=4,
            mat=mat,
        )
        bevel(seg, width=0.015, segments=2)
        smooth(seg, False)

    # --- Spitze (ca. 10% der Gesamthoehe) ---
    pyramid = cone("pyramid", 0.20, 0.0, 0.30, (0, 0, 2.85), (0, 0, 0), vertices=4, mat=mat)
    bevel(pyramid, width=0.015, segments=2)
    smooth(pyramid, False)