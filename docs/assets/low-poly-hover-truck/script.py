import random
import math

def build():
    rng = random.Random(1)

    # ------------------------------------------------------------------
    # Materials (from Spec)
    # ------------------------------------------------------------------
    MAT_BODY = "metal_body"
    MAT_GLASS = "glass_cabin"
    MAT_RUBBER = "rubber_pads"

    # ------------------------------------------------------------------
    # Global Dimensions
    # ------------------------------------------------------------------
    L, W, H = 3.0, 1.5, 1.2
    chassis_h = 0.25
    chassis_z = chassis_h / 2.0

    # ------------------------------------------------------------------
    # 1. CHASSIS & UNDERBODY
    # ------------------------------------------------------------------
    chassis = box("chassis", (L, W, chassis_h), (0.0, 0.0, chassis_z), mat=MAT_BODY)
    bevel(chassis, width=0.015, segments=2)
    smooth(chassis)

    underbody = box("underbody", (L - 0.2, W - 0.3, 0.04), (0.0, 0.0, 0.02), mat=MAT_BODY)
    bevel(underbody, width=0.01, segments=1)
    smooth(underbody)

    # ------------------------------------------------------------------
    # 2. CABIN (Tapered Prism via Mesh) & WINDSHIELD
    # Cabin: Bottom 1.2x1.0 at z=chassis_h, Top 0.9x0.9 at z=H. Height ~0.95
    # Position: Front of vehicle. Center x = -L/2 + 1.2/2 = -1.5 + 0.6 = -0.9
    cab_cx, cab_cy = -0.9, 0.0
    cab_bot_z = chassis_h
    cab_top_z = H
    cab_h = cab_top_z - cab_bot_z
    bw, bw_d = 1.2, 1.0  # bottom width, depth
    tw, tw_d = 0.9, 0.9  # top width, depth

    # Cabin Mesh (8 vertices, 12 triangles)
    # Bottom: 0,1,2,3  Top: 4,5,6,7
    # Y: Left(-), Right(+). X: Front(-), Back(+)
    cab_verts = [
        (cab_cx - bw/2, cab_cy - bw_d/2, cab_bot_z), # 0 Front-Left
        (cab_cx - bw/2, cab_cy + bw_d/2, cab_bot_z), # 1 Front-Right
        (cab_cx + bw/2, cab_cy + bw_d/2, cab_bot_z), # 2 Back-Right
        (cab_cx + bw/2, cab_cy - bw_d/2, cab_bot_z), # 3 Back-Left
        (cab_cx - tw/2, cab_cy - tw_d/2, cab_top_z), # 4 Top-Front-Left
        (cab_cx - tw/2, cab_cy + tw_d/2, cab_top_z), # 5 Top-Front-Right
        (cab_cx + tw/2, cab_cy + tw_d/2, cab_top_z), # 6 Top-Back-Right
        (cab_cx + tw/2, cab_cy - tw_d/2, cab_top_z), # 7 Top-Back-Left
    ]
    cab_faces = [
        # Sides (Quads -> 2 Tris each)
        (0, 1, 5), (0, 5, 4), # Front (Windshield area - will be covered by glass, but keep solid backface or skip? Keep solid body behind glass)
        (1, 2, 6), (1, 6, 5), # Right
        (2, 3, 7), (2, 7, 6), # Back
        (3, 0, 4), (3, 4, 7), # Left
        # Top
        (4, 5, 6), (4, 6, 7),
        # Bottom (intersects chassis, skip or keep) -> Skip bottom to save polys
    ]
    # Actually, for low poly, we want the cabin solid. Windshield is separate.
    # The front face (0,1,5,4) is the slanted windshield plane. We should NOT create body geometry there if glass sits on it.
    # But spec says "Kabine quaderförmig, vorn leicht verjüngt. Windschutzscheibe: Trapez, vorn in Kabine".
    # So Cabin body has a front face (vertical or slightly slanted) and glass sits *in* it.
    # Let's make cabin a vertical box front, tapered top. Windshield sits on top front edge.
    # Simpler: Cabin Box (vertical front) + Hood/Nose wedge. But correction says "Kabine leicht verjüngt".
    # Let's stick to the Prism but remove front face, add a vertical front panel for "Dashboard" area? No.
    # Standard Low Poly Truck: Cabin is a box. Windshield is a slanted plane on top front.
    # I will make Cabin a Box (1.2 x 1.0 x 0.95) at (-0.9, 0, chassis_h + 0.475).
    # Then add a Windshield mesh slanted.
    # And a Hood/Nose box at front bottom.

    # --- Revised Cabin Approach: Box + Windshield Mesh ---
    cab_w, cab_d, cab_h = 1.2, 1.0, 0.95
    cab_loc = (cab_cx, cab_cy, chassis_h + cab_h/2.0)
    cabin = box("cabin", (cab_w, cab_d, cab_h), cab_loc, mat=MAT_BODY)
    bevel(cabin, width=0.02, segments=2)
    smooth(cabin)

    # Windshield (Trapezoid Mesh) - Slanted forward from top-front of cabin to front-bottom of cabin
    # Cabin Front Face: x = cab_cx - cab_w/2 = -0.9 - 0.6 = -1.5. Y: -0.5 to 0.5. Z: chassis_h to chassis_h+cab_h (0.25 to 1.2)
    # Windshield Top Edge: y=-0.45 to 0.45, z=1.15 (slightly below roof), x=-1.5
    # Windshield Bottom Edge: y=-0.55 to 0.55, z=0.35 (above hood), x=-1.4 (slightly forward)
    ws_verts = [
        (-1.42, -0.55, 0.35), # Bottom Left
        (-1.42,  0.55, 0.35), # Bottom Right
        (-1.50,  0.45, 1.15), # Top Right
        (-1.50, -0.45, 1.15), # Top Left
    ]
    ws_faces = [(0, 1, 2), (0, 2, 3)]
    windshield = mesh("windshield", ws_verts, ws_faces, (0,0,0), (0,0,0), mat=MAT_GLASS)
    smooth(windshield)

    # Hood / Nose (Front lower part)
    hood = box("hood", (0.5, 1.1, 0.4), (-1.55, 0.0, 0.45), mat=MAT_BODY)
    bevel(hood, width=0.02, segments=2)
    smooth(hood)

    # ------------------------------------------------------------------
    # 3. SIDE WINDOW, DOOR, HANDLE (Right Side)
    # ------------------------------------------------------------------
    # Door on right side (y=+0.5). Cabin center y=0. Door x: -0.9 +/- 0.3. Z: 0.25 to 1.2
    door_x0, door_x1 = -1.1, -0.5
    door_z0, door_z1 = 0.3, 1.1
    door_cx = (door_x0 + door_x1) / 2.0
    door_cz = (door_z0 + door_z1) / 2.0
    door_w = door_x1 - door_x0
    door_h = door_z1 - door_z0

    door = box("door", (door_w, 0.04, door_h), (door_cx, 0.52, door_cz), mat=MAT_BODY)
    bevel(door, width=0.01, segments=1)
    smooth(door)

    door_handle = box("door_handle", (0.08, 0.02, 0.03), (-0.7, 0.54, 0.7), mat=MAT_BODY)
    bevel(door_handle, width=0.004, segments=1)
    smooth(door_handle)

    # Side Window (in door/cabin side)
    win_w, win_h = 0.4, 0.35
    side_window = box("side_window", (0.02, win_w, win_h), (-0.85, 0.51, 0.9), mat=MAT_GLASS)
    bevel(side_window, width=0.005, segments=1)
    smooth(side_window)

    # Left Side Window (no door)
    side_window_l = box("side_window_l", (0.02, win_w, win_h), (-0.85, -0.51, 0.9), mat=MAT_GLASS)
    bevel(side_window_l, width=0.005, segments=1)
    smooth(side_window_l)

    # ------------------------------------------------------------------
    # 4. MIRRORS
    # ------------------------------------------------------------------
    mirror_r = box("mirror_right", (0.08, 0.12, 0.1), (-1.1, 0.62, 1.05), mat=MAT_BODY)
    bevel(mirror_r, width=0.01, segments=1)
    smooth(mirror_r)

    mirror_l = box("mirror_left", (0.08, 0.12, 0.1), (-1.1, -0.62, 1.05), mat=MAT_BODY)
    bevel(mirror_l, width=0.01, segments=1)
    smooth(mirror_l)

    # ------------------------------------------------------------------
    # 5. FRONT GRILL & BUMPER
    # ------------------------------------------------------------------
    # Grill: Horizontal slats on Hood front face (x ~ -1.8)
    for i in range(5):
        z = 0.35 + i * 0.07
        slat = box(f"grill_{i}", (0.03, 0.8, 0.04), (-1.82, 0.0, z), mat=MAT_BODY)
        bevel(slat, width=0.005, segments=1)
        smooth(slat)

    # Bumper Low
    bumper_low = box("bumper_low", (0.25, 1.3, 0.15), (-1.85, 0.0, 0.15), mat=MAT_BODY)
    bevel(bumper_low, width=0.02, segments=2)
    smooth(bumper_low)

    # ------------------------------------------------------------------
    # 6. CARGO BED (Open Box: Floor + 3 Walls (Front, Left, Right) + Tailgate? Spec: Open)
    # "Hinten etwas niedriger als Kabine". Cabin Top ~1.2. Bed walls ~0.5 high. Floor at ~0.3.
    # Bed starts behind cabin. Cabin back at x = -0.9 + 0.6 = -0.3.
    bed_start_x = -0.2
    bed_end_x = 1.45 # Near rear
    bed_len = bed_end_x - bed_start_x
    bed_cx = (bed_start_x + bed_end_x) / 2.0
    bed_w = 1.05
    bed_floor_z = 0.32
    bed_wall_h = 0.45

    bed_floor = box("bed_floor", (bed_len, bed_w, 0.04), (bed_cx, 0.0, bed_floor_z), mat=MAT_BODY)
    bevel(bed_floor, width=0.01, segments=1)
    smooth(bed_floor)

    # Front Wall (Bulkhead)
    bed_front = box("bed_front", (0.04, bed_w, bed_wall_h), (bed_start_x - 0.02, 0.0, bed_floor_z + bed_wall_h/2), mat=MAT_BODY)
    bevel(bed_front, width=0.01, segments=1)
    smooth(bed_front)

    # Side Walls
    bed_left = box("bed_left", (bed_len, 0.04, bed_wall_h), (bed_cx, -bed_w/2 - 0.02, bed_floor_z + bed_wall_h/2), mat=MAT_BODY)
    bevel(bed_left, width=0.01, segments=1)
    smooth(bed_left)

    bed_right = box("bed_right", (bed_len, 0.04, bed_wall_h), (bed_cx, bed_w/2 + 0.02, bed_floor_z + bed_wall_h/2), mat=MAT_BODY)
    bevel(bed_right, width=0.01, segments=1)
    smooth(bed_right)

    # Tailgate (Rear Wall) - Low or none? "Offen". Add a low tailgate lip or none. Spec: "Ladefläche offen". I'll add a very low lip (0.1) for style.
    tailgate = box("tailgate", (0.04, bed_w, 0.1), (bed_end_x + 0.02, 0.0, bed_floor_z + 0.05), mat=MAT_BODY)
    smooth(tailgate)

    # ------------------------------------------------------------------
    # 7. REAR LIGHTS (Spec build_notes)
    # ------------------------------------------------------------------
    light_z = bed_floor_z + 0.2
    light_r = box("light_right", (0.04, 0.15, 0.1), (bed_end_x + 0.06, 0.4, light_z), mat=MAT_BODY) # Red? Mat is metal. Assume emissive later.
    smooth(light_r)
    light_l = box("light_left", (0.04, 0.15, 0.1), (bed_end_x + 0.06, -0.4, light_z), mat=MAT_BODY)
    smooth(light_l)

    # ------------------------------------------------------------------
    # 8. WHEELS (Tire + Rim + Hub) at 4 Corners
    # Chassis corners: x=+-1.5, y=+-0.75. Wheel Radius 0.3. Center inset 0.15.
    wheel_r = 0.30
    wheel_w = 0.18
    wheel_z = wheel_r # Bottom at 0
    # Positions: Front Left, Front Right, Rear Left, Rear Right
    # Front wheels near cabin front (-1.5). Rear wheels near bed end (1.45).
    wheel_positions = [
        (-1.35, -0.65), # FL
        (-1.35,  0.65), # FR
        ( 1.30, -0.65), # RL
        ( 1.30,  0.65), # RR
    ]

    for i, (wx, wy) in enumerate(wheel_positions):
        # Tire (Rubber)
        tire = cylinder(f"tire_{i}", wheel_r, wheel_w, (wx, wy, wheel_z), (0, 90, 0), vertices=10, mat=MAT_RUBBER)
        bevel(tire, width=0.01, segments=1)
        smooth(tire)

        # Rim (Metal)
        rim = cylinder(f"rim_{i}", wheel_r * 0.55, wheel_w * 0.9, (wx, wy, wheel_z), (0, 90, 0), vertices=10, mat=MAT_BODY)
        smooth(rim)

        # Hub
        hub = cylinder(f"hub_{i}", wheel_r * 0.2, wheel_w * 1.0, (wx, wy, wheel_z), (0, 90, 0), vertices=6, mat=MAT_BODY)
        smooth(hub)

    # ------------------------------------------------------------------
    # 9. HOVER PADS + GLOW RINGS (4 pcs, under chassis)
    # Spec: "Vier Antigrav-Pads mit blauen Leuchtkreisen unter den Fahrzeugboden"
    # Positions: Near 4 corners of chassis/underbody.
    pad_positions = [
        (-1.1, -0.55), # FL
        (-1.1,  0.55), # FR
        ( 1.1, -0.55), # RL
        ( 1.1,  0.55), # RR
    ]

    for i, (px, py) in enumerate(pad_positions):
        # Pad: Cone pointing down. Tip at z=-0.15. Base at z=0.0 (chassis bottom).
        # Cone(height=0.15, radius_bottom=0.2, radius_top=0.0). Loc = center of height? Helper: cone(name, r_bottom, r_top, h, loc, rot, vertices, mat)
        # Loc is center. So center at z = -0.075. Rot (180,0,0) to point down? Default cone points up (apex at +h/2).
        # If default points up (apex at top), rot (180,0,0) points down. Center at z=-0.075. Apex at -0.15. Base at 0.0.
        pad = cone(f"pad_{i}", 0.22, 0.0, 0.15, (px, py, -0.075), (180, 0, 0), vertices=10, mat=MAT_RUBBER)
        bevel(pad, width=0.01, segments=1)
        smooth(pad)

        # Glow Ring: Torus at tip (z=-0.16). Major radius 0.25. Minor 0.015. Mat: Glass (Blue)
        ring = torus(f"ring_{i}", 0.26, 0.012, (px, py, -0.16), (0, 0, 0), major_seg=12, minor_seg=4, mat=MAT_GLASS)
        smooth(ring)

    # ------------------------------------------------------------------
    # 10. ANTENNA (Roof, Rear of Cabin)
    # ------------------------------------------------------------------
    ant_x = cab_cx + cab_w/2 - 0.1 # Rear of cabin roof
    ant_z = cab_top_z + 0.02
    antenna = cylinder("antenna", 0.015, 0.15, (ant_x, 0.0, ant_z), (0, 0, 0), vertices=6, mat=MAT_BODY)
    smooth(antenna)
    antenna_tip = cone("antenna_tip", 0.025, 0.0, 0.05, (ant_x, 0.0, ant_z + 0.175), (0, 0, 0), vertices=6, mat=MAT_BODY)
    smooth(antenna_tip)

    # ------------------------------------------------------------------
    # 11. EXHAUST / DETAILS (Optional small pipes rear underbody)
    # ------------------------------------------------------------------
    exhaust = cylinder("exhaust", 0.04, 0.3, (1.4, -0.6, 0.2), (90, 0, 0), vertices=6, mat=MAT_BODY)
    smooth(exhaust)