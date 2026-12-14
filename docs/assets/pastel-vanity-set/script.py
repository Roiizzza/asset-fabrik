def build():
    import math
    import random
    rng = random.Random(1)

    # --- Dimensions ---
    W, D, H = 1.2, 0.55, 1.45  # Target size
    top_thick = 0.04
    table_h = 0.78  # Table top surface height
    leg_h = table_h - top_thick
    leg_top_r = 0.04
    leg_bot_r = 0.022

    # Drawers
    drawer_h = 0.18
    drawer_gap = 0.01
    drawer_front_thick = 0.03
    drawer_body_depth = 0.10  # Korrektur: Schubladenkörper 0.1m tief
    drawer_w = W - 0.2
    drawer_start_z = table_h - top_thick - drawer_gap  # Top of first drawer front

    # Mirror (Oval)
    mirror_w = 0.6
    mirror_h = 0.5
    frame_thick = 0.035  # Frame profile width/thickness
    frame_depth = 0.03

    # Stool
    stool_h = 0.45
    stool_seat_thick = 0.04
    stool_seat_r = 0.175  # Korrektur: Durchmesser 0.35m -> Radius 0.175m
    stool_leg_h = stool_h - stool_seat_thick
    stool_leg_top_r = 0.03  # Korrektur: Beine stabilisieren
    stool_leg_bot_r = 0.02

    # --- Materials ---
    WOOD = "pastel_wood"
    TRIM = "white_trim"
    GOLD = "gold_accent"

    # ==========================================
    # VANITY TABLE
    # ==========================================

    # Table Top (Beveled Box)
    top = box("vanity_top", (W, D, top_thick), (0, 0, table_h - top_thick * 0.5), mat=WOOD)
    bevel(top, 0.025, segments=4)
    smooth(top)

    # Legs (4 Tapered Cylinders / Cones)
    leg_x = W * 0.5 - 0.08
    leg_y = D * 0.5 - 0.08
    leg_z = leg_h * 0.5
    positions = [
        (-leg_x, -leg_y), (leg_x, -leg_y),
        (-leg_x, leg_y),  (leg_x, leg_y)
    ]
    for i, (x, y) in enumerate(positions):
        rx = rng.uniform(-1.5, 1.5)
        ry = rng.uniform(-1.5, 1.5)
        leg = cone(f"leg_{i}", leg_top_r, leg_bot_r, leg_h, (x, y, leg_z), (rx, ry, 0), vertices=12, mat=WOOD)
        bevel(leg, 0.008, segments=2)
        smooth(leg)

    # Aprons (Front, Back, Sides)
    apron_thick = 0.035
    apron_h = 0.08
    apron_z = leg_h - apron_h * 0.5
    # Front
    front_apron = box("apron_front", (W - 0.16, apron_thick, apron_h), (0, -leg_y, apron_z), mat=WOOD)
    bevel(front_apron, 0.01)
    smooth(front_apron)
    # Back
    back_apron = box("apron_back", (W - 0.16, apron_thick, apron_h), (0, leg_y, apron_z), mat=WOOD)
    bevel(back_apron, 0.01)
    smooth(back_apron)
    # Sides
    side_apron_len = D - 0.16 - apron_thick
    for side_x, name in [(-leg_x, "L"), (leg_x, "R")]:
        sa = box(f"apron_side_{name}", (apron_thick, side_apron_len, apron_h), (side_x, 0, apron_z), mat=WOOD)
        bevel(sa, 0.01)
        smooth(sa)

    # Drawers (3 Fronts + Bodies + Knobs)
    for i in range(3):
        z_center = drawer_start_z - i * (drawer_h + drawer_gap) - drawer_h * 0.5
        z_top = z_center + drawer_h * 0.5
        z_bot = z_center - drawer_h * 0.5
        front_y = -D * 0.5

        # 1. Drawer Front Panel
        df = box(f"drawer_front_{i}", (drawer_w, drawer_front_thick, drawer_h), 
                 (0, front_y + drawer_front_thick * 0.5, z_center), mat=WOOD)
        bevel(df, 0.015, segments=3)
        smooth(df)

        # 2. Drawer Body (visible from back) - Korrektur: 0.1m tief
        db = box(f"drawer_body_{i}", (drawer_w - 0.02, drawer_body_depth, drawer_h - 0.01), 
                 (0, front_y + drawer_front_thick + drawer_body_depth * 0.5, z_center), mat=WOOD)
        bevel(db, 0.005, segments=2)
        smooth(db)

        # 3. Knob (Gold Cylinder)
        knob_r = 0.022
        knob_d = 0.03
        knob_y = front_y + drawer_front_thick + knob_d * 0.5
        knob = cylinder(f"knob_{i}", knob_r, knob_d, (0, knob_y, z_center), (90, 0, 0), vertices=12, mat=GOLD)
        bevel(knob, 0.004, segments=2)
        smooth(knob)

    # ==========================================
    # MIRROR (Oval Frame Construction)
    # ==========================================
    frame_x = 0
    frame_y = D * 0.5 - frame_depth * 0.5  # Back edge of table
    frame_z = table_h + mirror_h * 0.5

    # Frame Bars: Top, Bottom, Left, Right (Beveled Boxes form rounded oval corners)
    bar_w = mirror_w
    bar_h = frame_thick
    bar_d = frame_depth
    bevel_r = frame_thick * 0.9  # Large bevel for rounded corners merging

    # Top Bar
    b = box("mirror_frame_top", (bar_w, bar_d, bar_h), (frame_x, frame_y, frame_z + mirror_h * 0.5 - bar_h * 0.5), mat=GOLD)
    bevel(b, bevel_r, segments=4)
    smooth(b)
    # Bottom Bar
    b = box("mirror_frame_bot", (bar_w, bar_d, bar_h), (frame_x, frame_y, frame_z - mirror_h * 0.5 + bar_h * 0.5), mat=GOLD)
    bevel(b, bevel_r, segments=4)
    smooth(b)
    # Left Bar
    bar_h_v = mirror_h - frame_thick * 2
    b = box("mirror_frame_L", (frame_thick, bar_d, bar_h_v), (frame_x - mirror_w * 0.5 + frame_thick * 0.5, frame_y, frame_z), mat=GOLD)
    bevel(b, bevel_r, segments=4)
    smooth(b)
    # Right Bar
    b = box("mirror_frame_R", (frame_thick, bar_d, bar_h_v), (frame_x + mirror_w * 0.5 - frame_thick * 0.5, frame_y, frame_z), mat=GOLD)
    bevel(b, bevel_r, segments=4)
    smooth(b)

    # Mirror Glass (Thin Box centered in frame)
    glass_inset = 0.015
    glass = box("mirror_glass", 
                (mirror_w - frame_thick * 2 - glass_inset * 2, 0.005, mirror_h - frame_thick * 2 - glass_inset * 2), 
                (frame_x, frame_y + frame_depth * 0.5 + 0.0025, frame_z), 
                mat=TRIM)
    smooth(glass)

    # ==========================================
    # STOOL
    # ==========================================
    stool_y = -D * 0.5 - 0.4  # In front of table
    stool_x = 0
    stool_z_seat = stool_h - stool_seat_thick * 0.5

    # Seat (Flat Cylinder) - Korrektur: Radius 0.175
    seat = cylinder("stool_seat", stool_seat_r, stool_seat_thick, (stool_x, stool_y, stool_z_seat), (0, 0, 0), vertices=20, mat=WOOD)
    bevel(seat, 0.02, segments=4)
    smooth(seat)

    # Stool Legs (4 Short Tapered Cones) - Korrektur: Stärker, stabiler
    s_leg_r = 0.12  # Radius from center (inset from seat edge)
    s_leg_positions = [
        (-s_leg_r, -s_leg_r), (s_leg_r, -s_leg_r),
        (-s_leg_r, s_leg_r),  (s_leg_r, s_leg_r)
    ]
    for i, (x, y) in enumerate(s_leg_positions):
        lx = stool_x + x
        ly = stool_y + y
        lz = stool_leg_h * 0.5
        rx = rng.uniform(-2, 2)
        ry = rng.uniform(-2, 2)
        leg = cone(f"stool_leg_{i}", stool_leg_top_r, stool_leg_bot_r, stool_leg_h, (lx, ly, lz), (rx, ry, 0), vertices=10, mat=WOOD)
        bevel(leg, 0.006, segments=2)
        smooth(leg)

    # Stretchers (Connecting stool legs)
    strut_d = 0.025
    strut_h = 0.025
    strut_z = stool_leg_h * 0.35
    span = s_leg_r * 2 - stool_leg_top_r * 2
    # Front/Back (along X)
    for n, y_off in [("F", -s_leg_r), ("B", s_leg_r)]:
        s = box(f"stool_strut_{n}", (span, strut_d, strut_h), (stool_x, stool_y + y_off, strut_z), mat=WOOD)
        bevel(s, 0.005)
        smooth(s)
    # Left/Right (along Y)
    for n, x_off in [("L", -s_leg_r), ("R", s_leg_r)]:
        s = box(f"stool_strut_{n}", (strut_d, span, strut_h), (stool_x + x_off, stool_y, strut_z), mat=WOOD)
        bevel(s, 0.005)
        smooth(s)