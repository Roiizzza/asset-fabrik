import math
import random

def build():
    # --- Dimensions & Parameters ---
    POST_W = 0.12
    POST_D = 0.12
    POST_H = 2.6
    FINIAL_H = 0.2
    TOTAL_H = POST_H + FINIAL_H  # 2.8
    
    ARM_Z = POST_H / 2.0  # 1.3
    ARM_THICK = 0.06      # Z thickness (extrusion depth)
    ARM_WIDTH = 0.12      # Y width (shaft width)
    ARM_START_X = POST_W / 2.0  # 0.06
    # Target: Arm length = 2.5 * Post Width = 0.3. Tip at 0.3. Arrow tip extends further.
    ARM_TIP_X = 0.30      
    ARROW_TIP_LEN = 0.05
    ARROW_WIDE = 0.15     # Width at arrow wings
    
    BRACKET_THICK = 0.03  # X depth
    BRACKET_W = 0.16      # Y width
    BRACKET_H = 0.16      # Z height
    
    HANGER_R = 0.008
    HANGER_DROP = 0.35
    HOOK_BEND_R = 0.04
    HOOK_OUT = 0.12
    
    # Base Fitting (Lower third ~ Z=1.0)
    FIT_Z = POST_H * 0.38  # ~1.0
    FIT_THICK = 0.02
    FIT_W = 0.10
    FIT_H = 0.15
    FIT_Y = -POST_D / 2.0 - FIT_THICK / 2.0  # Front face
    
    # Bands (Remove bottom one at 0.15, keep two higher up)
    BAND_ZS = [0.6, 2.1] 
    BAND_MAJOR = 0.09  # Radius ~ Post_W/2 * 1.5
    BAND_MINOR = 0.01
    
    RIVET_R = 0.006
    RIVET_SEG = 6
    
    rand = random.Random(1)
    
    # --- Materials ---
    MAT_WOOD = "oak_wood"
    MAT_IRON = "wrought_iron"
    
    # --- 1. Central Post (Oak) - Rectangular Prism ---
    post = box("post", (POST_W, POST_D, POST_H), (0, 0, POST_H / 2), mat=MAT_WOOD)
    bevel(post, 0.015)
    
    # --- 2. Finial / Pyramid Top (Iron) - 4-sided Pyramid ---
    # Base radius slightly larger than post half-diagonal
    finial_base_r = (POST_W * 1.414) / 2 * 1.1
    finial = cone("finial", finial_base_r, 0, FINIAL_H, (0, 0, POST_H + FINIAL_H / 2), vertices=4, mat=MAT_IRON)
    bevel(finial, 0.01)
    smooth(finial, True)
    
    # --- 3. Sign Arms (Oak) - Prism with Arrow Tips ---
    # Left Arm (Negative X)
    # Shaft: x=-ARM_START_X to -ARM_TIP_X, y=+/-ARM_WIDTH/2
    # Arrow: x=-ARM_TIP_X to -(ARM_TIP_X+ARROW_TIP_LEN), widens to ARROW_WIDE at mid, tip at end
    pts_left = [
        (-ARM_START_X, -ARM_WIDTH/2), (-ARM_START_X, ARM_WIDTH/2),
        (-ARM_TIP_X, ARM_WIDTH/2), 
        (-ARM_TIP_X - ARROW_TIP_LEN/2, ARROW_WIDE),
        (-ARM_TIP_X - ARROW_TIP_LEN, 0),
        (-ARM_TIP_X - ARROW_TIP_LEN/2, -ARROW_WIDE), 
        (-ARM_TIP_X, -ARM_WIDTH/2)
    ]
    arm_l = prism("arm_left", pts_left, ARM_THICK, (0, 0, ARM_Z), mat=MAT_WOOD)
    bevel(arm_l, 0.01)
    
    # Right Arm (Positive X) - Mirror X
    pts_right = [(-x, y) for x, y in pts_left]
    arm_r = prism("arm_right", pts_right, ARM_THICK, (0, 0, ARM_Z), mat=MAT_WOOD)
    bevel(arm_r, 0.01)
    
    # --- 4. Brackets (Iron) - Rectangular Plates ---
    # Left Bracket at x=-ARM_START_X
    br_l = box("bracket_left", (BRACKET_THICK, BRACKET_W, BRACKET_H), 
               (-ARM_START_X, 0, ARM_Z), mat=MAT_IRON)
    bevel(br_l, 0.005)
    smooth(br_l, True)
    
    # Right Bracket
    br_r = box("bracket_right", (BRACKET_THICK, BRACKET_W, BRACKET_H), 
               (ARM_START_X, 0, ARM_Z), mat=MAT_IRON)
    bevel(br_r, 0.005)
    smooth(br_r, True)
    
    # --- 5. Hangers (Iron) ---
    # Left: Straight Hook (Vertical down with small J-bend at bottom) at Left Arm Tip
    hanger_l_x = -ARM_TIP_X - ARROW_TIP_LEN  # Tip of arrow
    # Vertical Rod
    h_l_vert = cylinder("hanger_left_vert", HANGER_R, HANGER_DROP - HOOK_BEND_R, 
                        (hanger_l_x, 0, ARM_Z - (HANGER_DROP - HOOK_BEND_R)/2), vertices=8, mat=MAT_IRON)
    smooth(h_l_vert, True)
    # Bend (Quarter Torus in YZ plane, bending towards -Y)
    bend_z_l = ARM_Z - HANGER_DROP + HOOK_BEND_R
    h_l_bend = torus("hanger_left_bend", HOOK_BEND_R, HANGER_R, 
                     (hanger_l_x, -HOOK_BEND_R, bend_z_l), (90, 0, 0), major_seg=8, minor_seg=6, mat=MAT_IRON)
    smooth(h_l_bend, True)
    # Small horizontal tip
    h_l_horiz = cylinder("hanger_left_horiz", HANGER_R, HOOK_BEND_R, 
                         (hanger_l_x, -HOOK_BEND_R - HOOK_BEND_R/2, bend_z_l), (0, 0, 90), vertices=8, mat=MAT_IRON)
    smooth(h_l_horiz, True)
    
    # Right: Curved Hook (J-Hook: Vertical down, bend forward, horizontal out) at Right Arm Tip
    hanger_r_x = ARM_TIP_X + ARROW_TIP_LEN
    # Vertical part
    hv_r = cylinder("hanger_right_vert", HANGER_R, HANGER_DROP - HOOK_OUT - HOOK_BEND_R, 
                    (hanger_r_x, 0, ARM_Z - (HANGER_DROP - HOOK_OUT - HOOK_BEND_R)/2), vertices=8, mat=MAT_IRON)
    smooth(hv_r, True)
    # Bend (Quarter Torus in YZ plane)
    bend_z_r = ARM_Z - HANGER_DROP + HOOK_OUT + HOOK_BEND_R
    h_bend = torus("hanger_right_bend", HOOK_BEND_R, HANGER_R, 
                   (hanger_r_x, -HOOK_BEND_R, bend_z_r), (90, 0, 0), major_seg=8, minor_seg=6, mat=MAT_IRON)
    smooth(h_bend, True)
    # Horizontal part (along -Y)
    hy_r = cylinder("hanger_right_horiz", HANGER_R, HOOK_OUT, 
                    (hanger_r_x, -HOOK_BEND_R - HOOK_OUT/2, bend_z_r), (0, 0, 90), vertices=8, mat=MAT_IRON)
    smooth(hy_r, True)
    
    # --- 6. Base Fitting (Iron) - Rectangular Plate with 2 Rivets, Front Face, Lower Third ---
    bf = box("base_fitting", (FIT_W, FIT_THICK, FIT_H), (0, FIT_Y, FIT_Z), mat=MAT_IRON)
    bevel(bf, 0.005)
    smooth(bf, True)
    
    # --- 7. Iron Bands (Iron) - Two bands only ---
    for i, z in enumerate(BAND_ZS):
        band = torus(f"band_{i}", BAND_MAJOR, BAND_MINOR, (0, 0, z), vertices=16, mat=MAT_IRON)
        smooth(band, True)
    
    # --- 8. Rivets (Iron) Helper ---
    def add_rivet(name, loc):
        r = sphere(name, RIVET_R, loc, segments=RIVET_SEG, rings=4, mat=MAT_IRON)
        smooth(r, True)
        return r
    
    # Bracket Rivets (4 per bracket: Front/Back, Top/Bottom)
    by_off = BRACKET_W / 2
    bz_off = BRACKET_H / 2
    bx_off = BRACKET_THICK / 2
    # Left Bracket (x = -ARM_START_X). Front face x = -ARM_START_X - bx_off. Back x = -ARM_START_X + bx_off.
    for side in (-1, 1): # y
        for vert in (-1, 1): # z
            add_rivet(f"rivet_br_l_{side}_{vert}", 
                      (-ARM_START_X - bx_off, side * by_off, ARM_Z + vert * bz_off))
            add_rivet(f"rivet_br_r_{side}_{vert}", 
                      (ARM_START_X + bx_off, side * by_off, ARM_Z + vert * bz_off))
    
    # Base Fitting Rivets (2 on front face)
    # Front face y = FIT_Y - FIT_THICK/2? No, box center is FIT_Y. Front face is FIT_Y - FIT_THICK/2.
    bf_front_y = FIT_Y - FIT_THICK / 2
    add_rivet("rivet_bf_1", (-FIT_W/3, bf_front_y, FIT_Z + FIT_H/3))
    add_rivet("rivet_bf_2", (FIT_W/3, bf_front_y, FIT_Z - FIT_H/3))
    
    # Band Rivets (4 per band: Front, Back, Left, Right)
    for i, z in enumerate(BAND_ZS):
        add_rivet(f"rivet_band_{i}_f", (0, -BAND_MAJOR, z))
        add_rivet(f"rivet_band_{i}_b", (0, BAND_MAJOR, z))
        add_rivet(f"rivet_band_{i}_l", (-BAND_MAJOR, 0, z))
        add_rivet(f"rivet_band_{i}_r", (BAND_MAJOR, 0, z))
        
    # Hanger Rivets (at attachment to arm tip)
    add_rivet("rivet_hanger_l", (hanger_l_x, 0, ARM_Z + HANGER_R))
    add_rivet("rivet_hanger_r", (hanger_r_x, 0, ARM_Z + HANGER_R))
    
    # Finial Base Rivets (4 around base of pyramid)
    finial_base_z = POST_H
    for angle in [0, 90, 180, 270]:
        rad = math.radians(angle)
        add_rivet(f"rivet_finial_{angle}", (finial_base_r * 0.7 * math.cos(rad), finial_base_r * 0.7 * math.sin(rad), finial_base_z))