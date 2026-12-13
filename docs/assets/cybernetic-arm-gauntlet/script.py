def build():
    import math
    
    # Materials
    MAT_METAL = "scrap_metal"
    MAT_RUBBER = "rubber_grip"
    MAT_LED = "led_strip"
    
    # Forearm: tapered cylinder (frustum)
    # height 0.25, radius 0.1 (base) -> 0.07 (top), centered at z=0.125
    cone("forearm", radius1=0.1, radius2=0.07, depth=0.25, 
         loc=(0, 0, 0.125), rot=(0, 0, 0), vertices=12, mat=MAT_METAL)
    
    # Armor plates: 3 boxes around cylinder, 120 deg apart
    plate_h = 0.18
    plate_t = 0.02  # thickness (radial)
    plate_w = 0.02  # width (tangential)
    # Distance from center: forearm avg radius ~0.085 + half plate thickness 0.01 = 0.095
    plate_r = 0.095
    plate_z = 0.125  # center height
    
    plate_objs = []
    for i in range(3):
        angle = i * 120.0
        rad = math.radians(angle)
        cx = plate_r * math.cos(rad)
        cy = plate_r * math.sin(rad)
        # Box size: x=thickness, y=width, z=height. Rotated around Z by angle.
        # Local X aligns with radial, Y with tangential.
        obj = box(f"plate_{i}", size=(plate_t, plate_w, plate_h), 
                  loc=(cx, cy, plate_z), rot=(0, 0, angle), mat=MAT_METAL)
        plate_objs.append((i, obj, angle, cx, cy))
    
    # Cables: thin cylinders along plate edges (4 vertical edges per plate)
    cable_r = 0.005
    cable_h = plate_h
    cable_verts = 8
    for idx, obj, angle, cx, cy in plate_objs:
        rad = math.radians(angle)
        # Plate local corners: (±t/2, ±w/2)
        corners_local = [
            ( plate_t/2,  plate_w/2),
            ( plate_t/2, -plate_w/2),
            (-plate_t/2,  plate_w/2),
            (-plate_t/2, -plate_w/2),
        ]
        for j, (lx, ly) in enumerate(corners_local):
            # Rotate local offset by plate angle
            wx = cx + lx * math.cos(rad) - ly * math.sin(rad)
            wy = cy + lx * math.sin(rad) + ly * math.cos(rad)
            cylinder(f"cable_{idx}_{j}", radius=cable_r, depth=cable_h,
                     loc=(wx, wy, plate_z), rot=(0, 0, 0), vertices=cable_verts, mat=MAT_METAL)
    
    # Rubber grip: narrow box on inner side (gap at 180° between plates 120° and 240°)
    # size 0.18 x 0.01 x 0.005 (z, y, x) -> box size (x=0.005 thickness, y=0.01 width, z=0.18 height)
    grip_x = 0.005
    grip_y = 0.01
    grip_z = 0.18
    # Place on forearm surface at angle 180° (negative X), centered vertically
    # Forearm radius at center ~0.085, grip half-thickness 0.0025 -> center at 0.0875
    grip_angle = 180.0
    grip_rad = math.radians(grip_angle)
    grip_r = 0.085 + grip_x/2
    gx = grip_r * math.cos(grip_rad)
    gy = grip_r * math.sin(grip_rad)
    # Rotate so box thickness (local X) aligns with radial direction
    box("grip", size=(grip_x, grip_y, grip_z), 
        loc=(gx, gy, plate_z), rot=(0, 0, grip_angle), mat=MAT_RUBBER)
    
    # LED strips: small boxes on outer face of plates, 3 per plate
    led_x = 0.005  # thickness
    led_y = 0.005  # width
    led_z = 0.04   # height
    led_gap = 0.01 # gap between strips
    # Vertical positions for 3 strips centered on plate
    led_positions = [- (led_z + led_gap), 0, (led_z + led_gap)]
    
    for idx, obj, angle, cx, cy in plate_objs:
        rad = math.radians(angle)
        # Outer face center in world coordinates
        outer_x = cx + (plate_t/2 + led_x/2) * math.cos(rad)
        outer_y = cy + (plate_t/2 + led_x/2) * math.sin(rad)
        for k, z_off in enumerate(led_positions):
            led_loc_z = plate_z + z_off
            box(f"led_{idx}_{k}", size=(led_x, led_y, led_z),
                loc=(outer_x, outer_y, led_loc_z), rot=(0, 0, angle), mat=MAT_LED)