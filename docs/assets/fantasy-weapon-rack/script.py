import math
import random

def build():
    rng = random.Random(1)
    
    # Dimensions
    W, D, H = 1.0, 0.4, 1.8
    mat_wood = "dark_wood"
    mat_iron = "wrought_iron"
    
    # Derived
    post_thick = 0.06
    beam_thick = 0.05
    foot_h = 0.1
    foot_w = W
    foot_d = 0.08
    shelf_thick = 0.05
    shelf_w = W - 0.1
    shelf_d = D - 0.1
    
    finial_h = 0.12
    z_beam_bot = foot_h + beam_thick/2
    z_beam_mid = H * 0.45
    z_beam_top = H - finial_h - beam_thick/2 - 0.02
    beam_heights = [z_beam_bot, z_beam_mid, z_beam_top]
    post_h = z_beam_top + beam_thick/2 - foot_h
    
    band_thick = 0.005
    band_w = 0.07
    band_h = 0.07
    rivet_r = 0.008
    rivet_h = 0.006
    
    px = W/2 - post_thick/2
    py = D/2 - post_thick/2
    corners = [(-px, -py), (px, -py), (px, py), (-px, py)]
    
    # --- BASE ---
    box("foot_front", (foot_w, foot_d, foot_h), (0, -D/2 + foot_d/2, foot_h/2), mat=mat_wood)
    box("foot_back", (foot_w, foot_d, foot_h), (0, D/2 - foot_d/2, foot_h/2), mat=mat_wood)
    box("bottom_shelf", (shelf_w, shelf_d, shelf_thick), (0, 0, foot_h + shelf_thick/2), mat=mat_wood)
    
    # Bevel base parts (segments=1 for low poly)
    for n in ["foot_front", "foot_back", "bottom_shelf"]:
        bevel(bpy.data.objects[n], 0.008, segments=1)
        smooth(bpy.data.objects[n])
    
    # --- POSTS ---
    post_objs = []
    for i, (x, y) in enumerate(corners):
        obj = box(f"post_{i}", (post_thick, post_thick, post_h), (x, y, foot_h + post_h/2), mat=mat_wood)
        post_objs.append(obj)
        bevel(obj, 0.006, segments=1)
        smooth(obj)
    
    # --- HORIZONTAL BEAMS ---
    beam_len_x = W - post_thick
    beam_len_y = D - post_thick
    
    for z_idx, z in enumerate(beam_heights):
        # Front/Back (along X)
        for side, y_pos in [("front", -py), ("back", py)]:
            obj = box(f"beam_x_{side}_{z_idx}", (beam_len_x, beam_thick, beam_thick), (0, y_pos, z), mat=mat_wood)
            bevel(obj, 0.004, segments=1); smooth(obj)
        # Left/Right (along Y)
        for side, x_pos in [("left", -px), ("right", px)]:
            obj = box(f"beam_y_{side}_{z_idx}", (beam_thick, beam_len_y, beam_thick), (x_pos, 0, z), mat=mat_wood)
            bevel(obj, 0.004, segments=1); smooth(obj)
    
    # --- METAL CORNER BANDS (L-Brackets) ---
    # 4 corners * 3 heights * 2 plates = 24 plates
    for z_idx, z in enumerate(beam_heights):
        for i, (x, y) in enumerate(corners):
            sx = 1 if x > 0 else -1
            sy = 1 if y > 0 else -1
            
            # Vertical plate (on post face Y)
            bx_v = x + sx * (post_thick/2 + band_thick/2)
            obj = box(f"band_v_{z_idx}_{i}", (band_thick, band_w, band_h), (bx_v, y, z), mat=mat_iron)
            smooth(obj)
            
            # Horizontal plate (on beam end X)
            by_h = y + sy * (post_thick/2 + band_thick/2)
            obj = box(f"band_h_{z_idx}_{i}", (band_w, band_thick, band_h), (x, by_h, z), mat=mat_iron)
            smooth(obj)
    
    # --- RIVETS (Low Poly Cubes) ---
    # 4 corners * 3 heights * 2 plates * 4 rivets = 96 rivets -> too many.
    # Reduce: 2 rivets per plate (corners of band). 4*3*2*2 = 48 rivets.
    rivet_count = 0
    rivet_size = 0.008
    for z_idx, z in enumerate(beam_heights):
        for i, (x, y) in enumerate(corners):
            sx = 1 if x > 0 else -1
            sy = 1 if y > 0 else -1
            
            bx_v = x + sx * (post_thick/2 + band_thick/2 + rivet_size/2)
            by_h = y + sy * (post_thick/2 + band_thick/2 + rivet_size/2)
            
            # Vertical band rivets (2 per band)
            for ry_off in [-band_w/3, band_w/3]:
                box(f"rivet_{rivet_count}", (rivet_size, rivet_size, rivet_size), (bx_v, y + ry_off, z), mat=mat_iron)
                rivet_count += 1
            # Horizontal band rivets (2 per band)
            for rx_off in [-band_w/3, band_w/3]:
                box(f"rivet_{rivet_count}", (rivet_size, rivet_size, rivet_size), (x + rx_off, by_h, z), mat=mat_iron)
                rivet_count += 1
    
    # --- DIAGONAL BRACES (Triangular Prisms) ---
    # 4 faces * 2 bays * 2 diagonals = 16 prisms
    # Profile: Right triangle legs = beam_thick
    tri_pts = [(0, 0), (beam_thick, 0), (0, beam_thick)] 
    
    z_levels = beam_heights
    bays = [(0, 1), (1, 2)]
    
    for bay_idx, (z_low_idx, z_high_idx) in enumerate(bays):
        z_low = z_levels[z_low_idx]
        z_high = z_levels[z_high_idx]
        z_cen = (z_low + z_high) / 2
        bay_h = z_high - z_low
        
        # Front/Back Faces (Y = +/- py) -> Diagonals in XZ plane
        # Vector: (2*px, bay_h)
        dx, dz = 2*px, bay_h
        length = math.sqrt(dx*dx + dz*dz)
        angle_y = math.degrees(math.atan2(dz, dx)) # Rot around Y
        
        # Front Face (Y = -py)
        # Prism extrudes along Z by default. We need it along the diagonal.
        # Rotate prism: First align extrusion (Z) to diagonal vector.
        # Diagonal vector in XZ: (dx, 0, dz).
        # Rotate around Y by angle_y.
        # Prism center at (0, -py, z_cen)
        obj = prism(f"brace_f1_{bay_idx}", tri_pts, length, (0, -py, z_cen), (0, angle_y, 0), mat=mat_wood)
        smooth(obj)
        obj = prism(f"brace_f2_{bay_idx}", tri_pts, length, (0, -py, z_cen), (0, -angle_y, 0), mat=mat_wood) # Other diagonal (-dx, dz) -> angle -angle_y
        smooth(obj)
        
        # Back Face (Y = +py) - Same geometry, flipped normal (or just same rotation works if winding order handled)
        # View from back, X is flipped. Diagonal (-dx, dz) corresponds to angle_y? 
        # Vector from left-bottom to right-top at back: (2px, bay_h) in local view (X right).
        # World X is same. So same angles.
        obj = prism(f"brace_b1_{bay_idx}", tri_pts, length, (0, py, z_cen), (0, angle_y, 0), mat=mat_wood)
        smooth(obj)
        obj = prism(f"brace_b2_{bay_idx}", tri_pts, length, (0, py, z_cen), (0, -angle_y, 0), mat=mat_wood)
        smooth(obj)
        
        # Left/Right Faces (X = +/- px) -> Diagonals in YZ plane
        # Vector: (2*py, bay_h)
        dx, dz = 2*py, bay_h
        length = math.sqrt(dx*dx + dz*dz)
        angle_x = math.degrees(math.atan2(dz, dx)) # Rot around X
        
        # Left Face (X = -px)
        # Rotate around X by angle_x
        obj = prism(f"brace_l1_{bay_idx}", tri_pts, length, (-px, 0, z_cen), (angle_x, 0, 0), mat=mat_wood)
        smooth(obj)
        obj = prism(f"brace_l2_{bay_idx}", tri_pts, length, (-px, 0, z_cen), (-angle_x, 0, 0), mat=mat_wood)
        smooth(obj)
        
        # Right Face (X = +px)
        obj = prism(f"brace_r1_{bay_idx}", tri_pts, length, (px, 0, z_cen), (angle_x, 0, 0), mat=mat_wood)
        smooth(obj)
        obj = prism(f"brace_r2_{bay_idx}", tri_pts, length, (px, 0, z_cen), (-angle_x, 0, 0), mat=mat_wood)
        smooth(obj)
    
    # --- FINIALS ---
    finial_base_r = 0.035
    finial_z = foot_h + post_h + finial_h/2
    for i, (x, y) in enumerate(corners):
        obj = cone(f"finial_{i}", finial_base_r, 0.0, finial_h, (x, y, finial_z), vertices=8, mat=mat_wood)
        smooth(obj)
    
    # --- TOP CROWN ---
    crown_h = 0.05
    crown_z = finial_z + finial_h/2 + crown_h/2
    crown_len_x = W - post_thick
    crown_len_y = D - post_thick
    crown_t = 0.035
    
    for name, dims, pos in [
        ("crown_f", (crown_len_x, crown_t, crown_h), (0, -py, crown_z)),
        ("crown_b", (crown_len_x, crown_t, crown_h), (0, py, crown_z)),
        ("crown_l", (crown_t, crown_len_y, crown_h), (-px, 0, crown_z)),
        ("crown_r", (crown_t, crown_len_y, crown_h), (px, 0, crown_z))
    ]:
        obj = box(name, dims, pos, mat=mat_wood)
        bevel(obj, 0.006, segments=1); smooth(obj)
    
    # Crown Ridge (Prism)
    ridge_w = 0.08
    ridge_h = 0.04
    ridge_len = crown_len_x - 0.1
    ridge_pts = [(-ridge_w/2, 0), (ridge_w/2, 0), (0, ridge_h)]
    obj = prism("crown_ridge", ridge_pts, ridge_len, (0, 0, crown_z + crown_h/2 + ridge_h/2), (0, 0, 90), mat=mat_wood)
    smooth(obj)
    # Ridge End Finials (Iron Cones)
    for x_sign in [-1, 1]:
        x = x_sign * ridge_len/2
        cone(f"crown_fin_{x_sign}", 0.02, 0.0, 0.04, (x, 0, crown_z + crown_h + 0.02), vertices=6, mat=mat_iron)
    
    # --- WEAPONS (Low Poly) ---
    # Sword 1: Left, Mid
    sw_x = -W/2 + post_thick + 0.12
    sw_z = z_beam_mid + 0.1
    box("sw1_b", (0.005, 0.03, 0.8), (sw_x, 0, sw_z + 0.38), (0, -15, 0), mat=mat_iron)
    box("sw1_g", (0.08, 0.006, 0.015), (sw_x, 0, sw_z + 0.04), (0, -15, 0), mat=mat_iron)
    cylinder("sw1_gr", 0.01, 0.14, (sw_x, 0, sw_z - 0.02), (0, -15, 0), vertices=6, mat=mat_wood)
    sphere("sw1_p", 0.015, (sw_x, 0, sw_z - 0.1), segments=6, rings=3, mat=mat_iron)
    
    # Sword 2: Right, Top
    sw_x = W/2 - post_thick - 0.12
    sw_z = z_beam_top + 0.1
    box("sw2_b", (0.005, 0.03, 0.75), (sw_x, 0, sw_z + 0.35), (0, 15, 0), mat=mat_iron)
    box("sw2_g", (0.07, 0.006, 0.015), (sw_x, 0, sw_z + 0.04), (0, 15, 0), mat=mat_iron)
    cylinder("sw2_gr", 0.01, 0.14, (sw_x, 0, sw_z - 0.02), (0, 15, 0), vertices=6, mat=mat_wood)
    sphere("sw2_p", 0.015, (sw_x, 0, sw_z - 0.1), segments=6, rings=3, mat=mat_iron)
    
    # Axe 1: Front-Left, Mid
    ax_x, ax_y = -0.22, -D/2 + post_thick + 0.06
    ax_z = z_beam_mid + 0.1
    cylinder("ax1_h", 0.015, 0.6, (ax_x, ax_y, ax_z + 0.28), (15, 0, -15), vertices=6, mat=mat_wood)
    head_pts = [(0, -0.06), (0.09, -0.01), (0.09, 0.01), (0, 0.06)]
    prism("ax1_hd", head_pts, 0.03, (ax_x + 0.045, ax_y, ax_z + 0.6), (15, 0, -15), mat=mat_iron)
    cone("ax1_sp", 0.01, 0.0, 0.035, (ax_x - 0.01, ax_y, ax_z + 0.6), (15, 0, -15), vertices=5, mat=mat_iron)
    
    # Axe 2: Back-Right, Top
    ax_x, ax_y = 0.22, D/2 - post_thick - 0.06
    ax_z = z_beam_top + 0.1
    cylinder("ax2_h", 0.015, 0.55, (ax_x, ax_y, ax_z + 0.25), (-15, 0, 15), vertices=6, mat=mat_wood)
    prism("ax2_hd", head_pts, 0.03, (ax_x - 0.045, ax_y, ax_z + 0.55), (-15, 0, 15), mat=mat_iron)
    cone("ax2_sp", 0.01, 0.0, 0.035, (ax_x + 0.01, ax_y, ax_z + 0.55), (-15, 0, 15), vertices=5, mat=mat_iron)
    
    # Hammer: Center-Front, Low
    hm_x, hm_y = 0.0, -0.05
    hm_z = z_beam_bot + 0.15
    cylinder("hm_h", 0.018, 0.5, (hm_x, hm_y, hm_z + 0.23), (10, 0, 0), vertices=6, mat=mat_wood)
    box("hm_hd", (0.1, 0.04, 0.04), (hm_x, hm_y, hm_z + 0.5), (10, 0, 0), mat=mat_iron)
    
    # --- WOOD CRACKS (Thin Boxes) ---
    for i, (x, y) in enumerate(corners):
        for c in range(2): # Reduced to 2 per post
            cz = foot_h + rng.uniform(0.4, post_h - 0.4)
            cw = rng.uniform(0.001, 0.002)
            ch = rng.uniform(0.05, 0.1)
            if rng.random() < 0.5:
                fx = x + (post_thick/2 + cw/2) * (1 if rng.random()<0.5 else -1)
                box(f"crk_{i}_{c}", (cw, post_thick, ch), (fx, y, cz), mat=mat_wood)
            else:
                fy = y + (post_thick/2 + cw/2) * (1 if rng.random()<0.5 else -1)
                box(f"crk_{i}_{c}", (post_thick, cw, ch), (x, fy, cz), mat=mat_wood)
    
    # Final Smooth pass for Iron (already smooth per creation)
    # Ensure no double vertices issues - helper handles mesh creation.