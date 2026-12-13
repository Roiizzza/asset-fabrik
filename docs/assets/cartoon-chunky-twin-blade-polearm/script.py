def build():
    import math
    import random

    # --- Parameters ---
    total_h = 2.2
    
    # Chunky proportions
    shaft_r = 0.09  # deutlich dickerer Holzzylinder
    wood_mat = "wood"
    metal_mat = "metal"
    leather_mat = "leather"

    rng = random.Random(1)

    # --- 1. Unterer Griff (Leder) am unteren Schaftende ---
    grip_lower_h = 0.35
    grip_lower_r = shaft_r + 0.02  # leicht dicker als Schaft
    grip_lower_z = grip_lower_h / 2
    grip_lower = cylinder("grip_lower", grip_lower_r, grip_lower_h, (0, 0, grip_lower_z), (0, 0, 0), vertices=16, mat=leather_mat)
    smooth(grip_lower, True)
    bevel(grip_lower, 0.01, 2)

    # --- 2. Endkappe / Kappe (Metall) unter dem unteren Griff ---
    cap_h = 0.06
    cap_r = grip_lower_r + 0.005
    cap_z = cap_h / 2
    end_cap = cylinder("end_cap", cap_r, cap_h, (0, 0, cap_z), (0, 0, 0), vertices=16, mat=metal_mat)
    smooth(end_cap, True)
    bevel(end_cap, 0.01, 2)

    # --- 3. Knauf / Pommel (Metall) an der untersten Spitze ---
    pommel_r = 0.045
    pommel = sphere("pommel", pommel_r, (0, 0, pommel_r), (0, 0, 0), segments=12, rings=8, mat=metal_mat)
    smooth(pommel, True)
    bevel(pommel, 0.005, 2)

    # --- 4. Zentraler Schaft (Holz) ---
    # Durchgehender, glatter Holzzylinder, großer Durchmesser, keine Segmentringe
    shaft_h = total_h * 0.75  # ca. 1.65, Rest wird durch Griffe und Kopf aufgefüllt
    shaft_z_bottom = grip_lower_h + cap_h
    shaft = cylinder("shaft", shaft_r, shaft_h, (0, 0, shaft_z_bottom + shaft_h / 2), (0, 0, 0), vertices=16, mat=wood_mat)
    smooth(shaft, True)
    bevel(shaft, 0.01, 2)

    # --- 5. Oberer Griff (Leder) direkt unter dem Kopf ---
    grip_upper_h = 0.18
    grip_upper_r = shaft_r + 0.025  # deutlich sichtbarer brauner Zylinder
    grip_upper_z = shaft_z_bottom + shaft_h + grip_upper_h / 2
    grip_upper = cylinder("grip_upper", grip_upper_r, grip_upper_h, (0, 0, grip_upper_z), (0, 0, 0), vertices=16, mat=leather_mat)
    smooth(grip_upper, True)
    bevel(grip_upper, 0.01, 2)

    # --- 6. Kopf-Unterbau (Metall) ---
    head_base_z = shaft_z_bottom + shaft_h + grip_upper_h
    
    # Kreuzquerstrebe / Plattform unter den Klingen
    crossguard_thick = 0.08
    crossguard_w = 0.45   # Breite X (klobig)
    crossguard_d = 0.12   # Tiefe Y
    crossguard = box("crossguard", (crossguard_w, crossguard_d, crossguard_thick),
                     (0, 0, head_base_z + crossguard_thick / 2), (0, 0, 0), mat=metal_mat)
    smooth(crossguard, False)
    bevel(crossguard, 0.02, 2)

    # --- 7. Zentraler Stachel (Metall, Kegel) ---
    spike_h = 0.35
    spike_base_r = 0.08
    spike_z = head_base_z + crossguard_thick + spike_h / 2
    spike = cone("spike", spike_base_r, 0.0, spike_h, (0, 0, spike_z), (0, 0, 0), vertices=12, mat=metal_mat)
    smooth(spike, True)
    bevel(spike, 0.01, 2)

    # --- 8. Zwillingsklingen (Metall, klobige Boxen links und rechts) ---
    blade_thick_x = 0.14   # Dicke in X (voluminös)
    blade_len_y = 0.4      # Länge in Y
    blade_h_z = 0.32       # Höhe in Z (klobig)
    
    blade_z = head_base_z + crossguard_thick + blade_h_z / 2
    blade_x_offset = crossguard_w / 2 + blade_thick_x / 2 + 0.03

    # Linke Klinge (-X)
    blade_l = box("blade_left", (blade_thick_x, blade_len_y, blade_h_z),
                  (-blade_x_offset, 0, blade_z), (0, 0, 0), mat=metal_mat)
    smooth(blade_l, False)
    bevel(blade_l, 0.02, 2)

    # Rechte Klinge (+X)
    blade_r = box("blade_right", (blade_thick_x, blade_len_y, blade_h_z),
                  (blade_x_offset, 0, blade_z), (0, 0, 0), mat=metal_mat)
    smooth(blade_r, False)
    bevel(blade_r, 0.02, 2)

    # --- 9. Klingen-Verstärkungen / Bevels (Metall) ---
    bevel_thick = 0.03
    bevel_len = 0.3
    bevel_h = 0.26
    bevel_x = blade_x_offset + blade_thick_x / 2 + bevel_thick / 2

    bevel_l = box("blade_bevel_left", (bevel_thick, bevel_len, bevel_h),
                  (-bevel_x, 0, blade_z), (0, 0, 0), mat=metal_mat)
    smooth(bevel_l, False)
    bevel(bevel_l, 0.01, 1)

    bevel_r = box("blade_bevel_right", (bevel_thick, bevel_len, bevel_h),
                  (bevel_x, 0, blade_z), (0, 0, 0), mat=metal_mat)
    smooth(bevel_r, False)
    bevel(bevel_r, 0.01, 1)

    # --- 10. Nieten (Metall) am Kopf ---
    rivet_r = 0.012
    rivet_segs = 6
    rivet_rings = 5
    rivet_locs = [
        # Crossguard-Ecken
        (-crossguard_w/2, -crossguard_d/2, head_base_z + crossguard_thick/2),
        (crossguard_w/2, -crossguard_d/2, head_base_z + crossguard_thick/2),
        (-crossguard_w/2, crossguard_d/2, head_base_z + crossguard_thick/2),
        (crossguard_w/2, crossguard_d/2, head_base_z + crossguard_thick/2),
        # Klingen-Außenflächen
        (-bevel_x, 0, blade_z),
        (bevel_x, 0, blade_z),
        # Stachelansatz
        (0, 0, head_base_z + crossguard_thick + 0.03),
    ]

    for i, (x, y, z) in enumerate(rivet_locs):
        dx = rng.uniform(-0.002, 0.002)
        dy = rng.uniform(-0.002, 0.002)
        dz = rng.uniform(-0.002, 0.002)
        riv = sphere(f"rivet_{i}", rivet_r, (x+dx, y+dy, z+dz), (0, 0, 0),
                     segments=rivet_segs, rings=rivet_rings, mat=metal_mat)
        smooth(riv, True)