def build():
    # Dimensions
    total_h = 1.1
    head_h = 0.25
    head_w = 0.25
    head_d = 0.15
    head_cz = total_h - head_h / 2.0  # 0.975
    shaft_len = head_cz - head_h / 2.0  # 0.85
    rune_thick = 0.005

    # --- Hammer Head ---
    head = box("head", (head_w, head_d, head_h), (0, 0, head_cz), mat="metal_head")
    smooth(head, False)
    bevel(head, 0.003, 2)

    # --- Runes (4 faces, 3 boxes each) ---
    # Face data: (center_x, center_y, rot_deg)
    faces = [
        (0, head_d/2 + rune_thick/2, (0, 0, 0)),           # Front +Y
        (0, -head_d/2 - rune_thick/2, (0, 180, 0)),        # Back -Y
        (head_w/2 + rune_thick/2, 0, (0, 0, -90)),         # Right +X
        (-head_w/2 - rune_thick/2, 0, (0, 0, 90)),         # Left -X
    ]
    # Rune parts: (offset_x, offset_z, size_x, size_z) relative to face center (y=0)
    # Box size will be (size_x, rune_thick, size_z)
    rune_parts = [
        (0.0, 0.0, 0.01, 0.10),    # Vertical bar
        (0.0, 0.045, 0.06, 0.01),  # Top bar
        (0.0, -0.045, 0.06, 0.01), # Bottom bar
    ]

    for fx, fy, frot in faces:
        for ox, oz, sx, sz in rune_parts:
            # Calculate world location based on face rotation
            # Front/Back (rot Y 0/180): X->X, Y->Y
            # Right (rot Z -90): Face X-> -Y, Face Y-> +X
            # Left (rot Z 90): Face X-> +Y, Face Y-> -X
            rx, ry, rz = frot
            if ry == 0 and rz == 0:       # Front
                loc = (fx + ox, fy, head_cz + oz)
            elif ry == 180:               # Back
                loc = (fx - ox, fy, head_cz + oz)
            elif rz == -90:               # Right
                loc = (fx, fy + ox, head_cz + oz)
            elif rz == 90:                # Left
                loc = (fx, fy - ox, head_cz + oz)
            else:
                loc = (fx, fy, head_cz)   # Fallback

            box(f"rune_{fx:.2f}_{fy:.2f}_{oz:.2f}", (sx, rune_thick, sz), loc, frot, mat="metal_head")

    # --- Shaft (Cone tapering down) ---
    shaft = cone("shaft", 0.025, 0.02, shaft_len, (0, 0, shaft_len/2.0), (0, 0, 0), vertices=16, mat="wood_shaft")
    smooth(shaft, True)

    # --- Leather Grip (5 Torus rings) ---
    grip_zs = [0.10, 0.17, 0.24, 0.31, 0.38]
    for i, gz in enumerate(grip_zs):
        # Shaft radius at this height (linear interpolation)
        r = 0.025 - (0.025 - 0.02) * (gz / shaft_len)
        torus(f"grip_{i}", r, 0.006, (0, 0, gz), (0, 0, 0), major_seg=10, minor_seg=5, mat="leather_grip")

    # --- Pommel ---
    pommel = sphere("pommel", 0.03, (0, 0, 0.03), (0, 0, 0), segments=12, rings=8, mat="metal_head")
    smooth(pommel, True)
    bevel(pommel, 0.002, 2)