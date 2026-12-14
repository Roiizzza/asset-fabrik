def build():
    import math
    import random
    
    # --- Dimensions & Constants ---
    BASE_W, BASE_D, BASE_H = 1.6, 1.6, 0.1
    BODY_W, BODY_D, BODY_H = 1.3, 1.3, 2.3
    ROOF_W, ROOF_D, ROOF_H = 1.5, 1.5, 0.2
    
    z_base = BASE_H / 2
    z_body_bottom = BASE_H
    z_body_center = z_body_bottom + BODY_H / 2
    z_body_top = z_body_bottom + BODY_H
    z_roof_bottom = z_body_top
    z_roof_center = z_roof_bottom + ROOF_H / 2
    z_roof_top = z_roof_bottom + ROOF_H
    
    MAT_FRAME = "dark_metal_frame"
    MAT_NEON = "neon_glass"
    MAT_BODY = "painted_metal"
    
    rng = random.Random(1)
    
    def mbox(name, size, loc, rot=(0,0,0), mat=MAT_BODY):
        o = box(name, size, loc, rot, mat)
        bevel(o, 0.015, 2)
        return o
    
    def mcyl(name, radius, depth, loc, rot=(0,0,0), mat=MAT_FRAME, verts=12):
        o = cylinder(name, radius, depth, loc, rot, vertices=verts, mat=mat)
        bevel(o, 0.005, 2)
        smooth(o)
        return o
    
    def msph(name, radius, loc, mat=MAT_FRAME, seg=8, rings=6):
        o = sphere(name, radius, loc, (0,0,0), segments=seg, rings=rings, mat=mat)
        smooth(o)
        return o
    
    # 1. Base Platform (Hellblau / Cyan)
    base = mbox("base", (BASE_W, BASE_D, BASE_H), (0, 0, z_base), mat=MAT_NEON)
    
    # 2. Corner Columns (Structural, Dark Metal)
    col_r = 0.04
    col_h = BODY_H + ROOF_H 
    col_z = z_base + col_h / 2
    col_x = BASE_W / 2 - col_r - 0.02
    col_y = BASE_D / 2 - col_r - 0.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            mcyl(f"col_{sx}_{sy}", col_r, col_h, (sx*col_x, sy*col_y, col_z), mat=MAT_FRAME)
    
    # 3. Main Cabin Body (Pink)
    body = mbox("body", (BODY_W, BODY_D, BODY_H), (0, 0, z_body_center), mat=MAT_BODY)
    
    # 4. Window Frames (Front +Y, Right +X) - Open Ticket Windows
    FRAME_THICK = 0.04
    WIN_W, WIN_H = 0.8, 1.6
    neon_r = 0.015
    
    # Front Frame (+Y)
    fw_x, fw_y = 0, BODY_D/2 + FRAME_THICK/2
    fw_z = z_body_center
    frame_w = WIN_W + 2*FRAME_THICK
    frame_h = WIN_H + 2*FRAME_THICK
    mbox("win_f_top", (frame_w, FRAME_THICK, FRAME_THICK), (fw_x, fw_y, fw_z + WIN_H/2 + FRAME_THICK/2), mat=MAT_BODY)
    mbox("win_f_bot", (frame_w, FRAME_THICK, FRAME_THICK), (fw_x, fw_y, fw_z - WIN_H/2 - FRAME_THICK/2), mat=MAT_BODY)
    mbox("win_f_left", (FRAME_THICK, FRAME_THICK, frame_h), (fw_x - WIN_W/2 - FRAME_THICK/2, fw_y, fw_z), mat=MAT_BODY)
    mbox("win_f_right", (FRAME_THICK, FRAME_THICK, frame_h), (fw_x + WIN_W/2 + FRAME_THICK/2, fw_y, fw_z), mat=MAT_BODY)
    mbox("win_f_glass", (WIN_W, 0.02, WIN_H), (fw_x, fw_y + 0.01, fw_z), mat=MAT_NEON)
    mcyl("win_f_neon_t", neon_r, WIN_W, (fw_x, fw_y + 0.02, fw_z + WIN_H/2 - neon_r), (0, 90, 0), mat=MAT_NEON, verts=8)
    mcyl("win_f_neon_b", neon_r, WIN_W, (fw_x, fw_y + 0.02, fw_z - WIN_H/2 + neon_r), (0, 90, 0), mat=MAT_NEON, verts=8)
    mcyl("win_f_neon_l", neon_r, WIN_H, (fw_x - WIN_W/2 + neon_r, fw_y + 0.02, fw_z), (90, 0, 0), mat=MAT_NEON, verts=8)
    mcyl("win_f_neon_r", neon_r, WIN_H, (fw_x + WIN_W/2 - neon_r, fw_y + 0.02, fw_z), (90, 0, 0), mat=MAT_NEON, verts=8)
    
    # Right Side Frame (+X)
    rw_x, rw_y = BODY_W/2 + FRAME_THICK/2, 0
    rw_z = z_body_center
    mbox("win_r_top", (FRAME_THICK, frame_w, FRAME_THICK), (rw_x, rw_y, rw_z + WIN_H/2 + FRAME_THICK/2), rot=(0,0,90), mat=MAT_BODY)
    mbox("win_r_bot", (FRAME_THICK, frame_w, FRAME_THICK), (rw_x, rw_y, rw_z - WIN_H/2 - FRAME_THICK/2), rot=(0,0,90), mat=MAT_BODY)
    mbox("win_r_front", (FRAME_THICK, FRAME_THICK, frame_h), (rw_x, rw_y - WIN_W/2 - FRAME_THICK/2, rw_z), mat=MAT_BODY)
    mbox("win_r_back", (FRAME_THICK, FRAME_THICK, frame_h), (rw_x, rw_y + WIN_W/2 + FRAME_THICK/2, rw_z), mat=MAT_BODY)
    mbox("win_r_glass", (0.02, WIN_W, WIN_H), (rw_x - 0.01, rw_y, rw_z), mat=MAT_NEON)
    mcyl("win_r_neon_t", neon_r, WIN_W, (rw_x - 0.02, rw_y, rw_z + WIN_H/2 - neon_r), (0, 0, 0), mat=MAT_NEON, verts=8)
    mcyl("win_r_neon_b", neon_r, WIN_W, (rw_x - 0.02, rw_y, rw_z - WIN_H/2 + neon_r), (0, 0, 0), mat=MAT_NEON, verts=8)
    mcyl("win_r_neon_f", neon_r, WIN_H, (rw_x - 0.02, rw_y - WIN_W/2 + neon_r, rw_z), (90, 0, 0), mat=MAT_NEON, verts=8)
    mcyl("win_r_neon_bk", neon_r, WIN_H, (rw_x - 0.02, rw_y + WIN_W/2 - neon_r, rw_z), (90, 0, 0), mat=MAT_NEON, verts=8)

    # 5. Roof (Flat overhanging box, Pink)
    roof = mbox("roof", (ROOF_W, ROOF_D, ROOF_H), (0, 0, z_roof_center), mat=MAT_BODY)
    mcyl("roof_neon", neon_r, ROOF_W, (0, ROOF_D/2, z_roof_bottom), (0, 90, 0), mat=MAT_NEON, verts=10)
    
    # 6. Sign Support (Back Left on Roof)
    supp_w, supp_d, supp_h = 0.1, 0.1, 0.5
    supp_x = -ROOF_W/2 + supp_w/2 + 0.1
    supp_y = -ROOF_D/2 + supp_d/2 + 0.1
    supp_z = z_roof_top + supp_h/2
    mbox("sign_support", (supp_w, supp_d, supp_h), (supp_x, supp_y, supp_z), mat=MAT_BODY)
    
    # 7. Sign Box (On Support)
    sign_w, sign_d, sign_h = 0.8, 0.1, 0.4
    sign_x = supp_x
    sign_y = supp_y
    sign_z = z_roof_top + supp_h + sign_h/2
    mbox("sign_box", (sign_w, sign_d, sign_h), (sign_x, sign_y, sign_z), mat=MAT_NEON)
    
    # 8. Sign Neon Trim
    mcyl("sign_neon_top", neon_r, sign_w, (sign_x, sign_y, sign_z + sign_h/2 - neon_r), (0, 90, 0), mat=MAT_NEON, verts=8)
    mcyl("sign_neon_bot", neon_r, sign_w, (sign_x, sign_y, sign_z - sign_h/2 + neon_r), (0, 90, 0), mat=MAT_NEON, verts=8)
    mcyl("sign_neon_left", neon_r, sign_h, (sign_x - sign_w/2 + neon_r, sign_y, sign_z), (90, 0, 0), mat=MAT_NEON, verts=8)
    mcyl("sign_neon_right", neon_r, sign_h, (sign_x + sign_w/2 - neon_r, sign_y, sign_z), (90, 0, 0), mat=MAT_NEON, verts=8)