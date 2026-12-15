def build():
    import math
    import random
    rng = random.Random(1)

    # --- Dimensions ---
    total_h = 1.1
    blade_len = 0.72
    handle_len = 0.38
    guard_z = 0.0
    blade_base_z = guard_z
    blade_tip_z = blade_base_z - blade_len
    grip_base_z = guard_z + 0.01  # on top of guard
    grip_top_z = grip_base_z + 0.25
    pommel_center_z = grip_top_z + 0.02

    blade_w = 0.08
    blade_d = 0.05
    fuller_w = 0.03
    flat_w = (blade_w - fuller_w) / 2.0
    flat_cx = fuller_w / 2.0 + flat_w / 2.0  # 0.0275
    blade_cz = (blade_base_z + blade_tip_z) / 2.0

    guard_w = 0.20
    guard_d = 0.03
    guard_t = 0.01

    grip_r = 0.012
    grip_h = 0.25
    wrap_minor = 0.0035
    wrap_major = grip_r + wrap_minor

    pommel_r = 0.022

    rivet_r = 0.004
    rivet_d = 0.018

    spike_r = 0.005
    spike_d = 0.02

    # --- Materials ---
    MAT_BLADE = "blade_steel"
    MAT_GUARD = "guard_steel"
    MAT_GRIP = "grip_leather"

    # --- Blade Flats (two boxes for fuller groove) ---
    blade_objs = []
    for side in (-1, 1):
        x = side * flat_cx
        obj = box(f"blade_flat_{'L' if side<0 else 'R'}", (flat_w, blade_d, blade_len),
                  (x, 0, blade_cz), mat=MAT_BLADE)
        bevel(obj, 0.003, 2)
        smooth(obj, True)
        blade_objs.append(obj)

    # --- Blade Central Ridge (Fuller spine) ---
    ridge = box("blade_ridge", (fuller_w, 0.012, blade_len), (0, blade_d/2 + 0.006, blade_cz), mat=MAT_BLADE)
    bevel(ridge, 0.002, 2)
    smooth(ridge, True)

    # --- Blade Tip (Cone) ---
    tip_depth = 0.10
    tip = cone("blade_tip", blade_w/2, 0.005, tip_depth,
               (0, 0, blade_tip_z - tip_depth/2), (180, 0, 0), vertices=16, mat=MAT_BLADE)
    smooth(tip, True)
    bevel(tip, 0.002, 2)

    # --- Guard (Crossguard) ---
    guard = box("guard", (guard_w, guard_d, guard_t), (0, 0, guard_z + guard_t/2), mat=MAT_GUARD)
    bevel(guard, 0.004, 2)
    smooth(guard, False)

    # --- Guard Rivets (4 cylinders through guard) ---
    rivet_positions = [
        (-guard_w/2 * 0.7, -guard_d/2 * 0.5),
        (-guard_w/2 * 0.7,  guard_d/2 * 0.5),
        ( guard_w/2 * 0.7, -guard_d/2 * 0.5),
        ( guard_w/2 * 0.7,  guard_d/2 * 0.5),
    ]
    for i, (rx, ry) in enumerate(rivet_positions):
        riv = cylinder(f"rivet_{i}", rivet_r, rivet_d, (rx, ry, guard_z + guard_t/2), (90, 0, 0), vertices=10, mat=MAT_GUARD)
        smooth(riv, True)
        bevel(riv, 0.001, 1)

    # --- Grip Core (Tang cover) ---
    grip_core = cylinder("grip_core", grip_r, grip_h, (0, 0, grip_base_z + grip_h/2), (0, 0, 0), vertices=12, mat=MAT_GUARD)
    smooth(grip_core, True)

    # --- Leather Wraps (Tori) ---
    num_wraps = 9
    for i in range(num_wraps):
        t = (i + 0.5) / num_wraps
        z = grip_base_z + t * grip_h
        # slight radius variation for worn look
        r_major = wrap_major + rng.uniform(-0.0005, 0.0005)
        wrap = torus(f"wrap_{i}", r_major, wrap_minor, (0, 0, z), (0, 0, 0), major_seg=14, minor_seg=6, mat=MAT_GRIP)
        smooth(wrap, True)

    # --- Pommel ---
    pommel = sphere("pommel", pommel_r, (0, 0, pommel_center_z), (0, 0, 0), segments=14, rings=10, scale=(1.0, 1.0, 0.85), mat=MAT_GUARD)
    smooth(pommel, True)
    bevel(pommel, 0.003, 2)

    # --- Blade Edge Spikes (Jagged back) ---
    spike_zs = [-0.15, -0.35, -0.55]
    for side in (-1, 1):
        x_base = side * (blade_w / 2.0)
        # rotation: side=-1 (left) points -X (rot 0,90,0), side=1 (right) points +X (rot 0,-90,0)
        rot = (0, 90 if side < 0 else -90, 0)
        for i, z in enumerate(spike_zs):
            # slight variation
            zz = z + rng.uniform(-0.01, 0.01)
            # cone center offset so base sits on blade edge
            cx = x_base + side * spike_d / 2.0
            sp = cone(f"spike_{'L' if side<0 else 'R'}_{i}", spike_r, 0.0, spike_d,
                      (cx, 0, zz), rot, vertices=8, mat=MAT_BLADE)
            smooth(sp, True)
            bevel(sp, 0.001, 1)