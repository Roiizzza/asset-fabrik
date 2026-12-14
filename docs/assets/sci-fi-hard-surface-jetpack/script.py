def build():
    import math
    import random

    # Materials
    MAT_TITANIUM = "titanium_alloy"
    MAT_POLYMER = "dark_polymer"
    MAT_COPPER = "copper_accent"

    rng = random.Random(1)

    # Dimensions
    WIDTH = 0.45
    DEPTH = 0.25
    HEIGHT = 0.55

    TANK_R = 0.11
    TANK_H = 0.35
    TANK_CENTER_Z = 0.225
    TANK_X_OFFSET = 0.11

    FRAME_W = 0.45
    FRAME_D = 0.25
    FRAME_H = 0.05
    TOP_FRAME_Z = 0.425
    BOT_FRAME_Z = 0.075

    NOZZLE_DEPTH = 0.15
    NOZZLE_R1 = 0.11
    NOZZLE_R2 = 0.04
    NOZZLE_ANGLE_X = -60
    NOZZLE_ANGLE_Z = 20

    THRUSTER_R = 0.02
    THRUSTER_D = 0.05

    CTRL_SIZE = (0.15, 0.1, 0.1)
    CTRL_LOC = (0, -0.05, 0.48)

    STRAP_W = 0.08
    STRAP_D = 0.01
    STRAP_H = 0.04

    VENT_R = 0.05
    VENT_D = 0.01

    RIVET_R = 0.005

    # --- Main Fuel Tanks (Two Cylinders) ---
    tank_l = cylinder("tank_L", TANK_R, TANK_H, (-TANK_X_OFFSET, 0, TANK_CENTER_Z), (0, 0, 0), vertices=16, mat=MAT_TITANIUM)
    tank_r = cylinder("tank_R", TANK_R, TANK_H, (TANK_X_OFFSET, 0, TANK_CENTER_Z), (0, 0, 0), vertices=16, mat=MAT_TITANIUM)
    bevel(tank_l, 0.015)
    bevel(tank_r, 0.015)
    smooth(tank_l)
    smooth(tank_r)

    # --- Connecting Frames (Top & Bottom) ---
    frame_top = box("frame_top", (FRAME_W, FRAME_D, FRAME_H), (0, 0, TOP_FRAME_Z), (0, 0, 0), mat=MAT_TITANIUM)
    frame_bot = box("frame_bot", (FRAME_W, FRAME_D, FRAME_H), (0, 0, BOT_FRAME_Z), (0, 0, 0), mat=MAT_TITANIUM)
    bevel(frame_top, 0.01)
    bevel(frame_bot, 0.01)
    smooth(frame_top)
    smooth(frame_bot)

    # --- Main Nozzles (Truncated Cones, Angled Down/Out) ---
    # Left Nozzle (X negative, points Left/Down/Back)
    nz_l_x = -TANK_X_OFFSET
    nz_l_y = NOZZLE_DEPTH / 2 * math.sin(math.radians(60))
    nz_l_z = BOT_FRAME_Z - FRAME_H/2 - NOZZLE_DEPTH / 2 * math.cos(math.radians(60))
    nozzle_l = cone("nozzle_L", NOZZLE_R1, NOZZLE_R2, NOZZLE_DEPTH, (nz_l_x, nz_l_y, nz_l_z), (NOZZLE_ANGLE_X, 0, NOZZLE_ANGLE_Z), vertices=16, mat=MAT_POLYMER)
    
    # Right Nozzle (X positive, points Right/Down/Back)
    nz_r_x = TANK_X_OFFSET
    nz_r_y = nz_l_y
    nz_r_z = nz_l_z
    nozzle_r = cone("nozzle_R", NOZZLE_R1, NOZZLE_R2, NOZZLE_DEPTH, (nz_r_x, nz_r_y, nz_r_z), (NOZZLE_ANGLE_X, 0, -NOZZLE_ANGLE_Z), vertices=16, mat=MAT_POLYMER)
    
    bevel(nozzle_l, 0.01)
    bevel(nozzle_r, 0.01)
    smooth(nozzle_l)
    smooth(nozzle_r)

    # Nozzle Tips (Copper Accent Rings)
    tip_r = 0.045
    tip_d = 0.01
    # Tip location at nozzle end (radius2)
    # Nozzle local Z points along cone axis. Tip center = Loc + Dir * (Depth/2)
    # Dir from Rot (X=-60, Z=+/-20). Z-axis rotated.
    # Approximate: Tip is further down/back.
    tip_offset_z = -NOZZLE_DEPTH/2 * math.cos(math.radians(60))
    tip_offset_y = NOZZLE_DEPTH/2 * math.sin(math.radians(60))
    tip_l = cylinder("nozzle_tip_L", tip_r, tip_d, (nz_l_x, nz_l_y + tip_offset_y, nz_l_z + tip_offset_z), (NOZZLE_ANGLE_X, 0, NOZZLE_ANGLE_Z), vertices=12, mat=MAT_COPPER)
    tip_r_obj = cylinder("nozzle_tip_R", tip_r, tip_d, (nz_r_x, nz_r_y + tip_offset_y, nz_r_z + tip_offset_z), (NOZZLE_ANGLE_X, 0, -NOZZLE_ANGLE_Z), vertices=12, mat=MAT_COPPER)
    smooth(tip_l)
    smooth(tip_r_obj)

    # --- Side Maneuvering Thrusters (4x Short Cylinders on Tank Sides) ---
    # Positions: Outer sides of tanks (X = +/- (TANK_X_OFFSET + TANK_R)), Y = +/- 0.08 (Front/Back), Z = TANK_CENTER_Z
    thruster_positions = [
        (-TANK_X_OFFSET - TANK_R,  0.08, TANK_CENTER_Z, 90),   # Left, Front, points Left (-X) -> Rot Y=90
        (-TANK_X_OFFSET - TANK_R, -0.08, TANK_CENTER_Z, 90),   # Left, Back
        ( TANK_X_OFFSET + TANK_R,  0.08, TANK_CENTER_Z, -90),  # Right, Front, points Right (+X) -> Rot Y=-90
        ( TANK_X_OFFSET + TANK_R, -0.08, TANK_CENTER_Z, -90),  # Right, Back
    ]
    for i, (x, y, z, ry) in enumerate(thruster_positions):
        thr = cylinder(f"thruster_{i}", THRUSTER_R, THRUSTER_D, (x, y, z), (0, ry, 0), vertices=8, mat=MAT_POLYMER)
        bevel(thr, 0.005)
        smooth(thr)
        # Copper tip
        tip = cylinder(f"thruster_tip_{i}", THRUSTER_R * 0.8, 0.005, (x, y, z), (0, ry, 0), vertices=8, mat=MAT_COPPER)
        smooth(tip)

    # --- Central Control Unit (Top Center/Rear) ---
    ctrl = box("ctrl_unit", CTRL_SIZE, CTRL_LOC, (0, 0, 0), mat=MAT_TITANIUM)
    bevel(ctrl, 0.01)
    smooth(ctrl)
    # Control Panel Face (Front -Y side) - Inset Box
    panel_d = 0.01
    panel_size = (0.12, panel_d, 0.07)
    panel_loc = (0, CTRL_LOC[1] - CTRL_SIZE[1]/2 - panel_d/2, CTRL_LOC[2])
    panel = box("ctrl_panel", panel_size, panel_loc, (0, 0, 0), mat=MAT_POLYMER)
    bevel(panel, 0.005)
    # Gauges on Panel (3 small cylinders)
    for j in range(3):
        gx = -0.04 + j * 0.04
        gz = CTRL_LOC[2] + 0.01
        gy = panel_loc[1] - panel_d/2 - 0.005
        gauge = cylinder(f"gauge_{j}", 0.012, 0.015, (gx, gy, gz), (90, 0, 0), vertices=8, mat=MAT_COPPER)
        smooth(gauge)
    # Switches (Small boxes)
    for j in range(2):
        sx = -0.05 + j * 0.1
        sz = CTRL_LOC[2] - 0.02
        sw = box(f"switch_{j}", (0.015, 0.01, 0.02), (sx, panel_loc[1] - 0.005, sz), (0, 0, 0), mat=MAT_COPPER)
        bevel(sw, 0.002)

    # Antenna on top of Control Unit
    ant_base = cylinder("ant_base", 0.008, 0.02, (0, CTRL_LOC[1], CTRL_LOC[2] + CTRL_SIZE[2]/2 + 0.01), (0, 0, 0), vertices=6, mat=MAT_TITANIUM)
    ant_tip = cone("ant_tip", 0.008, 0.0, 0.06, (0, CTRL_LOC[1], CTRL_LOC[2] + CTRL_SIZE[2]/2 + 0.035), (0, 0, 0), vertices=6, mat=MAT_COPPER)
    smooth(ant_base)
    smooth(ant_tip)

    # --- Strap Mounts (Rear of Bottom Frame) ---
    strap_y = -FRAME_D/2 - STRAP_D/2
    for side, sx in [("L", -0.12), ("R", 0.12)]:
        mount = box(f"strap_mount_{side}", (STRAP_W, STRAP_D, STRAP_H), (sx, strap_y, BOT_FRAME_Z), (0, 0, 0), mat=MAT_TITANIUM)
        bevel(mount, 0.005)
        # Rivets on mounts
        for k in range(4):
            rx = sx + (k % 2 - 0.5) * 0.04
            rz = BOT_FRAME_Z + (k // 2 - 0.5) * 0.02
            rv = sphere(f"strap_rivet_{side}_{k}", RIVET_R, (rx, strap_y - STRAP_D/2 - RIVET_R, rz), (0,0,0), segments=6, rings=4, mat=MAT_COPPER)
            smooth(rv)

    # --- Intake Vents (Front of Tanks) ---
    vent_y = TANK_R + VENT_D/2 # Front face of tank cylinder approx at Y=R
    for side, sx in [("L", -TANK_X_OFFSET), ("R", TANK_X_OFFSET)]:
        # Flattened cylinder (Scale Y)
        vent = cylinder(f"vent_{side}", VENT_R, VENT_D, (sx, vent_y, TANK_CENTER_Z), (90, 0, 0), vertices=12, mat=MAT_POLYMER)
        # Scale Y to flatten (helper doesn't support scale directly on cylinder, use sphere with scale or prism)
        # Use sphere with scale for flattened disc
        vent = sphere(f"vent_{side}", VENT_R, (sx, vent_y, TANK_CENTER_Z), (90, 0, 0), segments=12, rings=4, scale=(1, 0.2, 1), mat=MAT_POLYMER)
        smooth(vent)
        # Vent Grill Lines (thin boxes)
        for k in range(3):
            gx = sx + (k - 1) * 0.025
            gz = TANK_CENTER_Z
            grill = box(f"vent_grill_{side}_{k}", (0.002, 0.005, 0.06), (gx, vent_y + 0.003, gz), (0, 0, 0), mat=MAT_COPPER)

    # --- Rivets / Bolts (Seams: Tank/Frame, Tank/Nozzle Base, Frame Corners) ---
    rivet_locations = []
    # Tank Top/Bottom Rims (8 per tank)
    for tx in [-TANK_X_OFFSET, TANK_X_OFFSET]:
        for angle_deg in range(0, 360, 45):
            rad = math.radians(angle_deg)
            rx = tx + TANK_R * math.cos(rad)
            ry = TANK_R * math.sin(rad)
            # Top Rim
            rivet_locations.append((rx, ry, TANK_CENTER_Z + TANK_H/2))
            # Bottom Rim
            rivet_locations.append((rx, ry, TANK_CENTER_Z - TANK_H/2))
    # Frame Corners (4 top, 4 bottom)
    for fz in [TOP_FRAME_Z, BOT_FRAME_Z]:
        for fx in [-FRAME_W/2, FRAME_W/2]:
            for fy in [-FRAME_D/2, FRAME_D/2]:
                rivet_locations.append((fx, fy, fz))
    # Nozzle Base (4 per nozzle)
    for nx in [nz_l_x, nz_r_x]:
        for angle_deg in range(0, 360, 90):
            rad = math.radians(angle_deg)
            rx = nx + NOZZLE_R1 * math.cos(rad)
            ry = nz_l_y + NOZZLE_R1 * math.sin(rad) # Approx base center Y
            rz = nz_l_z # Approx base center Z
            rivet_locations.append((rx, ry, rz))

    for i, (rx, ry, rz) in enumerate(rivet_locations):
        # Add slight variation
        rx += rng.uniform(-0.002, 0.002)
        ry += rng.uniform(-0.002, 0.002)
        rz += rng.uniform(-0.002, 0.002)
        mat = MAT_COPPER if i % 3 == 0 else MAT_TITANIUM
        rivet = sphere(f"rivet_{i}", RIVET_R, (rx, ry, rz), (0,0,0), segments=6, rings=4, mat=mat)
        smooth(rivet)

    # --- Handles / Grips (Side of Tanks) ---
    # Left Side Handle (Vertical Box with rounded edges)
    handle_l = box("handle_L", (0.015, 0.04, 0.18), (-TANK_X_OFFSET - TANK_R - 0.01, 0, TANK_CENTER_Z), (0, 0, 0), mat=MAT_POLYMER)
    bevel(handle_l, 0.005)
    smooth(handle_l)
    # Right Side Handle
    handle_r = box("handle_R", (0.015, 0.04, 0.18), (TANK_X_OFFSET + TANK_R + 0.01, 0, TANK_CENTER_Z), (0, 0, 0), mat=MAT_POLYMER)
    bevel(handle_r, 0.005)
    smooth(handle_r)

    # --- Panel Lines (Simulated via Bevel on main boxes, already done) ---
    # Additional detail: Thin copper strips on frame edges
    strip_t = 0.002
    strip_w = 0.008
    # Top Frame Edges
    for fx in [-FRAME_W/2, FRAME_W/2]:
        strip = box(f"strip_top_x_{fx}", (strip_t, FRAME_D, strip_w), (fx, 0, TOP_FRAME_Z + FRAME_H/2 - strip_w/2), (0,0,0), mat=MAT_COPPER)
    for fy in [-FRAME_D/2, FRAME_D/2]:
        strip = box(f"strip_top_y_{fy}", (FRAME_W, strip_t, strip_w), (0, fy, TOP_FRAME_Z + FRAME_H/2 - strip_w/2), (0,0,0), mat=MAT_COPPER)
    # Bottom Frame Edges
    for fx in [-FRAME_W/2, FRAME_W/2]:
        strip = box(f"strip_bot_x_{fx}", (strip_t, FRAME_D, strip_w), (fx, 0, BOT_FRAME_Z - FRAME_H/2 + strip_w/2), (0,0,0), mat=MAT_COPPER)
    for fy in [-FRAME_D/2, FRAME_D/2]:
        strip = box(f"strip_bot_y_{fy}", (FRAME_W, strip_t, strip_w), (0, fy, BOT_FRAME_Z - FRAME_H/2 + strip_w/2), (0,0,0), mat=MAT_COPPER)

    # --- Rear Details (Back of Control Unit / Frame) ---
    # Heat Sink Fins on back of Control Unit
    fin_h = 0.06
    fin_d = 0.005
    fin_w = 0.12
    for k in range(4):
        fy = CTRL_LOC[1] - CTRL_SIZE[1]/2 - fin_d/2 - k * 0.002
        fz = CTRL_LOC[2] - CTRL_SIZE[2]/2 + 0.02 + k * 0.015
        fin = box(f"heatsink_fin_{k}", (fin_w, fin_d, fin_h), (0, fy, fz), (0, 0, 0), mat=MAT_COPPER)
        bevel(fin, 0.002)