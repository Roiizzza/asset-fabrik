import math
import random

def build():
    # --- Materials (nur aus Spec) ---
    MAT_WOOD = "bright_wood"
    MAT_GLASS = "glass_flask"
    MAT_METAL = "metal_knob"

    # --- Dimensions ---
    TOTAL_W, TOTAL_D, TOTAL_H = 0.5, 0.3, 0.9
    BASE_H = 0.15
    BASE_W, BASE_D = TOTAL_W, TOTAL_D
    
    LEG_R = 0.025  # Durchmesser 0.05
    LEG_H = 0.15
    LEG_INSET = 0.05
    
    PLATE_T = 0.03
    PLATE_W = BASE_W - 0.06
    PLATE_D = BASE_D - 0.04
    PLATE_Z_BOTTOM = BASE_H + LEG_H
    PLATE_Z_CENTER = PLATE_Z_BOTTOM + PLATE_T / 2
    
    FLASK_BASE_Z = PLATE_Z_BOTTOM + PLATE_T  # 0.33
    
    SEG = 12  # Low-poly aber rund
    RINGS = 6

    # ========== 1. SOCKEL (Massiver, abgerundeter Quader, Pink-Konzept -> MAT_WOOD) ==========
    base = box("base", (BASE_W, BASE_D, BASE_H), (0, 0, BASE_H / 2), mat=MAT_WOOD)
    smooth(base)

    # ========== 2. BEINE (4 Zylinder unter Mittelplatte) ==========
    # Positionen: FL, FR, BR, BL
    leg_positions = [
        (-BASE_W/2 + LEG_INSET, -BASE_D/2 + LEG_INSET),  # FL Gelb
        ( BASE_W/2 - LEG_INSET, -BASE_D/2 + LEG_INSET),  # FR Gelb
        ( BASE_W/2 - LEG_INSET,  BASE_D/2 - LEG_INSET),  # BR Pink
        (-BASE_W/2 + LEG_INSET,  BASE_D/2 - LEG_INSET),  # BL Gelb
    ]
    leg_z_center = BASE_H + LEG_H / 2
    for i, (x, y) in enumerate(leg_positions):
        leg = cylinder(f"leg_{i}", LEG_R, LEG_H, (x, y, leg_z_center), vertices=SEG, mat=MAT_WOOD)
        smooth(leg)

    # ========== 3. MITTELPLATTE (Dünner abgerundeter Quader, 3 Aussparungen implizit) ==========
    plate = box("mid_plate", (PLATE_W, PLATE_D, PLATE_T), (0, 0, PLATE_Z_CENTER), mat=MAT_WOOD)
    smooth(plate)

    # ========== 4. FLASCHEN ==========
    # Flasche Links: Grün (Kegel+Kugel), Hals, Stopfen Weiß
    # Flasche Mitte: Orange (Kugel), Hals, Stopfen Weiß, Höchstes Element ~0.9
    # Flasche Rechts: Blau (Kugel), Hals, Stopfen Blau
    
    flask_x_pos = [-0.165, 0.0, 0.165]
    
    # Linkes Flaschen-Daten: (name_suffix, bulb_type, bulb_h, bulb_r, neck_h, total_target_top)
    # bulb_type: "cone_sphere" or "sphere"
    flasks_def = [
        ("L", "cone_sphere", 0.10, 0.11, 0.20, 0.90), # Cone base h=0.1, r=0.11->0.07; Sphere r=0.12; Neck 0.2; Stopper 0.03 -> Top ~0.33+0.1+0.24+0.2+0.03 = 0.9
        ("C", "sphere",      0.0,  0.14, 0.25, 0.90), # Sphere r=0.14 (h=0.28); Neck 0.25; Stopper 0.03 -> Top ~0.33+0.28+0.25+0.03 = 0.89
        ("R", "sphere",      0.0,  0.12, 0.20, 0.90), # Sphere r=0.12 (h=0.24); Neck 0.2; Stopper 0.03 -> Top ~0.33+0.24+0.2+0.03 = 0.8
    ]
    
    neck_r = 0.018
    stopper_h = 0.03
    stopper_r = neck_r * 1.3

    for suffix, btype, cone_h, bulb_r, neck_h, _ in flasks_def:
        name = f"flask_{suffix}"
        x = flask_x_pos[["L", "C", "R"].index(suffix)]
        z_cursor = FLASK_BASE_Z
        
        # Korpus (Inhalt sichtbar durch Glas-Material)
        if btype == "cone_sphere":
            # Kegel Basis
            cone_r1 = bulb_r
            cone_r2 = bulb_r * 0.6
            cone_obj = cone(f"{name}_cone", cone_r1, cone_r2, cone_h, (x, 0, z_cursor + cone_h/2), vertices=SEG, mat=MAT_GLASS)
            smooth(cone_obj)
            z_cursor += cone_h
            # Kugel Bauch
            sphere_r = bulb_r * 1.1
            sphere_obj = sphere(f"{name}_bulb", sphere_r, (x, 0, z_cursor + sphere_r), segments=SEG, rings=RINGS, mat=MAT_GLASS)
            smooth(sphere_obj)
            z_cursor += sphere_r * 2
        elif btype == "sphere":
            sphere_r = bulb_r
            sphere_obj = sphere(f"{name}_bulb", sphere_r, (x, 0, z_cursor + sphere_r), segments=SEG, rings=RINGS, mat=MAT_GLASS)
            smooth(sphere_obj)
            z_cursor += sphere_r * 2

        # Hals
        neck_obj = cylinder(f"{name}_neck", neck_r, neck_h, (x, 0, z_cursor + neck_h/2), vertices=SEG, mat=MAT_GLASS)
        smooth(neck_obj)
        z_cursor += neck_h

        # Stopfen
        # Links (L) Weiß, Mitte (C) Weiß, Rechts (R) Blau -> Alle MAT_METAL (Gold in Spec), Geometrie stimmt.
        stop_obj = cylinder(f"{name}_stopper", stopper_r, stopper_h, (x, 0, z_cursor + stopper_h/2), vertices=SEG, mat=MAT_METAL)
        smooth(stop_obj)
        z_cursor += stopper_h

    # ========== 5. SEITENSTREBEN (Spec: Two small boxes as side braces) ==========
    # Verbinden Basis-Beine mit Platten-Ecken (optisch)
    brace_w = 0.02
    brace_d = 0.02
    # Linkes Paar (Front & Back)
    # FL Leg: (-0.2, -0.1, 0.15) -> Plate Corner: (-0.22, -0.13, 0.315) approx
    # Einfache vertikale Streben an den Seiten der Basis/Platte
    brace_h = LEG_H + PLATE_T/2 # ~0.165
    brace_z = BASE_H + brace_h/2
    
    # Vorne Links & Hinten Links (x = -BASE_W/2 + 0.02)
    bx_left = -BASE_W/2 + 0.02
    for by in [-BASE_D/2 + 0.02, BASE_D/2 - 0.02]:
        brace = box(f"brace_left_{by:.2f}", (brace_w, brace_d, brace_h), (bx_left, by, brace_z), mat=MAT_WOOD)
        smooth(brace)
        
    # Vorne Rechts & Hinten Rechts (x = BASE_W/2 - 0.02)
    bx_right = BASE_W/2 - 0.02
    for by in [-BASE_D/2 + 0.02, BASE_D/2 - 0.02]:
        brace = box(f"brace_right_{by:.2f}", (brace_w, brace_d, brace_h), (bx_right, by, brace_z), mat=MAT_WOOD)
        smooth(brace)

    # ========== 6. OBERE DEKO KUGEL ENTFERNT (laut Korrektur) ==========
    # Kein top_knob