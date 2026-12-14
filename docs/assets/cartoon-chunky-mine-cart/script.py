def build():
    import math
    import random
    rand = random.Random(1)

    # --- Dimensions ---
    L = 1.2       # Total Length
    W = 0.6       # Total Width
    H = 0.5       # Total Height
    
    # Wheels
    wheel_r = 0.175      # Diameter 0.35
    wheel_w = 0.10       # Tire width
    hub_r = 0.07
    hub_w = 0.11
    axle_r = 0.04
    
    # Chassis (Undercarriage)
    chassis_t = 0.08     # Thickness
    chassis_w = 0.55     # Width (inner wheel pos)
    chassis_l = 1.0      # Length (between axles)
    chassis_z = wheel_r + axle_r + chassis_t / 2  # 0.175 + 0.04 + 0.04 = 0.255
    
    # Bed (Ladewanne) - Trapezoidal Prism
    bed_bottom_z = chassis_z + chassis_t / 2      # 0.295
    bed_top_z = H                                 # 0.5
    bed_h = bed_top_z - bed_bottom_z              # 0.205
    bed_x_half = 0.45                             # Constant length 0.9
    bed_y_bottom_half = 0.175                     # Bottom width 0.35
    bed_y_top_half = 0.25                         # Top width 0.5
    plank_levels = 5
    plank_thick = 0.025
    plank_wide = 0.03
    
    # Rim & Posts
    rim_t = 0.05
    post_w = 0.05
    post_h = bed_h
    
    # --- Materials ---
    # wood: #A67C52, metal: #A8A8A8, paint: #C04030

    # --- Chassis (Flat Box, Red) ---
    chassis = box("chassis", (chassis_l, chassis_w, chassis_t), (0, 0, chassis_z), mat="paint")
    bevel(chassis, 0.02)
    smooth(chassis)

    # --- Axles & Wheels (At corners of chassis) ---
    axle_x_pos = [-chassis_l/2, chassis_l/2]  # -0.5, 0.5
    wheel_y_pos = [-chassis_w/2, chassis_w/2] # -0.275, 0.275
    wheel_z = wheel_r                         # 0.175

    for i, ax in enumerate(axle_x_pos):
        # Axle cylinder along Y
        axle = cylinder(f"axle_{i}", axle_r, chassis_w, (ax, 0, wheel_z), (0, 90, 0), vertices=8, mat="metal")
        smooth(axle)
        for j, wy in enumerate(wheel_y_pos):
            # Tire (Black/Dark Metal)
            tire = cylinder(f"tire_{i}_{j}", wheel_r, wheel_w, (ax, wy, wheel_z), (0, 90, 0), vertices=16, mat="metal")
            bevel(tire, 0.015)
            smooth(tire)
            # Hub (Silver Metal)
            hub = cylinder(f"hub_{i}_{j}", hub_r, hub_w, (ax, wy, wheel_z), (0, 90, 0), vertices=12, mat="metal")
            bevel(hub, 0.01)
            smooth(hub)
            # Bolts on Hub (4 per hub)
            for b in range(4):
                ang = math.radians(b * 90 + rand.uniform(-5, 5))
                # Bolt on outer face of hub (X direction)
                face_sign = 1 if j == 0 else -1 # Left wheel (y<0) faces -X? No, hub faces +/-X. 
                # Hub center at ax. Faces at ax +/- hub_w/2.
                bolt_x = ax + face_sign * (hub_w/2 + 0.01)
                bolt_y = wy + hub_r * 0.7 * math.sin(ang)
                bolt_z = wheel_z + hub_r * 0.7 * math.cos(ang)
                bolt = cylinder(f"bolt_{i}_{j}_{b}", 0.012, 0.025, (bolt_x, bolt_y, bolt_z), (0, 0, 90), vertices=6, mat="metal")
                smooth(bolt)

    # --- Side Rails (On Chassis, Red) ---
    rail_len = chassis_l * 0.9
    rail_y = chassis_w / 2 + 0.02
    rail_z = chassis_z + chassis_t/2 + 0.05
    rail_h = 0.10
    rail_t = 0.03
    for side, sy in enumerate((-1, 1)):
        rail = box(f"rail_{side}", (rail_len, rail_t, rail_h), (0, sy*rail_y, rail_z), mat="paint")
        bevel(rail, 0.01)
        smooth(rail)

    # --- Bed Floor (Wood) ---
    floor = box("bed_floor", (2*bed_x_half, 2*bed_y_bottom_half, 0.04), (0, 0, bed_bottom_z + 0.02), mat="wood")
    bevel(floor, 0.005)
    smooth(floor)

    # --- Horizontal Planks on Sides (Wood) ---
    for lv in range(plank_levels):
        f = (lv + 0.5) / plank_levels
        z = bed_bottom_z + f * bed_h
        # Interpolate Y half-width
        y_half = bed_y_bottom_half + (bed_y_top_half - bed_y_bottom_half) * f
        
        # Front Face (Normal +Y) - Plank spans X
        plank = box(f"plank_f_{lv}", (2*bed_x_half, plank_wide, plank_thick), (0, y_half + plank_wide/2, z), mat="wood")
        bevel(plank, 0.003)
        # Back Face (Normal -Y)
        plank = box(f"plank_b_{lv}", (2*bed_x_half, plank_wide, plank_thick), (0, -y_half - plank_wide/2, z), mat="wood")
        bevel(plank, 0.003)
        # Left Face (Normal -X) - Plank spans Y
        plank = box(f"plank_l_{lv}", (plank_wide, 2*y_half, plank_thick), (-bed_x_half - plank_wide/2, 0, z), mat="wood")
        bevel(plank, 0.003)
        # Right Face (Normal +X)
        plank = box(f"plank_r_{lv}", (plank_wide, 2*y_half, plank_thick), (bed_x_half + plank_wide/2, 0, z), mat="wood")
        bevel(plank, 0.003)

    # --- Corner Posts (Red, Vertical at Top Corners) ---
    post_z = bed_bottom_z + post_h / 2
    corners = [(-bed_x_half, -bed_y_top_half), (bed_x_half, -bed_y_top_half), 
               (-bed_x_half, bed_y_top_half), (bed_x_half, bed_y_top_half)]
    for i, (cx, cy) in enumerate(corners):
        post = box(f"post_{i}", (post_w, post_w, post_h), (cx, cy, post_z), mat="paint")
        bevel(post, 0.01)
        smooth(post)

    # --- Top Rim (Red, Flat Box Frame) ---
    rim_z = bed_top_z - rim_t / 2
    # Front/Back (along X)
    box("rim_front", (2*bed_x_half, rim_t, rim_t), (0, bed_y_top_half + rim_t/2, rim_z), mat="paint")
    box("rim_back", (2*bed_x_half, rim_t, rim_t), (0, -bed_y_top_half - rim_t/2, rim_z), mat="paint")
    # Left/Right (along Y) - overlap corners
    box("rim_left", (rim_t, 2*bed_y_top_half + rim_t, rim_t), (-bed_x_half - rim_t/2, 0, rim_z), mat="paint")
    box("rim_right", (rim_t, 2*bed_y_top_half + rim_t, rim_t), (bed_x_half + rim_t/2, 0, rim_z), mat="paint")
    for n in ["rim_front", "rim_back", "rim_left", "rim_right"]:
        bevel(bpy.data.objects[n], 0.01)
        smooth(bpy.data.objects[n])

    # --- Coupling Hook (Torus, Metal) ---
    hook = torus("hook", 0.07, 0.012, (L/2 + 0.05, 0, chassis_z), (90, 0, 0), major_seg=12, minor_seg=4, mat="metal")
    smooth(hook)

    # --- Brake Lever (Metal) + Knob (Wood) ---
    brake_x = -chassis_l/2 - 0.05
    brake_y = -chassis_w/2 - 0.05
    brake_z = chassis_z + 0.1
    brake = cylinder("brake", 0.012, 0.18, (brake_x, brake_y, brake_z), (0, -20, 0), vertices=6, mat="metal")
    smooth(brake)
    knob_x = brake_x + 0.18 * math.sin(math.radians(20))
    knob_z = brake_z + 0.18 * math.cos(math.radians(20))
    knob = sphere("brake_knob", 0.02, (knob_x, brake_y, knob_z), segments=6, rings=4, mat="wood")
    smooth(knob)

    # --- Reinforcement Plates (Metal) on Chassis Corners ---
    plate_pos = [
        (-chassis_l/2 + 0.1, -chassis_w/2), (chassis_l/2 - 0.1, -chassis_w/2),
        (-chassis_l/2 + 0.1, chassis_w/2),  (chassis_l/2 - 0.1, chassis_w/2)
    ]
    for i, (px, py) in enumerate(plate_pos):
        plate = box(f"plate_{i}", (0.12, 0.02, 0.1), (px, py, chassis_z), mat="metal")
        bevel(plate, 0.01)
        smooth(plate)