def build():
    import math
    
    # Dimensions
    H = 2.2
    R_COL = 0.18
    R_FLANGE = 0.30
    R_STRUT = 0.30
    R_INNER = 0.12
    FLANGE_H = 0.1
    STRUT_W = 0.04
    RING_H = 0.04
    
    # Central Column
    col = cylinder("core_column", R_COL, H, (0,0,0), (0,0,0), vertices=12, mat="dark_metal_frame")
    
    # Top & Bottom Flanges
    fl_bottom = cylinder("flange_bottom", R_FLANGE, FLANGE_H, (0,0,-H/2 + FLANGE_H/2), (0,0,0), vertices=12, mat="dark_metal_frame")
    fl_top = cylinder("flange_top", R_FLANGE, FLANGE_H, (0,0,H/2 - FLANGE_H/2), (0,0,0), vertices=12, mat="dark_metal_frame")
    
    # Outer Cage Struts (8 vertical boxes)
    strut_h = H - FLANGE_H
    for i in range(8):
        ang = math.radians(i * 45)
        x = R_STRUT * math.cos(ang)
        y = R_STRUT * math.sin(ang)
        # Box centered at 0,0,0 with size (w,w,h), rotated around Z
        box(f"strut_{i}", (STRUT_W, STRUT_W, strut_h), (x, y, 0), (0,0,math.degrees(ang)), mat="dark_metal_frame")
    
    # Horizontal Rings at 1/3 and 2/3 height (connecting struts)
    ring_z = [-H/3, H/3]
    chord = 2 * R_STRUT * math.sin(math.pi/8) # distance between strut centers
    for ri, z in enumerate(ring_z):
        for i in range(8):
            ang = math.radians(i * 45 + 22.5) # midpoint between struts
            x = R_STRUT * math.cos(ang)
            y = R_STRUT * math.sin(ang)
            box(f"hring_{ri}_{i}", (chord, STRUT_W, RING_H), (x, y, z), (0,0,math.degrees(ang)), mat="accent_trim")
    
    # Inner Energy Tube
    inner = cylinder("energy_tube", R_INNER, H - 0.2, (0,0,0), (0,0,0), vertices=12, mat="energy_glass")
    
    # Glowing Rings (Torus) around energy tube
    ring_zs = [-0.8, -0.4, 0.0, 0.4, 0.8]
    for i, z in enumerate(ring_zs):
        torus(f"glow_ring_{i}", R_INNER, 0.015, (0,0,z), (90,0,0), major_seg=12, minor_seg=4, mat="energy_glass")
    
    # Coolant Ports on lower flange (cones pointing down)
    for i in range(6):
        ang = math.radians(i * 60)
        x = 0.22 * math.cos(ang)
        y = 0.22 * math.sin(ang)
        # Base at flange bottom face (z = -H/2), pointing down (-Z) -> rot 180 on X
        cone(f"port_{i}", 0.025, 0.0, 0.08, (x, y, -H/2), (180,0,math.degrees(ang)), vertices=8, mat="accent_trim")
    
    # Smooth shading for glass
    smooth(inner, True)
    for i in range(len(ring_zs)):
        smooth(bpy.data.objects.get(f"glow_ring_{i}"), True)