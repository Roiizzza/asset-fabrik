def build():
    import math
    import random
    
    # --- Constants & Dimensions ---
    W, D, H = 1.2, 0.6, 0.9          # Overall size (x, y, z)
    LEG_H = 0.75                      # Leg height (floor to tabletop bottom)
    TOP_THICK = 0.05                  # Tabletop thickness
    TOP_Z = LEG_H + TOP_THICK * 0.5   # Tabletop center Z
    LEG_W = 0.05                      # Leg cross-section
    SHELF_THICK = 0.03
    SHELF_Z = 0.115                   # Shelf center Z
    PEGBOARD_THICK = 0.02
    PEGBOARD_Y = D * 0.5 + PEGBOARD_THICK * 0.5  # Back face at Y=0.3, center at 0.31
    PEGBOARD_H = H - (LEG_H + TOP_THICK)         # Pegboard fills remaining height up to H
    PEGBOARD_Z = (LEG_H + TOP_THICK) + PEGBOARD_H * 0.5 # Center Z of pegboard
    HOLE_R = 0.05                     # Tabletop hole radius
    
    # Materials
    MAT_WOOD = "top_wood"
    MAT_METAL = "frame_metal"
    MAT_PEGBOARD = "pegboard_metal"
    
    rng = random.Random(1)
    
    # ==========================================
    # TABLETOP (with center hole -> 4 boxes)
    # ==========================================
    # Left slab
    top_left = box("top_left", (W * 0.5 - HOLE_R, D, TOP_THICK), (- (W * 0.25 + HOLE_R * 0.5), 0, TOP_Z), mat=MAT_WOOD)
    # Right slab
    top_right = box("top_right", (W * 0.5 - HOLE_R, D, TOP_THICK), (W * 0.25 + HOLE_R * 0.5, 0, TOP_Z), mat=MAT_WOOD)
    # Front slab (between legs/hole)
    top_front = box("top_front", (HOLE_R * 2, D * 0.5 - HOLE_R, TOP_THICK), (0, - (D * 0.25 + HOLE_R * 0.5), TOP_Z), mat=MAT_WOOD)
    # Back slab
    top_back = box("top_back", (HOLE_R * 2, D * 0.5 - HOLE_R, TOP_THICK), (0, D * 0.25 + HOLE_R * 0.5, TOP_Z), mat=MAT_WOOD)
    
    for o in (top_left, top_right, top_front, top_back):
        bevel(o, 0.01, segments=2)
        smooth(o, True)
    
    # Hole bushing (cylinder in hole, frame_metal)
    bush = cylinder("hole_bush", HOLE_R, TOP_THICK + 0.01, (0, 0, TOP_Z), vertices=12, mat=MAT_METAL)
    bevel(bush, 0.005)
    smooth(bush, True)
    
    # ==========================================
    # LEGS (4 boxes) + FOOT CAPS
    # ==========================================
    leg_x = W * 0.5 - LEG_W * 0.5
    leg_y = D * 0.5 - LEG_W * 0.5
    leg_z = LEG_H * 0.5
    
    for i, (sx, sy) in enumerate([(-1,-1), (1,-1), (-1,1), (1,1)]):
        lx, ly = sx * leg_x, sy * leg_y
        leg = box(f"leg_{i}", (LEG_W, LEG_W, LEG_H), (lx, ly, leg_z), mat=MAT_METAL)
        bevel(leg, 0.01)
        smooth(leg, True)
        # Foot cap
        cap = cylinder(f"foot_{i}", LEG_W * 0.7, 0.025, (lx, ly, 0.0125), vertices=8, mat=MAT_METAL)
        bevel(cap, 0.005)
        smooth(cap, True)
    
    # ==========================================
    # LOWER SHELF
    # ==========================================
    shelf = box("shelf", (W - LEG_W * 2, D - LEG_W * 2, SHELF_THICK), (0, 0, SHELF_Z), mat=MAT_WOOD)
    bevel(shelf, 0.01, segments=2)
    smooth(shelf, True)
    
    # ==========================================
    # BACK SUPPORT BRACE (horizontal at shelf level, back)
    # ==========================================
    brace = box("back_brace", (W - LEG_W * 4, 0.03, 0.03), (0, leg_y - 0.015, SHELF_Z), mat=MAT_METAL)
    bevel(brace, 0.005)
    smooth(brace, True)
    
    # ==========================================
    # PEGBOARD (with hole grid)
    # ==========================================
    pb = box("pegboard", (W - 0.1, PEGBOARD_THICK, PEGBOARD_H), (0, PEGBOARD_Y, PEGBOARD_Z), mat=MAT_PEGBOARD)
    bevel(pb, 0.005)
    smooth(pb, True)
    # Hole grid (cylinders as holes, frame_metal for contrast)
    cols = 12
    rows = 6
    pb_w = W - 0.1
    pb_h = PEGBOARD_H
    for cx in range(cols):
        for cy in range(rows):
            hx = - pb_w * 0.5 + (cx + 0.5) * pb_w / cols
            hy = PEGBOARD_Y
            hz = PEGBOARD_Z - pb_h * 0.5 + (cy + 0.5) * pb_h / rows
            hole = cylinder(f"peg_hole_{cx}_{cy}", 0.01, PEGBOARD_THICK + 0.002, (hx, hy, hz), vertices=6, mat=MAT_METAL)
    
    # ==========================================
    # TOOL HOOKS AND CLAMPS ON PEGBOARD
    # ==========================================
    hook_positions = [
        (-0.35, PEGBOARD_Z - 0.04),
        (-0.1, PEGBOARD_Z - 0.02),
        (0.1, PEGBOARD_Z + 0.02),
        (0.35, PEGBOARD_Z + 0.04),
    ]
    for i, (hx, hz) in enumerate(hook_positions):
        # Hook: cylinder along -Y (sticking out front)
        hook = cylinder(f"hook_{i}", 0.008, 0.1, (hx, PEGBOARD_Y - 0.01, hz), (0, 90, 0), vertices=8, mat=MAT_METAL)
        bevel(hook, 0.003)
        smooth(hook, True)
        # Hook tip
        tip = sphere(f"hook_tip_{i}", 0.01, (hx, PEGBOARD_Y - 0.11, hz), segments=6, rings=4, mat=MAT_METAL)
        smooth(tip, True)
        
        # Clamp style tool (small box + cylinder)
        if i % 2 == 0:
            clamp_body = box(f"clamp_{i}", (0.02, 0.02, 0.04), (hx + 0.03, PEGBOARD_Y - 0.01, hz - 0.02), mat=MAT_METAL)
            bevel(clamp_body, 0.002)
            smooth(clamp_body, True)
    
    # ==========================================
    # VISE (Schraubstock) - Left side on tabletop
    # ==========================================
    vise_x = -W * 0.4
    vise_y = -D * 0.3
    vise_base_z = TOP_Z + TOP_THICK * 0.5 + 0.01
    
    fjaw = box("vise_fixed", (0.12, 0.1, 0.15), (vise_x, vise_y, vise_base_z + 0.075), mat=MAT_METAL)
    bevel(fjaw, 0.01)
    smooth(fjaw, True)
    mjaw = box("vise_move", (0.12, 0.1, 0.15), (vise_x, vise_y - 0.18, vise_base_z + 0.075), mat=MAT_METAL)
    bevel(mjaw, 0.01)
    smooth(mjaw, True)
    screw = cylinder("vise_screw", 0.015, 0.35, (vise_x, vise_y - 0.04, vise_base_z + 0.1), (0, 90, 0), vertices=8, mat=MAT_METAL)
    smooth(screw, True)
    handle = cylinder("vise_handle", 0.01, 0.1, (vise_x, vise_y - 0.22, vise_base_z + 0.1), (90, 0, 0), vertices=8, mat=MAT_METAL)
    smooth(handle, True)
    knob = sphere("vise_knob", 0.018, (vise_x, vise_y - 0.27, vise_base_z + 0.1), segments=8, rings=6, mat=MAT_METAL)
    smooth(knob, True)
    vbase = box("vise_base", (0.15, 0.25, 0.04), (vise_x, vise_y - 0.04, vise_base_z - 0.02), mat=MAT_METAL)
    bevel(vbase, 0.005)
    smooth(vbase, True)
    
    # ==========================================
    # DRAWER (Schublade) - Right front under tabletop
    # ==========================================
    dw = 0.35
    dd = 0.4
    dh = 0.15
    dx = W * 0.5 - dw * 0.5 - 0.05
    dy = -D * 0.5 + dd * 0.5 + 0.02
    dz = TOP_Z - TOP_THICK * 0.5 - dh * 0.5 - 0.02
    
    drawer = box("drawer", (dw, dd, dh), (dx, dy, dz), mat=MAT_METAL)
    bevel(drawer, 0.015, segments=2)
    smooth(drawer, True)
    # Drawer handle
    hx = dx
    hy = dy - dd * 0.5 - 0.01
    hz = dz
    dhandle = cylinder("drawer_handle", 0.01, 0.12, (hx, hy, hz), (0, 90, 0), vertices=8, mat=MAT_METAL)
    bevel(dhandle, 0.005)
    smooth(dhandle, True)
    for sx in (-1, 1):
        mount = cylinder(f"dhandle_mount_{sx}", 0.008, 0.02, (hx + sx * 0.05, hy, hz), (0, 90, 0), vertices=6, mat=MAT_METAL)
        smooth(mount, True)