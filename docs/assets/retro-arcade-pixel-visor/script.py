def build():
    import math

    # --- Parameters (Spec: 0.25 x 0.15 x 0.12) ---
    # Target visual ratio 3:1 (Width:Height) -> Frame Height ~0.083
    FW = 0.25       # Frame Outer Width (X)
    FD = 0.15       # Frame Depth (Y)
    FH_TARGET = FW / 3.0  # ~0.0833 Target Frame Height for 3:1 silhouette
    FT = 0.015      # Frame Wall Thickness
    CR = 0.02       # Corner Radius
    NB_MAJOR = 0.03 # Nose Bridge Dip Half-Width (Major Radius)
    NB_MINOR = FT / 2.0   # Nose Bridge Tube Radius (Minor Radius)
    DIP_EXTRA_Z = 0.018   # How much lower the nose dip goes below frame bottom
    
    # Derived Layout
    HW = FW / 2.0
    HD = FD / 2.0
    # Frame vertical center at Z=0. Top at +FH_TARGET/2, Bottom at -FH_TARGET/2
    F_TOP_Z = FH_TARGET / 2.0
    F_BOT_Z = -FH_TARGET / 2.0
    DIP_BOT_Z = F_BOT_Z - DIP_EXTRA_Z # Bottom of the nose dip curve
    
    # Inner dimensions for lens
    IW = FW - 2 * FT
    IH = FH_TARGET - 2 * FT
    
    # Materials
    MAT_FRAME = "frame"
    MAT_LENS = "lens"

    # --- 1. Top Bar ---
    # Spans between corner centers (-HW+CR to HW-CR)
    top_w = FW - 2 * CR
    top_z = F_TOP_Z - FT / 2.0
    top = box("frame_top", size=(top_w, FD, FT), loc=(0, 0, top_z), mat=MAT_FRAME)
    bevel(top, 0.012) # Rounds ends (corners) and front/back edges
    smooth(top)

    # --- 2. Side Bars (Left & Right) ---
    # Vertical span between top/bottom bar inner edges
    side_h = (F_TOP_Z - FT/2) - (F_BOT_Z + FT/2)
    side_x = HW - FT / 2.0
    side_z = 0.0 # Centered vertically on frame center
    
    side_l = box("frame_side_l", size=(FT, FD, side_h), loc=(-side_x, 0, side_z), mat=MAT_FRAME)
    bevel(side_l, 0.012)
    smooth(side_l)
    
    side_r = box("frame_side_r", size=(FT, FD, side_h), loc=(side_x, 0, side_z), mat=MAT_FRAME)
    bevel(side_r, 0.012)
    smooth(side_r)

    # --- 3. Bottom Bars (Left & Right Horizontal) ---
    # Split by nose bridge dip. Horizontal bars connect side bars to nose dip.
    # Horizontal bar starts at corner center (-HW+CR) ends at dip start (-NB_MAJOR)
    bot_hz = F_BOT_Z + FT / 2.0
    bot_w = (HW - CR) - NB_MAJOR # Length from corner to dip
    
    # Left Bottom
    bot_l_x = (-(HW - CR) - NB_MAJOR) / 2.0
    bot_l = box("frame_bot_l", size=(bot_w, FD, FT), loc=(bot_l_x, 0, bot_hz), mat=MAT_FRAME)
    bevel(bot_l, 0.012)
    smooth(bot_l)
    
    # Right Bottom
    bot_r_x = -bot_l_x
    bot_r = box("frame_bot_r", size=(bot_w, FD, FT), loc=(bot_r_x, 0, bot_hz), mat=MAT_FRAME)
    bevel(bot_r, 0.012)
    smooth(bot_r)

    # --- 4. Nose Bridge Dip (Torus dipping down) ---
    # Major=NB_MAJOR, Minor=NB_MINOR. Rot (90,0,0) -> Circle in XZ plane.
    # Center at X=0, Z = DIP_BOT_Z + NB_MINOR (so bottom of torus touches DIP_BOT_Z)
    bridge_z = DIP_BOT_Z + NB_MINOR
    bridge = torus("nose_bridge", major=NB_MAJOR, minor=NB_MINOR, 
                   loc=(0, 0, bridge_z), rot=(90, 0, 0),
                   major_seg=24, minor_seg=8, mat=MAT_FRAME)
    smooth(bridge)
    bevel(bridge, 0.005)

    # --- 5. Side Arm (Left Only - Short Stub) ---
    ARM_R = 0.015
    ARM_LEN = 0.035
    # Attached to left side bar center (-side_x, 0, 0), extends along -X
    arm_l_loc_x = -side_x - ARM_LEN / 2.0
    arm_l = cylinder("arm_l", radius=ARM_R, depth=ARM_LEN, 
                     loc=(arm_l_loc_x, 0, 0), rot=(0, 90, 0), vertices=12, mat=MAT_FRAME)
    smooth(arm_l)
    bevel(arm_l, 0.008)

    # --- 6. Lens (Rectangular, Recessed, Slightly Right) ---
    LENS_W = IW * 0.9
    LENS_H = IH * 0.9
    LENS_D = 0.004
    # Recess 0.005m behind front face (Front face at Y = -HD)
    lens_y = -HD + 0.005 + LENS_D / 2.0
    lens_x = 0.01 # Slightly right
    lens = box("lens", size=(LENS_W, LENS_D, LENS_H), 
               loc=(lens_x, lens_y, 0), mat=MAT_LENS)
    smooth(lens)
    bevel(lens, 0.0015) # Sharp but slightly rounded edge catch

    # --- 7. Pixel Decal Strip (Top Front Edge) ---
    STRIP_W = FW * 0.7
    STRIP_D = 0.001
    STRIP_H = 0.005
    # On front face (Y = -HD), top of top bar (Z = F_TOP_Z - FT/2 + STRIP_H/2)
    strip_z = F_TOP_Z - FT/2.0 + STRIP_H/2.0
    strip = box("pixel_strip", size=(STRIP_W, STRIP_D, STRIP_H), 
                loc=(0, -HD - STRIP_D/2.0, strip_z), mat=MAT_FRAME)
    smooth(strip)

    # --- 8. Corner Bolts (4 on Front Face) ---
    BOLT_S = 0.006
    BOLT_D = 0.006
    # Front face Y = -HD. Bolt protrudes forward.
    bolt_y = -HD - BOLT_D / 2.0
    # X at side bar centers (+/- side_x). Z at top/bottom bar centers (+/- (F_TOP_Z - FT/2))
    bolt_x = side_x
    bolt_z = F_TOP_Z - FT/2.0
    
    for bx, bz, name in [
        (-bolt_x, bolt_z, "bolt_tl"),
        (bolt_x, bolt_z, "bolt_tr"),
        (-bolt_x, -bolt_z, "bolt_bl"),
        (bolt_x, -bolt_z, "bolt_br")
    ]:
        bolt = box(name, size=(BOLT_S, BOLT_D, BOLT_S), loc=(bx, bolt_y, bz), mat=MAT_FRAME)
        smooth(bolt)
        bevel(bolt, 0.002)