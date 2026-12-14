import math
import random

def build():
    MAT_METAL = "titanium_alloy"
    MAT_LENS = "lens_glass"
    MAT_EMISSIVE = "emissive_accent"
    
    # Dimensions target: 0.35w x 0.4d x 1.1h (x=width, y=depth, z=height)
    WALL_Y = -0.2
    
    # --- Parameters ---
    PLATE_W = 0.30
    PLATE_H = 0.12
    PLATE_THICK = 0.04
    
    ARM_RAD = 0.04
    ARM_LEN = 0.12
    
    LOWER_H = 0.35
    LOWER_RAD = 0.13
    
    GIMBAL_RAD = 0.09
    GIMBAL_THICK = 0.015
    
    UPPER_H = 0.55
    UPPER_RAD_BOT = 0.14
    UPPER_RAD_TOP = 0.09
    
    LENS_RAD = 0.075      # diameter 0.15 m
    LENS_DEPTH = 0.05     # protruding depth
    
    FIN_COUNT = 5
    FIN_RAD = UPPER_RAD_TOP + 0.008
    FIN_THICK = 0.01      # minor radius -> total height 0.02 m
    FIN_GAP = 0.006
    
    VENT_W = 0.10
    VENT_H = 0.05
    VENT_THICK = 0.02
    
    SIDE_PLATE_THICK = 0.02
    SIDE_PLATE_W = 0.22   # along Y
    SIDE_PLATE_H = 0.45   # along Z
    
    BOLT_RAD = 0.006
    BOLT_H = 0.01
    
    LIGHT_RAD = 0.006
    
    objs = []
    
    # --- 1. Wall Mount Plate ---
    plate_z = PLATE_H / 2
    plate_y = WALL_Y - PLATE_THICK / 2
    plate = box("mount_plate", (PLATE_W, PLATE_THICK, PLATE_H), (0, plate_y, plate_z), mat=MAT_METAL)
    bevel(plate, 0.005)
    smooth(plate)
    objs.append(plate)
    
    # Mount bolts (4 corners)
    for bx in (-PLATE_W/2 + 0.02, PLATE_W/2 - 0.02):
        for bz in (PLATE_H/4, 3*PLATE_H/4):
            bolt = cylinder(f"bolt_mount_{bx}_{bz}", BOLT_RAD, BOLT_H, (bx, WALL_Y - PLATE_THICK, bz), (0, 90, 0), vertices=8, mat=MAT_METAL)
            smooth(bolt)
            objs.append(bolt)
    
    # --- 2. Base Arm ---
    arm_y = WALL_Y + ARM_LEN / 2
    arm_z = plate_z
    arm = cylinder("base_arm", ARM_RAD, ARM_LEN, (0, arm_y, arm_z), (90, 0, 0), vertices=12, mat=MAT_METAL)
    bevel(arm, 0.005)
    smooth(arm)
    objs.append(arm)
    
    # --- 3. Lower Body (Hexagonal Prism) ---
    lower_y = WALL_Y + ARM_LEN + 0.02
    lower_z = LOWER_H / 2 + 0.13
    hex_pts = [(LOWER_RAD * math.cos(math.radians(a)), LOWER_RAD * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    lower = prism("lower_body", hex_pts, LOWER_H, (0, lower_y, lower_z), (0, 0, 0), mat=MAT_METAL)
    bevel(lower, 0.01)
    smooth(lower)
    objs.append(lower)
    
    # Lower body bolts (6 around)
    for i in range(6):
        a = math.radians(i * 60)
        bx = 0.11 * math.cos(a)
        by = lower_y + 0.11 * math.sin(a)
        bz = lower_z
        bolt = cylinder(f"bolt_lower_{i}", BOLT_RAD, BOLT_H, (bx, by, bz), (0, 0, math.degrees(a)), vertices=6, mat=MAT_METAL)
        smooth(bolt)
        objs.append(bolt)
    
    # --- 4. Gimbal Joint ---
    gimbal_y = lower_y
    gimbal_z = lower_z + LOWER_H / 2 + 0.08
    gim1 = torus("gimbal_ring_pitch", GIMBAL_RAD, GIMBAL_THICK, (0, gimbal_y, gimbal_z), (0, 0, 0), major_seg=12, minor_seg=4, mat=MAT_METAL)
    gim2 = torus("gimbal_ring_yaw", GIMBAL_RAD, GIMBAL_THICK, (0, gimbal_y, gimbal_z), (90, 0, 0), major_seg=12, minor_seg=4, mat=MAT_METAL)
    gim3 = torus("gimbal_ring_roll", GIMBAL_RAD * 0.6, 0.01, (0, gimbal_y, gimbal_z), (0, 90, 0), major_seg=10, minor_seg=4, mat=MAT_METAL)
    for g in (gim1, gim2, gim3):
        smooth(g)
        bevel(g, 0.003)
        objs.append(g)
    
    gim_center = sphere("gimbal_center", 0.022, (0, gimbal_y, gimbal_z), segments=10, rings=6, mat=MAT_METAL)
    smooth(gim_center)
    objs.append(gim_center)
    
    # --- 5. Upper Body (Tapered Cone) ---
    upper_y = gimbal_y
    upper_z = gimbal_z + GIMBAL_THICK + UPPER_H / 2
    upper = cone("upper_body", UPPER_RAD_BOT, UPPER_RAD_TOP, UPPER_H, (0, upper_y, upper_z), (0, 0, 0), vertices=16, mat=MAT_METAL)
    bevel(upper, 0.01)
    smooth(upper)
    objs.append(upper)
    
    # Upper body panel bands
    for i in range(3):
        t = (i + 1) / 4.0
        bz = upper_z - UPPER_H / 2 + UPPER_H * t
        br = UPPER_RAD_BOT + (UPPER_RAD_TOP - UPPER_RAD_BOT) * t
        band = torus(f"upper_band_{i}", br + 0.002, 0.004, (0, upper_y, bz), (0, 0, 0), major_seg=16, minor_seg=4, mat=MAT_METAL)
        smooth(band)
        objs.append(band)
    
    # --- 6. Front Lens (Large, Protruding) ---
    lens_y = upper_y + UPPER_RAD_BOT + 0.008
    lens_z = upper_z
    lens = cylinder("lens", LENS_RAD, LENS_DEPTH, (0, lens_y, lens_z), (90, 0, 0), vertices=24, mat=MAT_LENS)
    smooth(lens)
    objs.append(lens)
    
    # Lens bezel ring
    bezel = cylinder("lens_bezel", LENS_RAD + 0.012, 0.012, (0, lens_y - 0.002, lens_z), (90, 0, 0), vertices=24, mat=MAT_METAL)
    smooth(bezel)
    objs.append(bezel)
    
    # Lens retainer ring (outer)
    retainer = torus("lens_retainer", LENS_RAD + 0.022, 0.008, (0, lens_y, lens_z), (90, 0, 0), major_seg=16, minor_seg=5, mat=MAT_METAL)
    smooth(retainer)
    objs.append(retainer)
    
    # Cyan accent ring around lens
    accent_ring = torus("lens_accent_ring", LENS_RAD + 0.006, 0.0025, (0, lens_y + LENS_DEPTH / 2, lens_z), (90, 0, 0), major_seg=16, minor_seg=4, mat=MAT_EMISSIVE)
    smooth(accent_ring)
    objs.append(accent_ring)
    
    # --- 7. Cooling Fins on TOP of Upper Body ---
    top_z = upper_z + UPPER_H / 2
    for i in range(FIN_COUNT):
        fz = top_z + i * (FIN_THICK * 2 + FIN_GAP)
        fin = torus(f"cooling_fin_top_{i}", FIN_RAD, FIN_THICK, (0, upper_y, fz), (0, 0, 0), major_seg=16, minor_seg=4, mat=MAT_METAL)
        smooth(fin)
        objs.append(fin)
    
    # --- 8. Side Plate Left (Vertical Grooves & Screws) ---
    plate_x = -0.155
    side_y = upper_y
    side_z = upper_z
    side_plate = box("side_plate_left", (SIDE_PLATE_THICK, SIDE_PLATE_W, SIDE_PLATE_H), (plate_x, side_y, side_z), mat=MAT_METAL)
    bevel(side_plate, 0.005)
    smooth(side_plate)
    objs.append(side_plate)
    
    # Vertical grooves on plate face
    for i in range(3):
        gx = plate_x + SIDE_PLATE_THICK / 2 + 0.001
        gy = side_y + (i - 1) * 0.075
        gz = side_z
        groove = box(f"groove_{i}", (0.002, 0.06, SIDE_PLATE_H * 0.75), (gx, gy, gz), mat=MAT_METAL)
        smooth(groove)
        objs.append(groove)
    
    # Engraving detail on left plate
    engrave = box("side_engraving", (0.001, 0.05, 0.035), (plate_x + SIDE_PLATE_THICK / 2 + 0.0005, side_y, side_z + 0.08), mat=MAT_METAL)
    smooth(engrave)
    objs.append(engrave)
    
    # Side plate screws (4 corners)
    for sx_mult, sz_mult in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        sx = plate_x + SIDE_PLATE_THICK / 2 + 0.002
        sy = side_y + sx_mult * 0.085
        sz = side_z + sz_mult * (SIDE_PLATE_H / 2 - 0.03)
        bolt = cylinder(f"bolt_side_{sx_mult}_{sz_mult}", BOLT_RAD, BOLT_H, (sx, sy, sz), (0, 90, 0), vertices=6, mat=MAT_METAL)
        smooth(bolt)
        objs.append(bolt)
    
    # --- 9. Vent Slot (Right Side of Upper Body) ---
    vent_x = 0.155
    vent_y = upper_y
    vent_z = upper_z
    vent_frame = box("vent_frame", (VENT_THICK, VENT_W + 0.02, VENT_H + 0.02), (vent_x, vent_y, vent_z), mat=MAT_METAL)
    bevel(vent_frame, 0.003)
    smooth(vent_frame)
    objs.append(vent_frame)
    
    # Grill bars: horizontal (along Y)
    for i in range(4):
        bz = vent_z - VENT_H / 2 + 0.01 + i * (VENT_H - 0.02) / 3
        bar = box(f"vent_bar_h_{i}", (0.004, VENT_W, 0.006), (vent_x + 0.008, vent_y, bz), mat=MAT_METAL)
        smooth(bar)
        objs.append(bar)
    # Grill bars: vertical (along Z)
    for i in range(2):
        by = vent_y - VENT_W / 2 + 0.01 + i * (VENT_W - 0.02)
        bar = box(f"vent_bar_v_{i}", (0.004, 0.006, VENT_H), (vent_x + 0.008, by, vent_z), mat=MAT_METAL)
        smooth(bar)
        objs.append(bar)
    
    # --- 10. Cable Conduit ---
    conduit_y_start = plate_y
    conduit_z_start = plate_z
    conduit_y_end = lower_y
    conduit_z_end = lower_z - LOWER_H / 2 + 0.05
    CONDUIT_SEGS = 4
    for i in range(CONDUIT_SEGS):
        t = (i + 0.5) / CONDUIT_SEGS
        cy = conduit_y_start + (conduit_y_end - conduit_y_start) * t
        cz = conduit_z_start + (conduit_z_end - conduit_z_start) * t
        seg = torus(f"conduit_seg_{i}", 0.02, 0.006, (0, cy, cz), (45, 0, 0), major_seg=8, minor_seg=5, mat=MAT_METAL)
        smooth(seg)
        objs.append(seg)
    
    # --- 11. Status Lights (Emissive Cyan) ---
    light_positions = [
        (0, lens_y + 0.005, lens_z + 0.07),          # Top of lens
        (UPPER_RAD_BOT * 0.75, upper_y, upper_z + 0.12), # Right side
        (-UPPER_RAD_BOT * 0.75, upper_y, upper_z + 0.12), # Left side
        (0, upper_y - UPPER_RAD_BOT - 0.01, upper_z - 0.18) # Rear lower
    ]
    for i, (lx, ly, lz) in enumerate(light_positions):
        light = sphere(f"status_light_{i}", LIGHT_RAD, (lx, ly, lz), segments=8, rings=4, mat=MAT_EMISSIVE)
        smooth(light)
        objs.append(light)
    
    # --- 12. Antenna / Sensor Tip ---
    tip_z = upper_z + UPPER_H / 2 + 0.025
    tip = cone("sensor_tip", 0.012, 0.0, 0.04, (0, upper_y, tip_z), (0, 0, 0), vertices=8, mat=MAT_EMISSIVE)
    smooth(tip)
    objs.append(tip)
    tip_base = cylinder("sensor_base", 0.016, 0.01, (0, upper_y, tip_z - 0.01), (0, 0, 0), vertices=8, mat=MAT_METAL)
    smooth(tip_base)
    objs.append(tip_base)
    
    # --- 13. Corner Screws on Upper Body ---
    for i in range(4):
        a = math.radians(45 + i * 90)
        bx = UPPER_RAD_BOT * 0.85 * math.cos(a)
        by = upper_y + UPPER_RAD_BOT * 0.85 * math.sin(a)
        bz = upper_z - UPPER_H / 2 + 0.05
        bolt = cylinder(f"bolt_upper_{i}", BOLT_RAD, BOLT_H, (bx, by, bz), (0, 0, math.degrees(a)), vertices=6, mat=MAT_METAL)
        smooth(bolt)
        objs.append(bolt)
    
    return objs