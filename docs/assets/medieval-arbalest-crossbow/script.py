def build():
    import math
    import random

    # --- Dimensions (Spec: 0.85 x 0.18 x 0.55, Reviewer demands Prod width 0.6) ---
    total_len = 0.85
    rear_section_len = 0.15          # Separater Abzugsbereich hinten
    main_stock_len = total_len - rear_section_len  # 0.70
    stock_w_rear = 0.07
    stock_w_front = 0.10
    stock_h = 0.09
    cheek_len = 0.12
    cheek_w = 0.085
    cheek_h = 0.11

    # PROD (Steel Bow) - Reviewer: Width ~0.6m, mounted front third (~X=0.25)
    prod_root_x = 0.25
    prod_half_span = 0.30            # Total width 0.6m
    prod_root_z = stock_h + 0.01     # Mounted on top of stock
    prod_tip_z = 0.38                # Tips curve up high
    prod_tip_x = prod_root_x + 0.12  # Tips forward (recurve)
    limb_segments = 4                # Curved segments per limb
    limb_r_root = 0.022
    limb_r_tip = 0.008

    # STIRRUP (Front of stock)
    stirrup_x = total_len / 2.0      # 0.425
    stirrup_r_major = 0.035
    stirrup_r_minor = 0.007

    # WINDLASS (Rear section)
    windlass_x = -total_len / 2.0 + 0.05  # -0.375
    windlass_z = stock_h + 0.03
    roller_r = 0.012
    roller_w = 0.07
    crank_r = 0.005
    crank_len = 0.045

    # TRIGGER (Rear end)
    trigger_x = -total_len / 2.0 + 0.02   # -0.405
    trigger_z = 0.015
    trigger_len = 0.10
    trigger_w = 0.025
    trigger_h = 0.012

    # BOLT TRACK
    track_len = main_stock_len - 0.05
    track_w = 0.012
    track_h = 0.006
    track_z = stock_h + track_h / 2.0 + 0.002

    # STRING
    string_r = 0.0045
    string_z = prod_tip_z
    string_y = prod_half_span

    # MATERIALS
    MAT_WOOD = "wood_stock"
    MAT_STEEL = "steel_prod"
    MAT_ROPE = "rope_string"

    rng = random.Random(42)

    # ==========================================
    # REAR STOCK / BUTT (Separater Abzugsbereich, 0.15m lang)
    # Prism: wider at bottom for shoulder, cheek rest on top
    rear_pts = [
        (-stock_w_rear/2.0 - 0.01, 0.0),
        (stock_w_rear/2.0 + 0.01, 0.0),
        (stock_w_rear/2.0, stock_h + 0.01),
        (-stock_w_rear/2.0, stock_h + 0.01)
    ]
    rear_stock = prism("rear_stock", rear_pts, rear_section_len,
                       (-total_len/2.0 + rear_section_len/2.0, 0.0, (stock_h+0.01)/2.0),
                       (0, -90, 0), mat=MAT_WOOD)
    bevel(rear_stock, 0.006, 2)
    smooth(rear_stock, True)

    # CHEEK REST (Auf Hinterschaft)
    cheek_x = -total_len/2.0 + rear_section_len - cheek_len/2.0
    cheek = box("cheek_rest", (cheek_len, cheek_w, cheek_h),
                (cheek_x, 0.0, stock_h + 0.01 + cheek_h/2.0), mat=MAT_WOOD)
    bevel(cheek, 0.005, 2)
    smooth(cheek, True)

    # REAR SIGHT (Auf Backe)
    sight_r = box("rear_sight", (0.012, 0.008, 0.022),
                  (cheek_x, 0.0, stock_h + 0.01 + cheek_h + 0.011), mat=MAT_STEEL)
    bevel(sight_r, 0.002, 1)
    smooth(sight_r, False)

    # ==========================================
    # MAIN STOCK (Lauf, 0.70m lang, verjüngt)
    main_pts = [
        (-stock_w_front/2.0, 0.0),
        (stock_w_front/2.0, 0.0),
        (stock_w_rear/2.0, stock_h),
        (-stock_w_rear/2.0, stock_h)
    ]
    # Center at X = (rear_section_len + main_stock_len/2) - total_len/2
    # Rear of main stock at X = -total_len/2 + rear_section_len = -0.275
    # Center at -0.275 + 0.35 = 0.075
    main_stock_center_x = -total_len/2.0 + rear_section_len + main_stock_len/2.0
    main_stock = prism("main_stock", main_pts, main_stock_len,
                       (main_stock_center_x, 0.0, stock_h/2.0),
                       (0, -90, 0), mat=MAT_WOOD)
    bevel(main_stock, 0.005, 2)
    smooth(main_stock, True)

    # BOLT TRACK (Auf Hauptschaft)
    track_x = main_stock_center_x
    track = box("bolt_track", (track_len, track_w, track_h),
                (track_x, 0.0, track_z), mat=MAT_WOOD)
    bevel(track, 0.001, 1)
    smooth(track, True)

    # FORE SIGHT (Vorn am Lauf, nah am Prod)
    sight_f_x = prod_root_x - 0.05
    sight_f = box("fore_sight", (0.008, 0.008, 0.018),
                  (sight_f_x, 0.0, stock_h + 0.009), mat=MAT_STEEL)
    bevel(sight_f, 0.001, 1)
    smooth(sight_f, False)

    # NUT / ROLLER RETENTION (Stahlblock im Track)
    nut_x = -0.05
    nut = box("nut", (0.018, 0.022, 0.015), (nut_x, 0.0, track_z + 0.002), mat=MAT_STEEL)
    bevel(nut, 0.002, 2)
    smooth(nut, False)

    # ==========================================
    # PROD (STAHLBOGEN) - Zwei gekrümmte Limbs aus Cone-Segmenten
    # Right Limb (+Y)
    seg_len = (prod_half_span * 1.1) / limb_segments  # Arc length approx
    curr_x, curr_y, curr_z = prod_root_x, 0.0, prod_root_z
    curr_pitch = 0.0  # Degrees
    curr_yaw = -90.0  # Point +Y
    radius = limb_r_root

    for i in range(limb_segments):
        t = (i + 0.5) / limb_segments
        radius = limb_r_root * (1 - t) + limb_r_tip * t
        # Curve: Pitch increases, Yaw stays -90 (mostly)
        target_pitch = 45.0 * (t ** 1.2)  # Strong curve up
        target_yaw = -90.0 + 10.0 * math.sin(t * math.pi)  # Slight recurve yaw
        # Average rotation for segment
        seg_pitch = (curr_pitch + target_pitch) / 2.0
        seg_yaw = (curr_yaw + target_yaw) / 2.0

        limb_seg = cone(f"prod_limb_r_{i}", radius * 1.05, radius * 0.95, seg_len,
                        (curr_x, curr_y, curr_z),
                        (seg_pitch, 0, seg_yaw), vertices=8, mat=MAT_STEEL)
        bevel(limb_seg, 0.002, 2)
        smooth(limb_seg, True)

        # Advance position (Forward kinematics approx)
        dx = seg_len * math.cos(math.radians(seg_pitch)) * math.cos(math.radians(seg_yaw))
        dy = seg_len * math.cos(math.radians(seg_pitch)) * math.sin(math.radians(seg_yaw))
        dz = seg_len * math.sin(math.radians(seg_pitch))
        curr_x += dx
        curr_y += dy
        curr_z += dz
        curr_pitch = target_pitch
        curr_yaw = target_yaw

    tip_r_x, tip_r_y, tip_r_z = curr_x, curr_y, curr_z

    # Left Limb (-Y) - Mirrored
    curr_x, curr_y, curr_z = prod_root_x, 0.0, prod_root_z
    curr_pitch = 0.0
    curr_yaw = 90.0  # Point -Y
    for i in range(limb_segments):
        t = (i + 0.5) / limb_segments
        radius = limb_r_root * (1 - t) + limb_r_tip * t
        target_pitch = 45.0 * (t ** 1.2)
        target_yaw = 90.0 - 10.0 * math.sin(t * math.pi)
        seg_pitch = (curr_pitch + target_pitch) / 2.0
        seg_yaw = (curr_yaw + target_yaw) / 2.0

        limb_seg = cone(f"prod_limb_l_{i}", radius * 1.05, radius * 0.95, seg_len,
                        (curr_x, curr_y, curr_z),
                        (seg_pitch, 0, seg_yaw), vertices=8, mat=MAT_STEEL)
        bevel(limb_seg, 0.002, 2)
        smooth(limb_seg, True)

        dx = seg_len * math.cos(math.radians(seg_pitch)) * math.cos(math.radians(seg_yaw))
        dy = seg_len * math.cos(math.radians(seg_pitch)) * math.sin(math.radians(seg_yaw))
        dz = seg_len * math.sin(math.radians(seg_pitch))
        curr_x += dx
        curr_y += dy
        curr_z += dz
        curr_pitch = target_pitch
        curr_yaw = target_yaw

    tip_l_x, tip_l_y, tip_l_z = curr_x, curr_y, curr_z

    # PROD BINDINGS (Seilwickel an der Wurzel)
    for i, dz in enumerate([-0.018, -0.006, 0.006, 0.018]):
        b = cylinder(f"prod_binding_{i}", 0.025, 0.01,
                     (prod_root_x, 0.0, prod_root_z + dz),
                     (0, 0, 90), vertices=10, mat=MAT_ROPE)
        bevel(b, 0.001, 1)
        smooth(b, True)

    # PROD TIP CAPS (Steel loops for string)
    for name, tx, ty, tz in [("tip_cap_r", tip_r_x, tip_r_y, tip_r_z),
                             ("tip_cap_l", tip_l_x, tip_l_y, tip_l_z)]:
        cap = torus(name, 0.009, 0.003, (tx, ty, tz),
                    (90, 0, 0), major_seg=10, minor_seg=4, mat=MAT_STEEL)
        smooth(cap, True)

    # ==========================================
    # BOW STRING (Gedrehte Zylinder zwischen Tips)
    string_len = tip_r_y - tip_l_y  # ~0.6
    string_x = (tip_r_x + tip_l_x) / 2.0
    string_z = (tip_r_z + tip_l_z) / 2.0
    string = cylinder("bow_string", string_r, string_len,
                      (string_x, 0.0, string_z),
                      (0, 0, 90), vertices=8, mat=MAT_ROPE)  # 8 verts = twisted look
    smooth(string, True)

    # ==========================================
    # STIRRUP (Bügel vorn am Schaft)
    stirrup = torus("stirrup", stirrup_r_major, stirrup_r_minor,
                    (stirrup_x, 0.0, -0.01),
                    (0, 90, 0), major_seg=16, minor_seg=4, mat=MAT_STEEL)
    bevel(stirrup, 0.002, 1)
    smooth(stirrup, True)

    # ==========================================
    # WINDLASS (Spanner im Hinterschaft)
    roller = cylinder("windlass_roller", roller_r, roller_w,
                      (windlass_x, 0.0, windlass_z),
                      (0, 0, 90), vertices=12, mat=MAT_STEEL)
    bevel(roller, 0.003, 2)
    smooth(roller, True)

    for side, y_pos in [(1, roller_w/2.0), (-1, -roller_w/2.0)]:
        crank = cylinder(f"windlass_crank_{side}", crank_r, crank_len,
                         (windlass_x, y_pos, windlass_z),
                         (0, 0, 0), vertices=6, mat=MAT_STEEL)
        bevel(crank, 0.002, 1)
        smooth(crank, True)
        knob = sphere(f"windlass_knob_{side}", crank_r * 1.8,
                      (windlass_x, y_pos, windlass_z + crank_len),
                      segments=8, rings=6, mat=MAT_WOOD)
        smooth(knob, True)

    # Ratchet & Pawl
    ratchet = cylinder("windlass_ratchet", 0.018, 0.008,
                       (windlass_x, roller_w/2.0 + 0.01, windlass_z),
                       (0, 0, 90), vertices=10, mat=MAT_STEEL)
    bevel(ratchet, 0.001, 1)
    smooth(ratchet, True)
    pawl = box("windlass_pawl", (0.012, 0.004, 0.008),
               (windlass_x, roller_w/2.0 + 0.022, windlass_z + 0.012),
               (0, 0, -25), mat=MAT_STEEL)
    bevel(pawl, 0.001, 1)
    smooth(pawl, False)

    # ==========================================
    # TRIGGER (Einfacher Hebel am hinteren Ende, 0.1m lang, nach unten geneigt)
    trig = box("trigger", (trigger_len, trigger_w, trigger_h),
               (trigger_x, 0.0, trigger_z),
               (0, 0, -30), mat=MAT_STEEL)  # Rot Z -30: lever points down/back
    bevel(trig, 0.003, 2)
    smooth(trig, False)

    # TRIGGER GUARD (Bügel)
    guard = torus("trigger_guard", 0.022, 0.004,
                  (trigger_x - 0.015, 0.0, -0.002),
                  (90, 0, 0), major_seg=12, minor_seg=3, mat=MAT_STEEL)
    smooth(guard, True)

    # ==========================================
    # DECORATION: RIVETS / BOLTS (Stahlkugeln an Schaftseiten)
    rivet_r = 0.005
    rivet_z = stock_h / 2.0
    for x_pos in [-0.35, -0.2, -0.05, 0.1, 0.25, 0.4]:
        for y_sign in [-1, 1]:
            y_pos = y_sign * (stock_w_front/2.0 + 0.004)
            riv = sphere(f"rivet_{x_pos:.2f}_{y_sign}", rivet_r,
                         (x_pos, y_pos, rivet_z),
                         segments=6, rings=4, mat=MAT_STEEL)
            smooth(riv, True)

    # SLING SWIVELS (Boden)
    for x_pos in [-0.38, 0.38]:
        sw = torus(f"swivel_{x_pos:.2f}", 0.01, 0.0025,
                   (x_pos, 0.0, -0.005),
                   (0, 90, 0), major_seg=8, minor_seg=3, mat=MAT_STEEL)
        smooth(sw, True)