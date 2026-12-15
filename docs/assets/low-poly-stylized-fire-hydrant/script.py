import math
import random

def build():
    rng = random.Random(1)

    # --- Dimensions (ca. size_m = 0.3 x 0.3 x 1.0) ---
    base_w = 0.36
    base_h = 0.12
    shaft_r = 0.11
    shaft_h = 0.68
    collar_h = 0.03
    collar_r = shaft_r + 0.015
    cap_h = 0.13
    cap_bot_r = shaft_r + 0.02
    cap_top_r = 0.07
    nut_h = 0.04
    nut_r = 0.022

    # --- Seitenauslässe korrigiert: größer (ca. 0.06 m Durchmesser) mit Sechskantmutter am Ende ---
    outlet_r = 0.03          # Radius -> Durchmesser ca. 0.06 m
    outlet_d = 0.11          # Länge des seitlichen Auslasses
    outlet_x = shaft_r + 0.018  # Sitz seitlich am Schaft
    nut_outlet_r = 0.028     # Sechskantmutter am Endstück
    nut_outlet_h = 0.07

    bolt_size = 0.014
    bolt_r_pos = base_w / 2.0 - 0.02
    bolt_z = base_h + 0.02

    # --- Z-Layout (Boden bei 0) ---
    z_base_top = base_h
    z_shaft_bot = z_base_top
    z_shaft_top = z_shaft_bot + shaft_h
    z_collar_bot = z_shaft_top
    z_cap_bot = z_collar_bot + collar_h
    z_cap_top = z_cap_bot + cap_h
    z_nut_bot = z_cap_top
    z_mid = z_shaft_bot + shaft_h / 2.0

    MAT_BODY = "body"
    MAT_CAP = "cap"

    def octagon(r):
        pts = []
        for i in range(8):
            a = math.radians(i * 45.0)
            pts.append((r * math.cos(a), r * math.sin(a)))
        return pts

    # --- Fuß (oktogonales Prisma, breiter als Schaft) ---
    base = prism("base", octagon(base_w / 2.0), base_h, (0.0, 0.0, base_h / 2.0), mat=MAT_BODY)
    bevel(base, 0.01, segments=1)

    # --- Schaft (oktogonales Prisma) ---
    shaft = prism("shaft", octagon(shaft_r), shaft_h, (0.0, 0.0, z_shaft_bot + shaft_h / 2.0), mat=MAT_BODY)
    bevel(shaft, 0.01, segments=1)

    # --- Kragen (dünner Silberring unter der Kappe) ---
    collar = cylinder("collar", collar_r, collar_h, (0.0, 0.0, z_collar_bot + collar_h / 2.0), vertices=10, mat=MAT_CAP)
    bevel(collar, 0.008, segments=1)

    # --- Kappe (facetierter Kegelstumpf) ---
    cap = cone("cap", cap_bot_r, cap_top_r, cap_h, (0.0, 0.0, z_cap_bot + cap_h / 2.0), vertices=8, mat=MAT_CAP)
    bevel(cap, 0.01, segments=1)

    # --- Kappennut (kleine Silber-Sechskantmutter oben) ---
    cap_nut = cylinder("cap_nut", nut_r, nut_h, (0.0, 0.0, z_nut_bot + nut_h / 2.0), vertices=6, mat=MAT_CAP)
    bevel(cap_nut, 0.006, segments=1)

    # --- Seitenauslässe (links und rechts) ---
    # Links (voll sichtbar)
    left_outlet = cylinder("outlet_left", outlet_r, outlet_d, (-outlet_x, 0.0, z_mid), rot=(0.0, 90.0, 0.0), vertices=8, mat=MAT_BODY)
    bevel(left_outlet, 0.01, segments=1)

    left_nut_x = -outlet_x - outlet_d / 2.0 - 0.005
    left_nut = cylinder("outlet_nut_left", nut_outlet_r, nut_outlet_h, (left_nut_x, 0.0, z_mid), rot=(0.0, 90.0, 0.0), vertices=6, mat=MAT_BODY)
    bevel(left_nut, 0.006, segments=1)

    # Rechts (teilweise sichtbar, aber komplett gebaut)
    right_outlet = cylinder("outlet_right", outlet_r, outlet_d, (outlet_x, 0.0, z_mid), rot=(0.0, 90.0, 0.0), vertices=8, mat=MAT_BODY)
    bevel(right_outlet, 0.01, segments=1)

    right_nut_x = outlet_x + outlet_d / 2.0 + 0.005
    right_nut = cylinder("outlet_nut_right", nut_outlet_r, nut_outlet_h, (right_nut_x, 0.0, z_mid), rot=(0.0, 90.0, 0.0), vertices=6, mat=MAT_BODY)
    bevel(right_nut, 0.006, segments=1)

    # --- Bolts am Fuß (4x, leichte Variation) ---
    for i in range(4):
        a = math.radians(i * 90.0 + 45.0)
        bx = bolt_r_pos * math.cos(a)
        by = bolt_r_pos * math.sin(a)
        bs = bolt_size * (1.0 + rng.uniform(-0.1, 0.1))
        bolt = box(f"bolt_{i}", (bs, bs, bs), (bx, by, bolt_z), mat=MAT_CAP)
        bevel(bolt, 0.004, segments=1)