def build():
    rnd = random.Random(1)

    w, d, h = 0.6, 0.5, 1.8
    cz = h * 0.5
    ft = 0.04  # frame thickness

    # --- Frame (hull_steel) ---
    frame_left = box("frame_left", size=(ft, d, h), loc=(-w / 2 + ft / 2, 0, cz), mat="hull_steel")
    frame_right = box("frame_right", size=(ft, d, h), loc=(w / 2 - ft / 2, 0, cz), mat="hull_steel")
    frame_top = box("frame_top", size=(w, d, ft), loc=(0, 0, h - ft / 2), mat="hull_steel")
    frame_bottom = box("frame_bottom", size=(w, d, ft), loc=(0, 0, ft / 2), mat="hull_steel")
    for o in (frame_left, frame_right, frame_top, frame_bottom):
        bevel(o, 0.015, 2)

    # --- Side / back panels (panel_paint) ---
    side_right = box("side_right", size=(ft, d - 0.04, h - 0.08), loc=(w / 2 - ft / 2, 0, cz), mat="panel_paint")
    side_left = box("side_left", size=(ft, d - 0.04, h - 0.08), loc=(-w / 2 + ft / 2, 0, cz), mat="panel_paint")
    back_panel = box("back_panel", size=(w - 2 * ft, ft, h - 0.08), loc=(0, -d / 2 + ft / 2, cz), mat="panel_paint")
    for o in (side_right, side_left, back_panel):
        bevel(o, 0.01, 2)

    # --- Door (panel_paint) ---
    door = box("door", size=(0.50, 0.03, 1.72), loc=(0, d / 2 - 0.015, cz), mat="panel_paint")
    bevel(door, 0.01, 2)

    # --- Shelves (panel_paint) ---
    for i, sz in enumerate((0.45, 0.9, 1.35)):
        sh = box(f"shelf_{i}", size=(0.48, 0.44, 0.02), loc=(0, 0, sz), mat="panel_paint")
        bevel(sh, 0.005, 2)

    # --- Hinges (hull_steel) ---
    for i, zz in enumerate((1.6, 0.2)):
        hg = cylinder(f"hinge_{i}", radius=0.01, depth=0.12,
                      loc=(-w / 2 + ft / 2 + 0.01, d / 2 - 0.01, zz), mat="hull_steel")
        smooth(hg)

    # --- Handle (hull_steel) ---
    handle = box("handle", size=(0.03, 0.01, 0.05),
                 loc=(-0.20, d / 2 + 0.015, cz), mat="hull_steel")
    bevel(handle, 0.002, 2)

    # --- Lock / strike plate (hull_steel) ---
    lock_latch = box("lock_latch", size=(0.04, 0.02, 0.10), loc=(0.22, d / 2 + 0.01, cz), mat="hull_steel")
    strike_plate = box("strike_plate", size=(0.05, 0.02, 0.12),
                       loc=(w / 2 - ft / 2 + 0.015, d / 2 - 0.01, cz), mat="hull_steel")
    bevel(lock_latch, 0.005, 2)
    bevel(strike_plate, 0.005, 2)

    # --- Feet (hull_steel) ---
    foot_positions = [
        (-w / 2 + ft / 2 + 0.03, -d / 2 + ft / 2 + 0.03, ft / 2 + 0.025),
        (w / 2 - ft / 2 - 0.03, -d / 2 + ft / 2 + 0.03, ft / 2 + 0.025),
        (-w / 2 + ft / 2 + 0.03, d / 2 - ft / 2 - 0.03, ft / 2 + 0.025),
        (w / 2 - ft / 2 - 0.03, d / 2 - ft / 2 - 0.03, ft / 2 + 0.025),
    ]
    for i, (fx, fy, fz) in enumerate(foot_positions):
        fd = box(f"foot_{i}", size=(0.06, 0.06, 0.05), loc=(fx, fy, fz), mat="hull_steel")
        bevel(fd, 0.008, 2)

    # --- Vents (hull_steel) ---
    # Zwei Gruppen horizontaler Schlitze rechts oben und rechts unten
    for i, vz in enumerate((1.50, 1.52, 1.54)):
        vt = box(f"vent_top_{i}", size=(0.02, 0.01, 0.10),
                 loc=(w / 2 - ft / 2 + 0.01, 0, vz), mat="hull_steel")
        bevel(vt, 0.002, 2)
    for i, vz in enumerate((0.30, 0.32, 0.34)):
        vt = box(f"vent_bottom_{i}", size=(0.02, 0.01, 0.10),
                 loc=(w / 2 - ft / 2 + 0.01, 0, vz), mat="hull_steel")
        bevel(vt, 0.002, 2)

    # --- Rivets (hull_steel) ---
    rivet_positions = [
        (-w / 2 + ft / 2, d / 2, 0.3), (-w / 2 + ft / 2, d / 2, 0.7),
        (-w / 2 + ft / 2, d / 2, 1.1), (-w / 2 + ft / 2, d / 2, 1.5),
        (-0.2, d / 2, h - ft / 2), (0.0, d / 2, h - ft / 2), (0.2, d / 2, h - ft / 2),
        (w / 2 - ft / 2, d / 2, 0.3), (w / 2 - ft / 2, d / 2, 0.9), (w / 2 - ft / 2, d / 2, 1.5),
    ]
    for i, (rx, ry, rz) in enumerate(rivet_positions):
        rv = sphere(f"rivet_{i}", radius=0.006,
                    loc=(rx + rnd.uniform(-0.002, 0.002),
                         ry + rnd.uniform(-0.002, 0.002),
                         rz + rnd.uniform(-0.002, 0.002)),
                    segments=6, rings=4, mat="hull_steel")
        smooth(rv)

    # --- Corner trims (hull_steel) ---
    trim_positions = [
        (-w / 2 + ft / 2 - 0.01, -d / 2 + ft / 2 - 0.01, cz),
        (w / 2 - ft / 2 + 0.01, -d / 2 + ft / 2 - 0.01, cz),
        (-w / 2 + ft / 2 - 0.01, d / 2 - ft / 2 + 0.01, cz),
        (w / 2 - ft / 2 + 0.01, d / 2 - ft / 2 + 0.01, cz),
    ]
    for i, (tx, ty, tz) in enumerate(trim_positions):
        tr = box(f"corner_trim_{i}", size=(0.02, 0.02, h - 0.04), loc=(tx, ty, tz), mat="hull_steel")
        bevel(tr, 0.005, 2)

    # --- Panel seams on right side (hull_steel) ---
    for i, sz in enumerate((1.2, 0.6)):
        sm = box(f"seam_right_{i}", size=(0.01, 0.4, 0.01),
                 loc=(w / 2 - ft / 2, 0, sz), mat="hull_steel")
        bevel(sm, 0.002, 2)

    # --- Rubber seal around door frame (seal_rubber) ---
    seal = torus("seal", major=0.27, minor=0.008,
                 loc=(0, d / 2, cz), rot=(0, 90, 0),
                 major_seg=16, minor_seg=4, mat="seal_rubber")
    smooth(seal)

    return