def build():
    import math
    import random

    rng = random.Random(1)

    MAT_ROCK = "rock_stone"
    MAT_MOSS = "moss_green"
    MAT_DIRT = "dirt_brown"

    def rock(name, size, loc, rot=(0, 0, 0), bevel_w=0.015):
        obj = box(name, size, loc, rot, mat=MAT_ROCK)
        if bevel_w > 0:
            bevel(obj, bevel_w, 1)  # Low segment count for hard edges
        smooth(obj, False)
        return obj

    def moss_patch(name, size, loc):
        obj = box(name, size, loc, mat=MAT_MOSS)
        smooth(obj, False)
        return obj

    def dirt_patch(name, size, loc):
        obj = box(name, size, loc, mat=MAT_DIRT)
        smooth(obj, False)
        return obj

    # ==========================================
    # 1. UNTERE BASIS: 3-4 flache, breite Quader
    # Tiefe ~1.5m (Y), Höhe ~0.15m, verteilt am Boden
    # ==========================================
    base_h = 0.15
    rock("base_front", (1.9, 0.65, base_h), (0.0, -0.45, base_h / 2))
    rock("base_back", (1.6, 0.65, base_h), (0.0, 0.55, base_h / 2))
    rock("base_left", (0.6, 1.1, base_h), (-0.85, 0.05, base_h / 2))
    rock("base_right", (0.6, 1.1, base_h), (0.85, 0.05, base_h / 2))

    # ==========================================
    # 2. LINKE SEITE: Vertikaler Stapel (3-4 große Quader)
    # Gesamt-Höhe ~1.0m, Breite ~0.5m, Start auf Basis (Z=0.15)
    # ==========================================
    left_x, left_y = -0.85, 0.05
    z_curr = base_h
    # Block 1 (unten)
    s1 = (0.55, 0.5, 0.3)
    rock("left_1", s1, (left_x, left_y, z_curr + s1[2] / 2))
    z_curr += s1[2]
    # Block 2
    s2 = (0.5, 0.45, 0.3)
    rock("left_2", s2, (left_x - 0.02, left_y + 0.02, z_curr + s2[2] / 2))
    z_curr += s2[2]
    # Block 3
    s3 = (0.45, 0.4, 0.25)
    rock("left_3", s3, (left_x - 0.03, left_y, z_curr + s3[2] / 2))
    z_curr += s3[2]
    # Block 4 (oben, kleiner)
    s4 = (0.35, 0.35, 0.2)
    rock("left_4", s4, (left_x - 0.02, left_y - 0.02, z_curr + s4[2] / 2))
    left_top_z = z_curr + s4[2] / 2  # ~1.25

    # ==========================================
    # 3. RECHTE SEITE: Großer schräg stehender Quader
    # Breite 0.8m (X), Höhe 0.85m, Neigung 20° nach rechts (Rot Y -20°)
    # ==========================================
    right_w, right_d, right_h = 0.8, 0.55, 0.85
    # Zentrum der Box bei Z = base_h + right_h/2 = 0.15 + 0.425 = 0.575
    # Rot um Y: -20° -> Oberkante kippt nach +X (rechts)
    rock("right_slant", (right_w, right_d, right_h),
         (0.75, -0.05, base_h + right_h / 2),
         rot=(0, -20, 0), bevel_w=0.02)
    right_top_z = base_h + right_h  # ~1.0 (an der hohen Kante)

    # ==========================================
    # 4. OBERER ZENTRALER BLOCK: Spitzer Keil/Prisma
    # Höhe 0.55m, Breite 0.4m, mittig auf ~Z=1.05 (zwischen den Türmen)
    # ==========================================
    wedge_h = 0.55
    wedge_base_z = max(left_top_z, right_top_z) - 0.2  # ~1.05
    # Prisma: 4 Punkte im XY (Raute/Keilform), Extrusion in Z
    # Breite X: 0.4, Tiefe Y: 0.25
    pts = [(-0.2, -0.12), (0.2, -0.12), (0.1, 0.12), (-0.1, 0.12)]
    wedge = prism("top_wedge", pts, wedge_h,
                  (0.0, 0.0, wedge_base_z + wedge_h / 2),
                  (0, 0, 0), mat=MAT_ROCK)
    bevel(wedge, 0.015, 1)
    smooth(wedge, False)
    top_peak_z = wedge_base_z + wedge_h  # ~1.6 (Zielhöhe 1.5, okay für Silhouette)

    # ==========================================
    # 5. FUGE / SPALTE: Dünner hoher Quader zwischen den Blöcken
    # ==========================================
    rock("fissure", (0.06, 0.3, 0.7), (0.05, 0.15, base_h + 0.35 + 0.35), bevel_w=0.005)

    # ==========================================
    # 6. LEHNENDE DREIECKSPRISMEN (Sekundärfelsen)
    # ==========================================
    # Links vorne
    p1 = prism("lean_left",
               [(-0.15, -0.1), (0.15, -0.1), (0.0, 0.25)],
               0.35, (-0.6, 0.6, 0.5), (0, 0, 15), mat=MAT_ROCK)
    bevel(p1, 0.015, 1)
    smooth(p1, False)
    # Rechts hinten
    p2 = prism("lean_right",
               [(-0.12, -0.08), (0.12, -0.08), (0.0, 0.22)],
               0.3, (0.8, -0.6, 0.45), (0, 0, -12), mat=MAT_ROCK)
    bevel(p2, 0.015, 1)
    smooth(p2, False)

    # ==========================================
    # 7. RÜCKSEITE & UNTERSEITE
    # ==========================================
    rock("back_block", (0.7, 0.45, 0.5), (0.0, 0.9, 0.5))
    rock("under_base", (1.4, 1.0, 0.1), (0.0, 0.0, -0.01), bevel_w=0)

    # ==========================================
    # 8. MOOSFLECKEN: Kleine flache Boxen in Fugen & auf Kanten
    # ==========================================
    moss_data = [
        ("moss_top_wedge", (0.18, 0.1, 0.015), (0.0, 0.0, top_peak_z - 0.01)),
        ("moss_left_1", (0.12, 0.08, 0.012), (-0.85, 0.0, left_top_z - 0.05)),
        ("moss_left_2", (0.1, 0.07, 0.01), (-0.88, 0.05, left_top_z - 0.25)),
        ("moss_right_slant", (0.14, 0.09, 0.013), (0.9, 0.1, 0.95)),
        ("moss_fissure", (0.07, 0.05, 0.01), (0.05, 0.35, 1.1)),
        ("moss_back", (0.11, 0.07, 0.012), (0.0, 1.1, 0.85)),
        ("moss_base_f", (0.09, 0.06, 0.008), (-0.3, -0.4, base_h + 0.01)),
        ("moss_base_b", (0.08, 0.05, 0.008), (0.4, 0.5, base_h + 0.01)),
        ("moss_lean_l", (0.07, 0.05, 0.008), (-0.55, 0.65, 0.65)),
    ]
    for n, s, l in moss_data:
        moss_patch(n, s, l)

    # ==========================================
    # 9. ERDDEBRIS: Winzige Boxen an Basis & in Spalten
    # ==========================================
    dirt_data = [
        ("dirt_1", (0.08, 0.06, 0.035), (-0.95, -0.55, base_h / 2 + 0.02)),
        ("dirt_2", (0.06, 0.05, 0.03), (0.9, -0.6, base_h / 2 + 0.02)),
        ("dirt_3", (0.07, 0.05, 0.03), (-0.8, 0.85, base_h / 2 + 0.02)),
        ("dirt_4", (0.05, 0.04, 0.025), (0.75, 0.7, base_h / 2 + 0.02)),
        ("dirt_5", (0.05, 0.04, 0.02), (0.1, 0.3, 0.4)),
        ("dirt_6", (0.04, 0.03, 0.02), (-0.1, -0.2, 0.3)),
    ]
    for n, s, l in dirt_data:
        dirt_patch(n, s, l)