def build():
    import math
    # --- Constants & Dimensions ---
    W, D, H = 1.0, 0.55, 1.9          # Width (X), Depth (Y), Height (Z)
    WALL_T = 0.04                      # Wall thickness
    FRAME_W = 0.035                    # Frame stile/rail width (reduced for wider doors)
    FRAME_T = 0.04                     # Frame thickness (depth)
    DOOR_T = 0.03                      # Door thickness
    INSET_M = 0.05                     # Door panel inset margin
    INSET_D = 0.015                    # Door panel depth
    
    FOOT_H = 0.06
    FOOT_R1, FOOT_R2 = 0.035, 0.01
    
    BASE_TORUS_MAJ = W/2 - 0.05
    BASE_TORUS_MIN = 0.015
    BASE_TORUS_Z = FOOT_H
    
    CORPUS_BOT_Z = FOOT_H
    TOP_CAP_H = 0.05
    # CROWN_H removed
    CORPUS_TOP_Z = H - TOP_CAP_H       # Top of corpus is directly under top cap
    CORPUS_H = CORPUS_TOP_Z - CORPUS_BOT_Z
    SIDE_SPLIT_Z = CORPUS_BOT_Z + CORPUS_H * 0.5
    
    CAP_OVERHANG = 0.02
    CAP_W = W + 2*CAP_OVERHANG
    CAP_D = D + 2*CAP_OVERHANG
    
    MAT_PINK = "pastel_pink"
    MAT_BLUE = "pastel_blue"
    MAT_WHITE = "white_trim"
    
    # --- Helper ---
    def mk_box(name, size, loc, rot=(0,0,0), mat=None, bev=0.015):
        o = box(name, size, loc, rot, mat)
        if bev: bevel(o, bev)
        smooth(o)
        return o
    
    def mk_cyl(name, rad, dep, loc, rot=(0,0,0), vert=10, mat=None, bev=0):
        o = cylinder(name, rad, dep, loc, rot, vertices=vert, mat=mat)
        if bev: bevel(o, bev)
        smooth(o)
        return o
    
    def mk_cone(name, r1, r2, dep, loc, rot=(0,0,0), vert=10, mat=None):
        o = cone(name, r1, r2, dep, loc, rot, vertices=vert, mat=mat)
        smooth(o)
        return o
    
    def mk_sph(name, rad, loc, seg=12, rings=6, mat=None, scale=(1,1,1)):
        o = sphere(name, rad, loc, (0,0,0), segments=seg, rings=rings, scale=scale, mat=mat)
        smooth(o)
        return o
    
    def mk_torus(name, maj, mino, loc, rot=(0,0,0), maj_s=24, min_s=8, mat=None):
        o = torus(name, maj, mino, loc, rot, major_seg=maj_s, minor_seg=min_s, mat=mat)
        smooth(o)
        return o

    # ==========================================
    # 1. FEET (4 Tapered Cones)
    # ==========================================
    for ix, x in enumerate((-W/2, W/2)):
        for iy, y in enumerate((-D/2, D/2)):
            mk_cone(f"foot_{ix}_{iy}", FOOT_R1, FOOT_R2, FOOT_H, (x, y, FOOT_H/2), mat=MAT_PINK)

    # ==========================================
    # 2. BASE MOLDING (Torus)
    # ==========================================
    mk_torus("base_molding", BASE_TORUS_MAJ, BASE_TORUS_MIN, (0, 0, BASE_TORUS_Z), mat=MAT_PINK)

    # ==========================================
    # 3. CORPUS PANELS (Hollow Box)
    # ==========================================
    # Bottom & Top
    mk_box("corpus_bottom", (W, D, WALL_T), (0, 0, CORPUS_BOT_Z + WALL_T/2), mat=MAT_PINK)
    mk_box("corpus_top", (W, D, WALL_T), (0, 0, CORPUS_TOP_Z - WALL_T/2), mat=MAT_PINK)
    # Back
    mk_box("corpus_back", (W, WALL_T, CORPUS_H), (0, D/2 - WALL_T/2, CORPUS_BOT_Z + CORPUS_H/2), mat=MAT_PINK)
    # Left Side (Split Horizontal: Bottom Pink, Top Blue)
    mk_box("corpus_left_bot", (WALL_T, D, CORPUS_H/2), (-W/2 + WALL_T/2, 0, CORPUS_BOT_Z + CORPUS_H/4), mat=MAT_PINK)
    mk_box("corpus_left_top", (WALL_T, D, CORPUS_H/2), (-W/2 + WALL_T/2, 0, SIDE_SPLIT_Z + CORPUS_H/4), mat=MAT_BLUE)
    # Right Side
    mk_box("corpus_right", (WALL_T, D, CORPUS_H), (W/2 - WALL_T/2, 0, CORPUS_BOT_Z + CORPUS_H/2), mat=MAT_PINK)

    # ==========================================
    # 4. FRONT FRAME (Stiles & Rails)
    # ==========================================
    frame_y = -D/2 + FRAME_T/2  # Front face flush with corpus
    # Vertical Stiles (3: Left, Middle, Right)
    stile_h = CORPUS_H
    for i, x in enumerate((-W/2 + FRAME_W/2, 0, W/2 - FRAME_W/2)):
        mk_box(f"frame_stile_{i}", (FRAME_W, FRAME_T, stile_h), (x, frame_y, CORPUS_BOT_Z + stile_h/2), mat=MAT_PINK)
    # Horizontal Rails (2: Top, Bottom)
    rail_w = W - 2*FRAME_W
    rail_h = FRAME_W
    for i, z in enumerate((CORPUS_BOT_Z + rail_h/2, CORPUS_TOP_Z - rail_h/2)):
        mk_box(f"frame_rail_{i}", (rail_w, FRAME_T, rail_h), (0, frame_y, z), mat=MAT_PINK)

    # ==========================================
    # 5. DOORS (Two Boxes - Wider)
    # ==========================================
    door_y = frame_y + FRAME_T/2 + DOOR_T/2  # In front of frame
    open_w = (W - 3*FRAME_W) / 2             # Width per door
    open_h = CORPUS_H - 2*FRAME_W            # Height of door opening
    door_z = CORPUS_BOT_Z + FRAME_W + open_h/2
    
    # Left Door (Pink) - Center X
    door_l_x = -W/2 + FRAME_W + open_w/2
    mk_box("door_left", (open_w, DOOR_T, open_h), (door_l_x, door_y, door_z), mat=MAT_PINK, bev=0.02)
    # Right Door (Blue) - Center X
    door_r_x = W/2 - FRAME_W - open_w/2
    mk_box("door_right", (open_w, DOOR_T, open_h), (door_r_x, door_y, door_z), mat=MAT_BLUE, bev=0.02)

    # ==========================================
    # 6. DOOR INSET PANELS
    # ==========================================
    panel_w = open_w - 2*INSET_M
    panel_h = open_h - 2*INSET_M
    panel_y = door_y + DOOR_T/2 + INSET_D/2
    panel_z = door_z
    
    # Left Door Panel (Pink)
    mk_box("door_left_panel", (panel_w, INSET_D, panel_h), (door_l_x, panel_y, panel_z), mat=MAT_PINK, bev=0.01)
    # Right Door Panel (Blue)
    mk_box("door_right_panel", (panel_w, INSET_D, panel_h), (door_r_x, panel_y, panel_z), mat=MAT_BLUE, bev=0.01)

    # ==========================================
    # 7. TOP CAP (Flat Box with White Trim Edges)
    # ==========================================
    cap_z = CORPUS_TOP_Z + TOP_CAP_H/2
    mk_box("top_cap", (CAP_W, CAP_D, TOP_CAP_H), (0, 0, cap_z), mat=MAT_PINK, bev=0.02)
    
    # White Edge Trims (Vertical Corners + Horizontal Bottom Rims)
    trim_t = 0.02
    # Vertical Corner Posts (4)
    for ix, x in enumerate((-CAP_W/2 + trim_t/2, CAP_W/2 - trim_t/2)):
        for iy, y in enumerate((-CAP_D/2 + trim_t/2, CAP_D/2 - trim_t/2)):
            mk_box(f"cap_trim_vert_{ix}_{iy}", (trim_t, trim_t, TOP_CAP_H), (x, y, cap_z), mat=MAT_WHITE, bev=0.005)
    # Horizontal Bottom Rim (Front, Back, Left, Right)
    rim_z = cap_z - TOP_CAP_H/2 + trim_t/2
    # Front
    mk_box("cap_trim_front", (CAP_W, trim_t, trim_t), (0, -CAP_D/2 + trim_t/2, rim_z), mat=MAT_WHITE, bev=0.005)
    # Back
    mk_box("cap_trim_back", (CAP_W, trim_t, trim_t), (0, CAP_D/2 - trim_t/2, rim_z), mat=MAT_WHITE, bev=0.005)
    # Left
    mk_box("cap_trim_left", (trim_t, CAP_D, trim_t), (-CAP_W/2 + trim_t/2, 0, rim_z), mat=MAT_WHITE, bev=0.005)
    # Right
    mk_box("cap_trim_right", (trim_t, CAP_D, trim_t), (CAP_W/2 - trim_t/2, 0, rim_z), mat=MAT_WHITE, bev=0.005)

    # ==========================================
    # 8. INTERIOR (Rod & Shelf)
    # ==========================================
    # Hanging Rod (Horizontal Cylinder along X)
    rod_len = W - 2*WALL_T - 0.1
    rod_z = CORPUS_TOP_Z - 0.1
    mk_cyl("hanging_rod", 0.01, rod_len, (0, 0, rod_z), rot=(0, 90, 0), vert=8, mat=MAT_WHITE)
    # Shelf (Thin Box halfway up)
    shelf_z = CORPUS_BOT_Z + CORPUS_H/2
    mk_box("shelf", (W - 2*WALL_T, D - 2*WALL_T, 0.02), (0, 0, shelf_z), mat=MAT_PINK, bev=0.01)

    # ==========================================
    # 9. HANDLES (White Spheres, centered on each door)
    # ==========================================
    handle_z = door_z  # Vertical center of doors
    knob_r = 0.025     # Diameter 0.05m
    # Y position: flush with door front + radius
    handle_y = door_y + DOOR_T/2 + knob_r
    
    # Left Door Handle (Center of left door)
    mk_sph("handle_knob_l", knob_r, (door_l_x, handle_y, handle_z), mat=MAT_WHITE)
    # Right Door Handle (Center of right door)
    mk_sph("handle_knob_r", knob_r, (door_r_x, handle_y, handle_z), mat=MAT_WHITE)