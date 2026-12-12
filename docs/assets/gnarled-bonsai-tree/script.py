import math
import random

def build():
    # --- Base (Stone Puck) ---
    base_h = 0.03
    base_r = 0.175
    base = cylinder("base", base_r, base_h, (0, 0, base_h / 2), (0, 0, 0), vertices=16, mat="stone_base")
    bevel(base, width=0.005, segments=2)
    smooth(base, True)

    # --- Trunk (Stacked Cones for Twist) ---
    trunk_mat = "bark"
    v_trunk = 8  # Low poly segments
    current_z = base_h
    # Segment 1
    c1 = cone("trunk_1", 0.035, 0.028, 0.09, (0, 0, current_z + 0.045), (0, 0, 0), vertices=v_trunk, mat=trunk_mat)
    current_z += 0.09
    # Segment 2 (Twist)
    c2 = cone("trunk_2", 0.028, 0.020, 0.09, (0, 0, current_z + 0.045), (15, 0, 25), vertices=v_trunk, mat=trunk_mat)
    current_z += 0.09
    # Segment 3 (Twist back)
    c3 = cone("trunk_3", 0.020, 0.014, 0.07, (0, 0, current_z + 0.035), (-20, 0, -30), vertices=v_trunk, mat=trunk_mat)
    current_z += 0.07
    # Segment 4 (Top taper)
    c4 = cone("trunk_4", 0.014, 0.006, 0.05, (0, 0, current_z + 0.025), (10, 0, 15), vertices=v_trunk, mat=trunk_mat)
    trunk_top_z = current_z + 0.05

    for obj in [c1, c2, c3, c4]:
        smooth(obj, True)

    # --- Main Branches ---
    branch_mat = "bark"
    v_branch = 6
    
    # Branch 1: Low, thick, sharp angle
    b1_len = 0.14
    b1_r = 0.011
    b1_attach_z = base_h + 0.08
    # Start near trunk surface, angle out
    b1_loc = (0.025, 0, b1_attach_z + b1_len * 0.3)
    b1_rot = (60, 0, -45) # Pitch, Roll, Yaw
    b1 = cylinder("branch_1", b1_r, b1_len, b1_loc, b1_rot, vertices=v_branch, mat=branch_mat)
    smooth(b1, True)

    # Branch 2: Mid, thinner, opposite side
    b2_len = 0.12
    b2_r = 0.008
    b2_attach_z = base_h + 0.18
    b2_loc = (-0.018, 0.01, b2_attach_z + b2_len * 0.4)
    b2_rot = (-55, 0, 130)
    b2 = cylinder("branch_2", b2_r, b2_len, b2_loc, b2_rot, vertices=v_branch, mat=branch_mat)
    smooth(b2, True)

    # Branch 3: High, small
    b3_len = 0.10
    b3_r = 0.006
    b3_attach_z = trunk_top_z - 0.05
    b3_loc = (0.005, -0.012, b3_attach_z + b3_len * 0.5)
    b3_rot = (70, 0, -100)
    b3 = cylinder("branch_3", b3_r, b3_len, b3_loc, b3_rot, vertices=v_branch, mat=branch_mat)
    smooth(b3, True)

    # --- Foliage Mass (Single Icosphere) ---
    foliage_mat = "foliage"
    # Radius ~0.13, scaled non-uniformly. Flatten bottom (scale_z < 1)
    # Target height ~0.5. Trunk top ~0.33. Foliage center ~0.42. Radius_z ~0.09.
    foliage_r = 0.13
    foliage_scale = (1.15, 1.15, 0.7)
    foliage_center_z = trunk_top_z + (foliage_r * foliage_scale[2]) - 0.02 # Slight overlap
    
    foliage = sphere("foliage", foliage_r, (0, 0, foliage_center_z), (0, 0, 0), 
                     segments=12, rings=8, scale=foliage_scale, mat=foliage_mat)
    smooth(foliage, True)