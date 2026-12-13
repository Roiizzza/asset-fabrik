def build():
    # Materials: "stone", "wood", "iron" (from SPEC)
    
    # --- Tower Shaft (4x4x10) ---
    shaft = box("shaft", (4.0, 4.0, 10.0), (0.0, 0.0, 5.0), mat="stone")
    bevel(shaft, 0.05, 2)

    # --- Parapet Base (4x4x1) at Z=10..11 ---
    parapet_base = box("parapet_base", (4.0, 4.0, 1.0), (0.0, 0.0, 10.5), mat="stone")
    bevel(parapet_base, 0.03, 2)

    # --- Merlons (Crenellations) 1x1x1 on top of parapet (Z=11..12) ---
    merlon_h = 1.0
    merlon_z = 11.5
    # 8 merlons: 4 corners + 4 mid-sides
    merlon_pos = [
        (-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5),  # corners
        (0.0, -1.5), (0.0, 1.5), (-1.5, 0.0), (1.5, 0.0)     # mid-sides
    ]
    merlons = []
    for i, (x, y) in enumerate(merlon_pos):
        m = box(f"merlon_{i}", (1.0, 1.0, merlon_h), (x, y, merlon_z), mat="stone")
        merlons.append(m)
        bevel(m, 0.02, 2)

    # --- Wooden Door (1x0.15x2) on +Y face ---
    door = box("door", (1.0, 0.15, 2.0), (0.0, 2.075, 1.0), mat="wood")
    bevel(door, 0.02, 2)

    # --- Iron Bands (Tori) at 3 heights (3m, 6m, 9m) ---
    band_major_r = 2.05  # slightly larger than half-width (2.0)
    band_minor_r = 0.05  # thin band thickness
    band_heights = [3.0, 6.0, 9.0]
    for i, z in enumerate(band_heights):
        # Torus lies flat in XY plane (horizontal) with rotation (0,0,0)
        b = torus(f"band_{i}", band_major_r, band_minor_r, (0.0, 0.0, z), (0.0, 0.0, 0.0), 16, 8, mat="iron")
        smooth(b, True)

    # --- Arrow Slits (Narrow Boxes) on each face ---
    slit_w, slit_d, slit_h = 0.15, 0.4, 1.8
    slit_z = 5.0
    wall_offset = 2.0 + slit_d / 2.0  # 2.2

    # Front (+Y)
    box("slit_front", (slit_w, slit_d, slit_h), (0.0, wall_offset, slit_z), mat="stone")
    # Back (-Y)
    box("slit_back", (slit_w, slit_d, slit_h), (0.0, -wall_offset, slit_z), mat="stone")
    # Right (+X) - swap width/depth for rotation
    box("slit_right", (slit_d, slit_w, slit_h), (wall_offset, 0.0, slit_z), rot=(0.0, 0.0, 90.0), mat="stone")
    # Left (-X)
    box("slit_left", (slit_d, slit_w, slit_h), (-wall_offset, 0.0, slit_z), rot=(0.0, 0.0, 90.0), mat="stone")

    # --- Optional Roof Spire (Cone) ---
    spire = cone("spire", 0.5, 0.0, 2.0, (0.0, 0.0, 13.0), (0.0, 0.0, 0.0), vertices=8, mat="iron")
    smooth(spire, True)