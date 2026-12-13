import math
import random

def build():
    rng = random.Random(1)
    
    # --- Global Dimensions (Target Size 0.4x0.4x2.5) ---
    total_h = 2.5
    base_diam = 0.4
    base_h = 0.10
    pole_r = 0.055
    pole_h = 1.00
    
    lantern_base_w = 0.36
    lantern_top_w = 0.30
    lantern_body_h = 0.90
    frame_thick = 0.03
    post_w = 0.025
    
    roof_h = 0.30
    roof_bot_r = (lantern_top_w / 2) * math.sqrt(2) * 1.05 
    roof_top_r = 0.03
    
    chimney_h = 0.14
    chimney_r = 0.035
    chimney_wall_t = 0.01
    
    glass_d = 0.005
    brace_thick = 0.01
    
    # --- Z-Levels ---
    z_base_top = base_h
    z_pole_top = z_base_top + pole_h
    z_frame_bot_bot = z_pole_top
    z_frame_bot_top = z_frame_bot_bot + frame_thick
    z_post_bot = z_frame_bot_top
    z_post_top = z_post_bot + lantern_body_h
    z_frame_top_bot = z_post_top
    z_frame_top_top = z_frame_top_bot + frame_thick
    z_roof_bot = z_frame_top_top
    z_roof_top = z_roof_bot + roof_h
    z_chimney_bot = z_roof_top
    z_chimney_top = z_chimney_bot + chimney_h
    z_hanger_center = z_chimney_top + 0.04
    
    mid_post_z = z_post_bot + lantern_body_h / 2
    glass_h = lantern_body_h - 0.04
    glass_w = lantern_base_w * 0.85
    
    half_b = lantern_base_w / 2
    half_t = lantern_top_w / 2
    corners_b = [(-half_b, -half_b), (half_b, -half_b), (half_b, half_b), (-half_b, half_b)]
    corners_t = [(-half_t, -half_t), (half_t, -half_t), (half_t, half_t), (-half_t, half_t)]

    # --- 1. Base / Sockel (Wood) ---
    foot = cylinder("foot", radius=base_diam/2, depth=base_h, loc=(0, 0, base_h/2), mat="wood", vertices=8)
    bevel(foot, 0.015)
    smooth(foot)

    # --- 2. Pole / Pfahl (Wood) ---
    pole = cylinder("pole", radius=pole_r, depth=pole_h, loc=(0, 0, z_base_top + pole_h/2), mat="wood", vertices=6)
    bevel(pole, 0.005)
    smooth(pole)

    # --- 3. Decorative Bands (Metal) - Reduced Segments & Count ---
    for i, rel_h in enumerate((0.33, 0.66)):
        z = z_base_top + pole_h * rel_h
        r = pole_r + 0.012
        band = torus(f"band_{i}", major=r, minor=0.01, loc=(0, 0, z), mat="metal", major_seg=8, minor_seg=3)
        smooth(band)

    # --- 4. Lantern Frame Bottom (Metal) ---
    bf = box("frame_bottom", size=(lantern_base_w, lantern_base_w, frame_thick), 
             loc=(0, 0, z_frame_bot_bot + frame_thick/2), mat="metal")
    bevel(bf, 0.008)

    # --- 5. Corner Posts (Metal) ---
    for i, (x, y) in enumerate(corners_b):
        p = box(f"post_{i}", size=(post_w, post_w, lantern_body_h), 
                loc=(x, y, z_post_bot + lantern_body_h/2), mat="metal")
        bevel(p, 0.003)

    # --- 6. Lantern Frame Top (Metal) ---
    tf = box("frame_top", size=(lantern_top_w, lantern_top_w, frame_thick), 
             loc=(0, 0, z_frame_top_bot + frame_thick/2), mat="metal")
    bevel(tf, 0.008)

    # --- 7. Corner Brackets / Eckbeschläge (Metal) - No Bevel ---
    bracket_s = 0.035
    for i, (x, y) in enumerate(corners_b):
        cb = box(f"corner_bracket_bot_{i}", size=(bracket_s, bracket_s, bracket_s), 
                 loc=(x, y, z_frame_bot_top + bracket_s/2), mat="metal")
    for i, (x, y) in enumerate(corners_t):
        cb = box(f"corner_bracket_top_{i}", size=(bracket_s, bracket_s, bracket_s), 
                 loc=(x, y, z_frame_top_bot + bracket_s/2), mat="metal")

    # --- 8. Glass Panes + X-Braces (Glass/Metal) - No Bevel on Braces ---
    pane_defs = [
        ("front", (0, half_b - post_w/2, mid_post_z), (0, 0, 0)),
        ("back",  (0, -half_b + post_w/2, mid_post_z), (0, 0, 0)),
        ("right", (half_b - post_w/2, 0, mid_post_z), (0, 0, 90)),
        ("left",  (-half_b + post_w/2, 0, mid_post_z), (0, 0, 90)),
    ]
    
    for side, loc, rot in pane_defs:
        pane = box(f"pane_{side}", size=(glass_w, glass_d, glass_h), loc=loc, rot=rot, mat="glass")
        
        diag_len = math.sqrt(glass_w**2 + glass_h**2)
        brace_w = brace_thick
        brace_d = glass_d * 2
        ang = math.degrees(math.atan2(glass_h, glass_w))
        
        b1 = box(f"brace_{side}_1", size=(diag_len, brace_d, brace_w), 
                 loc=loc, rot=(rot[0], rot[1], rot[2] + ang), mat="metal")
        b2 = box(f"brace_{side}_2", size=(diag_len, brace_d, brace_w), 
                 loc=loc, rot=(rot[0], rot[1], rot[2] - ang), mat="metal")

    # --- 9. Roof / Dach (Metal) - Truncated Pyramid ---
    roof = cone("roof", radius1=roof_bot_r, radius2=roof_top_r, depth=roof_h, vertices=4, 
                loc=(0, 0, z_roof_bot + roof_h/2), rot=(0, 0, 0), mat="metal")
    bevel(roof, 0.01)
    
    # Roof Rivets Removed to save tris

    # --- 10. Chimney / Kamin (Metal) - No Bevel ---
    wall_w = chimney_r * 2
    wall_h_low = 0.05
    gap_h = 0.04
    wall_h_up = chimney_h - wall_h_low - gap_h
    wall_z_low = z_chimney_bot + wall_h_low/2
    wall_z_up = z_chimney_bot + wall_h_low + gap_h + wall_h_up/2
    
    wall_pos = [
        (chimney_r, 0, 0),      # Right
        (-chimney_r, 0, 180),   # Left
        (0, chimney_r, 90),     # Front
        (0, -chimney_r, -90),   # Back
    ]
    for i, (wx, wy, wz_rot) in enumerate(wall_pos):
        wl = box(f"chimney_wall_{i}_low", size=(wall_w, chimney_wall_t, wall_h_low), 
                 loc=(wx, wy, wall_z_low), rot=(0, 0, wz_rot), mat="metal")
        wu = box(f"chimney_wall_{i}_up", size=(wall_w, chimney_wall_t, wall_h_up), 
                 loc=(wx, wy, wall_z_up), rot=(0, 0, wz_rot), mat="metal")
    
    cap = box("chimney_cap", size=(chimney_r*2.5, chimney_r*2.5, 0.01), 
              loc=(0, 0, z_chimney_top + 0.005), mat="metal")
    bevel(cap, 0.005)

    # --- 11. Hanger / Aufhänger (Metal) - Reduced Segments ---
    hanger = torus("hanger", major=0.04, minor=0.006, loc=(0, 0, z_hanger_center), 
                   rot=(90, 0, 0), mat="metal", major_seg=8, minor_seg=3)
    smooth(hanger)

    # --- 12. Side Brackets / Seitliche Bügel (Metal) - No Bevel ---
    bracket_t = 0.015
    bracket_reach = 0.12
    bracket_drop = 0.08
    bz = mid_post_z
    
    for side, x_sign in (("left", -1), ("right", 1)):
        x_base = x_sign * half_b
        
        bv = box(f"bracket_{side}_v", size=(bracket_t, bracket_t, bracket_drop), 
                 loc=(x_base, 0, bz - bracket_drop/2), mat="metal")
        
        bh = box(f"bracket_{side}_h", size=(bracket_reach, bracket_t, bracket_t), 
                 loc=(x_base + x_sign * bracket_reach/2, 0, bz - bracket_drop), mat="metal")
        
        diag_len = math.sqrt(bracket_reach**2 + bracket_drop**2)
        brace_ang = math.degrees(math.atan2(-bracket_drop, x_sign * bracket_reach))
        
        bd = box(f"bracket_{side}_d", size=(diag_len, bracket_t, bracket_t), 
                 loc=(x_base + x_sign * bracket_reach/2, 0, bz - bracket_drop/2), 
                 rot=(0, 0, brace_ang), mat="metal")

    # --- 13. Latch / Verschluss (Metal) - No Bevel ---
    latch_x = half_b - 0.02
    latch_y = half_b - 0.02
    latch = box("latch", size=(0.03, 0.04, 0.015), 
                loc=(latch_x, latch_y, mid_post_z), mat="metal")