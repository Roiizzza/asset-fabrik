def build():
    MAT_C = "chassis"
    MAT_M = "mast"

    # ---------- Chassis & body ----------
    chassis = box("chassis", (0.9, 1.6, 0.6), (0, 0, 0.3), mat=MAT_C)
    bevel(chassis, 0.02, 2)

    counterweight = box("counterweight", (0.7, 0.5, 0.45), (0, -1.05, 0.525), mat=MAT_C)
    bevel(counterweight, 0.02, 2)

    cabin = box("cabin", (0.8, 0.7, 0.7), (0, 0.45, 0.85), mat=MAT_C)
    bevel(cabin, 0.02, 2)

    seat = box("seat", (0.3, 0.25, 0.2), (-0.15, 0.7, 1.2), mat=MAT_C)
    bevel(seat, 0.01, 2)

    steering = torus("steering_wheel", 0.12, 0.015, (-0.25, 0.95, 1.15), (90, 0, 0), major_seg=16, minor_seg=6, mat=MAT_M)
    smooth(steering)

    # ---------- Mast ----------
    mast_base = cylinder("mast_base", 0.18, 0.7, (-0.35, 0.55, 0.65), (0, 0, 0), vertices=12, mat=MAT_M)
    smooth(mast_base)
    mast_mid = cylinder("mast_mid", 0.14, 0.6, (-0.35, 0.55, 1.3), (0, 0, 0), vertices=12, mat=MAT_M)
    smooth(mast_mid)
    mast_top = cylinder("mast_top", 0.10, 0.5, (-0.35, 0.55, 1.9), (0, 0, 0), vertices=12, mat=MAT_M)
    smooth(mast_top)

    # Hydraulic cylinders
    for i, ox in enumerate((-0.30, -0.40)):
        hyd = cylinder(f"hydro_{i}", 0.025, 1.1, (ox, 0.55, 1.2), (0, 0, 0), vertices=8, mat=MAT_M)
        smooth(hyd)

    # Fork carriage
    carriage = box("fork_carriage", (0.25, 0.35, 0.4), (-0.35, 0.8, 0.9), mat=MAT_M)
    bevel(carriage, 0.01, 2)

    # Fork arms
    for i, ox in enumerate((-0.31, -0.39)):
        fork = box(f"fork_{i}", (0.04, 0.9, 0.12), (ox, 0.8 + 0.45, 0.85), mat=MAT_M)
        bevel(fork, 0.01, 2)

    # Load backrest
    backrest = box("load_backrest", (0.2, 0.25, 0.5), (-0.35, 1.25, 1.1), mat=MAT_M)
    bevel(backrest, 0.01, 2)

    # ---------- Overhead guard ----------
    posts = [(-0.55, 0.35), (-0.15, 0.35), (-0.55, 0.95), (-0.15, 0.95)]
    for i, (px, py) in enumerate(posts):
        post = cylinder(f"guard_post_{i}", 0.03, 0.9, (px, py, 1.95), (0, 0, 0), vertices=8, mat=MAT_M)
        smooth(post)

    for py in (0.35, 0.95):
        bar = cylinder(f"guard_bar_x_{py}", 0.03, 0.45, (-0.35, py, 2.4), (0, 90, 0), vertices=8, mat=MAT_M)
        smooth(bar)
    for px in (-0.55, -0.15):
        bar = cylinder(f"guard_bar_y_{px}", 0.03, 0.65, (px, 0.65, 2.4), (90, 0, 0), vertices=8, mat=MAT_M)
        smooth(bar)

    for i, px in enumerate((-0.5, -0.42, -0.34, -0.26)):
        slat = box(f"guard_slat_{i}", (0.02, 0.7, 0.03), (px, 0.65, 2.42), mat=MAT_M)
        bevel(slat, 0.005, 2)

    # ---------- Wheels ----------
    wheels = [(-0.35, -0.8), (0.35, -0.8), (-0.35, 0.5), (0.35, 0.5)]
    for i, (wx, wy) in enumerate(wheels):
        wheel = cylinder(f"wheel_{i}", 0.25, 0.14, (wx, wy, 0.25), (0, 90, 0), vertices=12, mat=MAT_M)
        bevel(wheel, 0.02, 2)
        smooth(wheel)

    # ---------- Bolts / details ----------
    bolts = [(-0.35, 0.55, 1.35), (-0.35, 0.55, 1.95), (-0.25, 0.55, 1.6), (-0.45, 0.55, 1.6)]
    for i, (bx, by, bz) in enumerate(bolts):
        bolt = box(f"bolt_{i}", (0.03, 0.03, 0.06), (bx, by, bz), mat=MAT_M)
        bevel(bolt, 0.005, 2)