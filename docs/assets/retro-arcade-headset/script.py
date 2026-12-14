def build():
    import math
    
    # Materials
    MAT_PLASTIC = "abs_plastic"
    MAT_FOAM = "foam_cushion"
    MAT_CHROME = "chrome_metal"
    
    # Dimensions
    # Headband: Arch (Torus standing up)
    HB_MAJOR = 0.10       # Radius of arch (width 0.2)
    HB_MINOR = 0.012      # Thickness of band
    HB_CENTER_Z = 0.12    # Vertical center of arch (sides at this height)
    
    # Ear Cups (Cylinders along X axis, facing inward)
    CUP_R = 0.05          # Radius 0.05 -> Diam 0.1
    CUP_DEPTH = 0.03      # Thickness along X
    CUP_X = HB_MAJOR      # X position at sides of arch
    CUP_Z = HB_CENTER_Z   # Z position at sides of arch
    
    # Ear Cushions (Toruses in YZ plane, fitting cup rims)
    CUSH_MAJOR = 0.05     # Matches cup radius
    CUSH_MINOR = 0.015    # Cushion thickness
    # Inner face of cups: Left cup center -CUP_X, depth CUP_DEPTH -> inner face at -CUP_X + CUP_DEPTH/2
    CUSH_X_L = -CUP_X + CUP_DEPTH / 2
    CUSH_X_R = CUP_X - CUP_DEPTH / 2
    
    # Headband Padding (Box on top of arch)
    PAD_W = 0.12          # Width along X
    PAD_D = 0.04          # Depth along Y
    PAD_H = 0.02          # Height along Z
    # Top of arch tube: HB_CENTER_Z + HB_MAJOR + HB_MINOR
    PAD_Z = HB_CENTER_Z + HB_MAJOR + HB_MINOR + PAD_H / 2
    
    # Microphone Boom (from left side, forward +Y)
    BOOM_R = 0.003
    BOOM_LEN = 0.15
    BOOM_START_X = -CUP_X - HB_MINOR * 0.5  # Slightly outboard of left cup
    BOOM_START_Y = 0.0
    BOOM_START_Z = CUP_Z - 0.01             # Slightly below cup center
    BOOM_END_X = BOOM_START_X
    BOOM_END_Y = BOOM_LEN
    BOOM_END_Z = BOOM_START_Z
    
    # Microphone Head (Cone at boom end)
    MIC_DEPTH = 0.02
    MIC_R1 = 0.01
    MIC_R2 = 0.002
    # Cone center: tip at BOOM_END, axis +Y. Center = Tip - (0, MIC_DEPTH/2, 0)
    MIC_CX = BOOM_END_X
    MIC_CY = BOOM_END_Y - MIC_DEPTH / 2
    MIC_CZ = BOOM_END_Z
    
    # Sliders (on headband sides, at tube center)
    SLIDER_SIZE = (0.02, 0.03, 0.01)
    SLIDER_X = CUP_X
    SLIDER_Z = CUP_Z
    
    # Cable (exiting left cup bottom -Z, backward -Y)
    CABLE_R = 0.002
    CABLE_START_X = -CUP_X
    CABLE_START_Y = 0.0
    CABLE_START_Z = CUP_Z - CUP_R  # Bottom of cup cylinder
    CABLE_END_X = CABLE_START_X
    CABLE_END_Y = -0.05
    CABLE_END_Z = -0.10
    
    # --- Headband (Arch: Torus rotated 90 deg on X) ---
    # Major radius HB_MAJOR, Minor HB_MINOR. Rot (90,0,0) puts circle in XZ plane (Z up).
    hb = torus("headband", HB_MAJOR, HB_MINOR, (0, 0, HB_CENTER_Z), (90, 0, 0),
               major_seg=32, minor_seg=12, mat=MAT_PLASTIC)
    bevel(hb, 0.003)
    smooth(hb)
    
    # --- Ear Cups (Left & Right) ---
    # Cylinder axis Z by default. Rot (0, -90, 0) aligns Z to +X. Rot (0, 90, 0) aligns Z to -X.
    # Left Cup at -X, facing +X (inward) -> Rot (0, -90, 0)
    # Right Cup at +X, facing -X (inward) -> Rot (0, 90, 0)
    cup_l = cylinder("cup_L", CUP_R, CUP_DEPTH, (-CUP_X, 0, CUP_Z), (0, -90, 0),
                     vertices=16, mat=MAT_PLASTIC)
    bevel(cup_l, 0.003)
    smooth(cup_l)
    
    cup_r = cylinder("cup_R", CUP_R, CUP_DEPTH, (CUP_X, 0, CUP_Z), (0, 90, 0),
                     vertices=16, mat=MAT_PLASTIC)
    bevel(cup_r, 0.003)
    smooth(cup_r)
    
    # --- Ear Cushions (Toruses in YZ plane -> Rot (0, 90, 0)) ---
    # Left cushion at inner face of left cup (CUSH_X_L)
    cush_l = torus("cushion_L", CUSH_MAJOR, CUSH_MINOR, (CUSH_X_L, 0, CUP_Z), (0, 90, 0),
                   major_seg=24, minor_seg=8, mat=MAT_FOAM)
    bevel(cush_l, 0.002)
    smooth(cush_l)
    
    # Right cushion at inner face of right cup (CUSH_X_R)
    cush_r = torus("cushion_R", CUSH_MAJOR, CUSH_MINOR, (CUSH_X_R, 0, CUP_Z), (0, 90, 0),
                   major_seg=24, minor_seg=8, mat=MAT_FOAM)
    bevel(cush_r, 0.002)
    smooth(cush_r)
    
    # --- Headband Padding ---
    pad = box("headband_pad", (PAD_W, PAD_D, PAD_H), (0, 0, PAD_Z), (0, 0, 0), mat=MAT_FOAM)
    bevel(pad, 0.004)
    smooth(pad)
    
    # --- Microphone Boom (Cylinder along +Y) ---
    # Cylinder axis Z. Rot (90, 0, 0) aligns Z to +Y.
    boom_mx = (BOOM_START_X + BOOM_END_X) / 2
    boom_my = (BOOM_START_Y + BOOM_END_Y) / 2
    boom_mz = (BOOM_START_Z + BOOM_END_Z) / 2
    boom = cylinder("mic_boom", BOOM_R, BOOM_LEN, (boom_mx, boom_my, boom_mz), (90, 0, 0),
                    vertices=8, mat=MAT_PLASTIC)
    smooth(boom)
    
    # --- Microphone Head (Cone along +Y) ---
    # Cone axis Z. Rot (90, 0, 0) aligns Z to +Y (tip forward).
    mic = cone("mic_head", MIC_R1, MIC_R2, MIC_DEPTH, (MIC_CX, MIC_CY, MIC_CZ), (90, 0, 0),
               vertices=8, mat=MAT_CHROME)
    smooth(mic)
    
    # --- Sliders (Left & Right) ---
    for side, x in [("L", -SLIDER_X), ("R", SLIDER_X)]:
        slider = box(f"slider_{side}", SLIDER_SIZE, (x, 0, SLIDER_Z), (0, 0, 0), mat=MAT_CHROME)
        bevel(slider, 0.002)
        smooth(slider)
    
    # --- Cable (Cylinder along vector) ---
    cvx = CABLE_END_X - CABLE_START_X
    cvy = CABLE_END_Y - CABLE_START_Y
    cvz = CABLE_END_Z - CABLE_START_Z
    cable_len = math.sqrt(cvx*cvx + cvy*cvy + cvz*cvz)
    cmx = CABLE_START_X + cvx / 2
    cmy = CABLE_START_Y + cvy / 2
    cmz = CABLE_START_Z + cvz / 2
    # Align cylinder Z to vector (cvx, cvy, cvz)
    # Yaw around Z (XY plane), Pitch around Y (from Z)
    cyaw = math.degrees(math.atan2(cvy, cvx))
    cpitch = math.degrees(math.acos(cvz / cable_len)) if cable_len > 0 else 0
    # Rot order: Y (pitch) then Z (yaw) -> (0, pitch, yaw)
    cable_rot = (0, cpitch, cyaw)
    cable = cylinder("cable", CABLE_R, cable_len, (cmx, cmy, cmz), cable_rot,
                     vertices=6, mat=MAT_PLASTIC)
    smooth(cable)