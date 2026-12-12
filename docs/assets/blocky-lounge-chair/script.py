def build():
    # Dimensions from spec
    W, D, H = 0.85, 0.9, 0.85  # Width (X), Depth (Y), Height (Z)
    
    # Derived dimensions
    leg_h = 0.35
    seat_thick = 0.1
    seat_top_z = leg_h + seat_thick * 0.5  # Center of seat box
    frame_thick = 0.07
    back_h = H - seat_top_z - seat_thick * 0.5  # From seat top to top
    arm_h = 0.6  # Height of armrest top from floor
    arm_thick = 0.07
    cushion_offset = 0.02  # Cushions slightly larger than frame
    
    # --- MATERIALS ---
    WOOD = "stylized_wood"
    FABRIC = "fabric_cushion"
    
    # --- FRAME (WOOD) ---
    
    # Seat Base (wide flattened box)
    seat_base = box("seat_base", (W, D, seat_thick), (0, 0, leg_h + seat_thick * 0.5), mat=WOOD)
    
    # Legs (4 vertical boxes, splayed outwards)
    leg_w = 0.06
    leg_d = 0.06
    splay = 0.04  # How much legs angle out at bottom
    half_w = W * 0.5 - leg_w * 0.5
    half_d = D * 0.5 - leg_d * 0.5
    
    leg_positions = [
        (-half_w, -half_d),  # Front Left
        (half_w, -half_d),   # Front Right
        (-half_w, half_d),   # Back Left
        (half_w, half_d),    # Back Right
    ]
    
    for i, (x, y) in enumerate(leg_positions):
        # Top of leg connects to seat base bottom (z = leg_h)
        # Bottom of leg splays out
        bx = x + (splay if x > 0 else -splay)
        by = y + (splay if y > 0 else -splay)
        # We use a box for the leg, rotated slightly? 
        # Helper box doesn't support shear/taper easily. 
        # Build notes say "vertical boxes at corners ... slightly splayed".
        # Simulating splay: Place box centered, but since box is axis aligned, 
        # we can't taper. We'll just place vertical boxes at the splayed bottom positions 
        # or just vertical at corners. 
        # Let's do vertical boxes at the corner positions (top aligned with seat).
        # To show splay, we can rotate them slightly.
        rot_x = 0
        rot_y = 0
        if x > 0: rot_y = -5  # Lean out
        else: rot_y = 5
        if y > 0: rot_x = 5
        else: rot_x = -5
        
        cylinder(f"leg_{i}", leg_w * 0.5, leg_h, (bx, by, leg_h * 0.5), (rot_x, rot_y, 0), vertices=8, mat=WOOD)
        # Using cylinder for legs looks better for "dowels" style and allows rotation easily.
        # But spec says "vertical boxes". Let's use box with rotation.
        # box(name, size, loc, rot)
        # Box center at leg_h/2.
        # box(f"leg_{i}", (leg_w, leg_d, leg_h), (x, y, leg_h * 0.5), (rot_x, rot_y, 0), mat=WOOD)
        # Actually, rotated boxes intersect seat base weirdly. 
        # Let's stick to vertical boxes at the 4 corners of the seat base.
        pass # Replaced by cylinder above for better low-poly look and easier rotation.
    
    # Re-doing legs as boxes as per spec "vertical boxes"
    for i, (x, y) in enumerate(leg_positions):
        # Splay: bottom wider. We approximate by rotating the box.
        rx = 5 if y < 0 else -5
        ry = -5 if x > 0 else 5
        # Loc: Center of leg. Top at leg_h. Bottom at 0. Center at leg_h/2.
        # X/Y at corner of seat base.
        box(f"leg_{i}", (leg_w, leg_d, leg_h), (x, y, leg_h * 0.5), (rx, ry, 0), mat=WOOD)

    # Backrest (tall box attached to rear legs)
    # Rear legs are at y = +half_d. Backrest sits on seat base, against back.
    back_depth = frame_thick
    back_width = W
    back_height = H - leg_h - seat_thick  # From top of seat to top of chair
    back_z = leg_h + seat_thick + back_height * 0.5
    back_y = half_d - back_depth * 0.5  # Flush with back of seat base
    backrest = box("backrest", (back_width, back_depth, back_height), (0, back_y, back_z), mat=WOOD)
    
    # Armrests (horizontal boxes atop front legs connecting to backrest)
    # Front legs at y = -half_d. Armrests go from front leg to backrest.
    arm_length = half_d + back_y - (-half_d)  # Distance from front leg center to backrest front face? 
    # Actually armrest usually sits on top of front leg and extends back to backrest.
    # Front leg center y = -half_d. Backrest front face y = back_y - back_depth/2.
    arm_start_y = -half_d
    arm_end_y = back_y - back_depth * 0.5
    arm_len = arm_end_y - arm_start_y
    arm_cx = arm_start_y + arm_len * 0.5
    arm_z = arm_h  # Top of armrest
    arm_y = arm_cx
    
    # Left Armrest
    arm_x = -half_w
    box("armrest_L", (frame_thick, arm_len, arm_thick), (arm_x, arm_y, arm_z), mat=WOOD)
    # Right Armrest
    arm_x = half_w
    box("armrest_R", (frame_thick, arm_len, arm_thick), (arm_x, arm_y, arm_z), mat=WOOD)
    
    # --- CUSHIONS (FABRIC) ---
    # Beveled boxes overlapping frames.
    
    # Seat Cushion: On top of seat base. Slightly larger.
    c_w = W + cushion_offset * 2
    c_d = D + cushion_offset * 2
    c_thick = 0.12
    c_z = leg_h + seat_thick + c_thick * 0.5
    seat_cush = box("cushion_seat", (c_w, c_d, c_thick), (0, 0, c_z), mat=FABRIC)
    bevel(seat_cush, 0.03, segments=3)
    smooth(seat_cush)
    
    # Back Cushion: Against backrest.
    bc_w = W + cushion_offset * 2
    bc_d = 0.15  # Thickness of back cushion
    bc_h = back_height - 0.05  # Slightly shorter
    bc_z = leg_h + seat_thick + c_thick + bc_h * 0.5  # On top of seat cushion
    bc_y = back_y - back_depth * 0.5 - bc_d * 0.5 - 0.01  # Pushed against backrest
    back_cush = box("cushion_back", (bc_w, bc_d, bc_h), (0, bc_y, bc_z), mat=FABRIC)
    bevel(back_cush, 0.03, segments=3)
    smooth(back_cush)
    
    # Arm Cushions: On top of armrests.
    ac_w = frame_thick + cushion_offset
    ac_d = arm_len + cushion_offset
    ac_thick = 0.08
    ac_z = arm_z + arm_thick * 0.5 + ac_thick * 0.5
    
    arm_cush_L = box("cushion_arm_L", (ac_w, ac_d, ac_thick), (-half_w, arm_y, ac_z), mat=FABRIC)
    bevel(arm_cush_L, 0.02, segments=2)
    smooth(arm_cush_L)
    
    arm_cush_R = box("cushion_arm_R", (ac_w, ac_d, ac_thick), (half_w, arm_y, ac_z), mat=FABRIC)
    bevel(arm_cush_R, 0.02, segments=2)
    smooth(arm_cush_R)
    
    # --- DOWELS (WOOD) ---
    # Small cylinders at joint connections.
    # Joints: Leg-Seat (4), Armrest-FrontLeg (2), Armrest-Backrest (2), Backrest-Seat (2)
    dowel_r = 0.012
    dowel_h = 0.04
    
    # Leg-Seat (Top of legs)
    for x, y in leg_positions:
        cylinder(f"dowel_leg_{x}_{y}", dowel_r, dowel_h, (x, y, leg_h), (90, 0, 0), vertices=8, mat=WOOD)
    
    # Armrest - Front Leg (Top outer corner of front legs)
    # Front legs y = -half_d. Armrest center y = arm_y. 
    # Joint roughly at front leg top (z=leg_h) but armrest is at z=arm_z.
    # Dowel connects vertical leg to horizontal armrest. 
    # Place at intersection: x=+-half_w, y=-half_d, z=leg_h (top of leg)
    for x in (-half_w, half_w):
        cylinder(f"dowel_arm_front_{x}", dowel_r, dowel_h, (x, -half_d, leg_h), (90, 0, 0), vertices=8, mat=WOOD)
    
    # Armrest - Backrest (Rear end of armrests)
    # Armrest ends at arm_end_y. Backrest at back_y.
    # Joint at x=+-half_w, y=arm_end_y, z=arm_z (top of armrest / mid backrest)
    for x in (-half_w, half_w):
        cylinder(f"dowel_arm_back_{x}", dowel_r, dowel_h, (x, arm_end_y, arm_z), (0, 90, 0), vertices=8, mat=WOOD)
        
    # Backrest - Seat (Bottom of backrest)
    # Backrest bottom at z = leg_h + seat_thick. Center y = back_y.
    for x in (-half_w * 0.7, half_w * 0.7): # Inset slightly
        cylinder(f"dowel_back_seat_{x}", dowel_r, dowel_h, (x, back_y, leg_h + seat_thick), (90, 0, 0), vertices=8, mat=WOOD)