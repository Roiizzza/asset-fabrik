import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    case_w, case_d, case_h = 0.18, 0.09, 0.18  # Main case height 0.18, handle adds to 0.28
    case_cz = case_h / 2.0  # 0.09
    handle_major_r = 0.05
    handle_minor_r = 0.01
    handle_cz = case_h + handle_major_r  # 0.23 (Center of torus), Top = 0.28
    meter_r = 0.035
    meter_d = 0.03
    knob_major = 0.018
    knob_minor = 0.005

    # --- 1. Main Case (Chamfered Box) ---
    main_case = box("case_main", (case_w, case_d, case_h), (0, 0, case_cz), mat="scrap_metal")
    bevel(main_case, 0.006, segments=3)
    smooth(main_case)

    # --- 2. Meter Assembly (Front Face +X) ---
    # Recessed Cylinder Body
    meter_cx = case_w/2.0 - meter_d/2.0  # Recessed half depth
    meter_body = cylinder("meter_body", meter_r, meter_d, (meter_cx, 0, case_cz + 0.03), (0, 90, 0), vertices=16, mat="scrap_metal")
    smooth(meter_body)
    bevel(meter_body, 0.002)

    # Meter Glass Face (Front cap)
    glass = cylinder("meter_glass", meter_r * 0.9, 0.004, (case_w/2.0 + 0.001, 0, case_cz + 0.03), (0, 90, 0), vertices=16, mat="glass_face")
    smooth(glass)

    # Needle (Thin box pivoting center, pointing up initially)
    needle_len = meter_r * 0.85
    needle = box("meter_needle", (0.0015, needle_len, 0.001), (meter_cx, -needle_len/2.0 + 0.002, case_cz + 0.03 + meter_d/2.0 + 0.002), (0, 0, -40), mat="scrap_metal")
    smooth(needle)

    # Meter Screws (4 corners on bezel)
    screw_r = 0.003
    screw_d = 0.006
    offsets = [(-0.022, -0.022), (0.022, -0.022), (0.022, 0.022), (-0.022, 0.022)]
    for i, (dy, dz) in enumerate(offsets):
        screw = cylinder(f"meter_screw_{i}", screw_r, screw_d, (case_w/2.0 + 0.003, dy, case_cz + 0.03 + dz), (0, 90, 0), vertices=6, mat="scrap_metal")
        smooth(screw)

    # --- 3. Knob (Right Side -Y) ---
    knob_loc = (0, -case_d/2.0 - knob_minor - 0.001, case_cz + 0.02)
    knob = torus("knob_main", knob_major, knob_minor, knob_loc, (90, 0, 0), major_seg=16, minor_seg=6, mat="scrap_metal")
    smooth(knob)
    # Knob indicator line
    ind = box("knob_ind", (0.001, knob_major*0.9, 0.001), (knob_loc[0], knob_loc[1] - knob_minor - 0.001, knob_loc[2] + knob_major*0.4), (0, 0, 90), mat="yellow_tape")
    smooth(ind)

    # --- 4. Probe Assembly (Left Side +Y) ---
    # Base Box (Bracket) welded to case side
    br_w, br_d, br_h = 0.03, 0.025, 0.04
    br_loc = (0, case_d/2.0 + br_w/2.0, case_cz - 0.02)
    bracket = box("probe_bracket", (br_w, br_d, br_h), br_loc, mat="scrap_metal")
    bevel(bracket, 0.002)
    smooth(bracket)

    # Weld beads connecting bracket to case (4 small cylinders)
    for wx, wz in [(br_w/2.0, br_h/2.0), (-br_w/2.0, br_h/2.0), (br_w/2.0, -br_h/2.0), (-br_w/2.0, -br_h/2.0)]:
        wb = cylinder(f"probe_weld_{wx}_{wz}", 0.004, 0.002, (br_loc[0]+wx, case_d/2.0+0.001, br_loc[2]+wz), (90, 0, 0), vertices=6, mat="scrap_metal")
        smooth(wb)

    # Probe Tube (Cylinder on top of bracket, pointing Up +Z)
    probe_len = 0.12
    probe_r = 0.006
    probe_tube = cylinder("probe_tube", probe_r, probe_len, 
                          (br_loc[0], br_loc[1], br_loc[2] + br_h/2.0 + probe_len/2.0), 
                          (0, 0, 0), vertices=8, mat="scrap_metal")
    smooth(probe_tube)

    # Probe Tip (Cone)
    tip_h = 0.015
    probe_tip = cone("probe_tip", probe_r*1.5, 0.001, tip_h, (br_loc[0], br_loc[1], br_loc[2] + br_h/2.0 + probe_len + tip_h/2.0), (0, 0, 0), vertices=8, mat="scrap_metal")
    smooth(probe_tip)

    # Hinge Pin (Detail on bracket side)
    hinge_pin = cylinder("probe_hinge_pin", 0.003, br_d + 0.004, (br_loc[0], case_d/2.0, br_loc[2]), (90, 0, 0), vertices=8, mat="scrap_metal")
    smooth(hinge_pin)

    # --- 5. Handle (Top Arch - Torus) ---
    handle = torus("handle_main", handle_major_r, handle_minor_r, (0, 0, handle_cz), (90, 0, 0), major_seg=24, minor_seg=8, mat="scrap_metal")
    smooth(handle)

    # Handle Welds / Mounts (Rigid connection to case top: Front, Back, Left, Right)
    mount_w, mount_d, mount_h = 0.025, 0.015, 0.03
    # Front Mount (+X)
    fm = box("handle_mount_f", (mount_w, mount_d, mount_h), (0, 0, case_h + mount_h/2.0), mat="scrap_metal")
    bevel(fm, 0.002); smooth(fm)
    # Back Mount (-X) - symmetric, just one object centered covers both? No, separate for clarity.
    # Actually, 4 distinct blocks at 90 deg intervals on the torus major circle.
    for i, ang_deg in enumerate([0, 90, 180, 270]): # 0=+Y, 90=-X, 180=-Y, 270=+X? Standard math: 0=+X, 90=+Y. Torus rot (90,0,0) -> Major circle in XZ.
        # Torus param: angle around major circle (XZ plane). 0 deg = +X, 90 = +Z, 180 = -X, 270 = -Z.
        # We want mounts at 45, 135, 225, 315 (diagonals) or 0, 90, 180, 270 (cardinal).
        # Cardinal points on torus (XZ): (+R, 0), (0, +R), (-R, 0), (0, -R).
        # Mounts should be on the "sides" of the handle arch, connecting down to case corners roughly.
        # Let's place boxes at the 4 "feet" of the arch where it meets the case top (Z=case_h).
        # Torus center (0,0,handle_cz). Minor radius handle_minor_r.
        # Bottom of torus is at handle_cz - handle_major_r = case_h. Perfect.
        # The bottom circle of the torus touches the case top at 4 points if we align it?
        # Actually a torus is a ring. The bottom-most points are a circle at Y=0.
        # We need 4 distinct attachment blocks.
        ang = math.radians(ang_deg)
        mx = handle_major_r * math.cos(ang)
        mz = handle_cz + handle_major_r * math.sin(ang)
        # Only attach where mz ≈ case_h (bottom of torus). sin(ang) = -1 -> ang = 270 deg (-Z).
        # That's only one circle. 
        # Better: 4 Boxes welded to case top, reaching up to handle.
        pass # Simpler: Just 4 boxes on case corners reaching up.

    # 4 Mount blocks on case top corners connecting to handle
    mount_h = handle_cz - case_h  # 0.05
    for i, (sx, sy) in enumerate([(-1,-1), (1,-1), (1,1), (-1,1)]):
        mx = sx * (case_w/2.0 - 0.015)
        my = sy * (case_d/2.0 - 0.01)
        mount = box(f"handle_mount_{i}", (0.02, 0.015, mount_h), (mx, my, case_h + mount_h/2.0), mat="scrap_metal")
        bevel(mount, 0.001); smooth(mount)

    # Handle Grip Tape (Yellow strips wrapped around minor circumference at 4 quadrants)
    for i in range(4):
        ang = math.radians(i * 90 + 45) # Offset 45 deg
        # Position on major circle (XZ plane)
        mx = handle_major_r * math.cos(ang)
        mz = handle_cz + handle_major_r * math.sin(ang)
        # Only upper half (mz > handle_cz) -> sin > 0 -> 0 to 180 deg.
        if math.sin(ang) > 0:
            tape_w = 0.03
            # Rotation: align box X along major tangent? Or just flat on top.
            # Tangent to major circle in XZ: (-sin, 0, cos). Rot around Y.
            rot_y = math.degrees(ang) - 90
            tape = box(f"handle_tape_{i}", (tape_w, handle_minor_r*2.2, 0.002), (mx, 0, mz), (0, rot_y, 0), mat="yellow_tape")
            smooth(tape)

    # --- 6. Battery Hatch (Bottom -Z) ---
    hatch_w, hatch_d, hatch_h = 0.06, 0.04, 0.012
    hatch_loc = (0, 0, hatch_h/2.0)
    hatch = box("battery_hatch", (hatch_w, hatch_d, hatch_h), hatch_loc, mat="scrap_metal")
    bevel(hatch, 0.002); smooth(hatch)
    for i, (dx, dy) in enumerate([(-0.02, -0.01), (0.02, -0.01), (0.02, 0.01), (-0.02, 0.01)]):
        hs = cylinder(f"hatch_screw_{i}", 0.0025, 0.005, (dx, dy, hatch_h + 0.001), (0, 0, 0), vertices=6, mat="scrap_metal")
        smooth(hs)
    tape_t = 0.002; tape_w = 0.004
    box("hatch_tape_l", (hatch_w, tape_w, tape_t), (0, -hatch_d/2.0, hatch_h/2.0), mat="yellow_tape")
    box("hatch_tape_r", (hatch_w, tape_w, tape_t), (0, hatch_d/2.0, hatch_h/2.0), mat="yellow_tape")
    box("hatch_tape_f", (tape_w, hatch_d, tape_t), (-hatch_w/2.0, 0, hatch_h/2.0), mat="yellow_tape")
    box("hatch_tape_b", (tape_w, hatch_d, tape_t), (hatch_w/2.0, 0, hatch_h/2.0), mat="yellow_tape")

    # --- 7. Speaker Grille (Back Face -X) ---
    grille_w, grille_d, grille_h = 0.01, 0.05, 0.035
    grille_loc = (-case_w/2.0 - grille_w/2.0, 0, case_cz + 0.01)
    grille_box = box("speaker_grille_box", (grille_w, grille_d, grille_h), grille_loc, mat="scrap_metal")
    bevel(grille_box, 0.001); smooth(grille_box)
    hole_r = 0.002; hole_d = 0.012
    cols, rows = 5, 4
    for ix in range(cols):
        for iy in range(rows):
            hx = grille_loc[0] + grille_w/2.0 + hole_d/2.0 # Inside face (-X face, normal +X)
            hy = -grille_d/2.0 + (iy + 0.5) * grille_d / rows
            hz = grille_loc[2] - grille_h/2.0 + (ix + 0.5) * grille_h / cols
            hole = cylinder(f"speaker_hole_{ix}_{iy}", hole_r, hole_d, (hx, hy, hz), (0, 90, 0), vertices=6, mat="scrap_metal")
            smooth(hole)

    # --- 8. Tape Strips (Body) ---
    # Horizontal bands
    for i, z_off in enumerate([0.03, 0.13]):
        tape = box(f"body_tape_h_{i}", (case_w + 0.01, 0.006, 0.002), (0, 0, z_off), mat="yellow_tape")
        smooth(tape)
    # Vertical strips on sides (Front/Back)
    for i, x_off in enumerate([-case_w/2.0, case_w/2.0]):
        tape = box(f"body_tape_v_{i}", (0.006, case_d + 0.01, 0.002), (x_off, 0, case_cz), (0, 0, 90), mat="yellow_tape")
        smooth(tape)
    # Random small strips
    for i in range(6):
        ang = rng.uniform(0, 360)
        l = rng.uniform(0.03, 0.06)
        x = rng.uniform(-case_w/2.0*0.8, case_w/2.0*0.8)
        y = rng.uniform(-case_d/2.0*0.8, case_d/2.0*0.8)
        z = rng.uniform(0.01, case_h - 0.01)
        strip = box(f"tape_random_{i}", (l, 0.004, 0.0015), (x, y, z), (0, 0, ang), mat="yellow_tape")
        smooth(strip)

    # --- 9. Rivets / Bolts (Details) ---
    rivet_r = 0.0035; rivet_d = 0.005
    # Corners of case (8 corners)
    corners = [
        (-case_w/2.0, -case_d/2.0, case_h), (case_w/2.0, -case_d/2.0, case_h),
        (case_w/2.0, case_d/2.0, case_h), (-case_w/2.0, case_d/2.0, case_h),
        (-case_w/2.0, -case_d/2.0, 0), (case_w/2.0, -case_d/2.0, 0),
        (case_w/2.0, case_d/2.0, 0), (-case_w/2.0, case_d/2.0, 0),
    ]
    for i, (rx, ry, rz) in enumerate(corners):
        nx = 1 if rx > 0 else -1; ny = 1 if ry > 0 else -1; nz = 1 if rz > case_cz else -1
        if abs(nx) == 1: rot = (0, 90, 0)
        elif abs(ny) == 1: rot = (90, 0, 0)
        else: rot = (0, 0, 0)
        off = 0.003
        riv = cylinder(f"rivet_corner_{i}", rivet_r, rivet_d, (rx + nx*off, ry + ny*off, rz + nz*off), rot, vertices=6, mat="scrap_metal")
        smooth(riv)
    # Side rivets
    for i in range(8):
        side = rng.choice(['+X', '-X', '+Y', '-Y'])
        x, y, z, rot = 0,0,0,(0,0,0)
        if side == '+X': x = case_w/2.0 + 0.003; rot = (0, 90, 0)
        elif side == '-X': x = -case_w/2.0 - 0.003; rot = (0, 90, 0)
        elif side == '+Y': y = case_d/2.0 + 0.003; rot = (90, 0, 0)
        else: y = -case_d/2.0 - 0.003; rot = (90, 0, 0)
        z = rng.uniform(0.02, case_h - 0.02)
        x += rng.uniform(-0.03, 0.03); y += rng.uniform(-0.02, 0.02)
        riv = cylinder(f"rivet_side_{i}", rivet_r, rivet_d, (x, y, z), rot, vertices=6, mat="scrap_metal")
        smooth(riv)

    # --- 10. Probe Wire ---
    wire = cylinder("probe_wire", 0.0015, 0.06, 
                    (br_loc[0] + 0.02, br_loc[1] - 0.01, br_loc[2] + br_h/2.0), 
                    (0, 90, 0), vertices=5, mat="scrap_metal")
    smooth(wire)