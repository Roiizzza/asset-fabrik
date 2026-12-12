def build():
    # --- Materials ---
    MAT_BODY = "pastel_body_paint"
    MAT_TIRE = "balloon_tire_rubber"
    MAT_GLASS = "glass_canopy"

    # --- Chassis ---
    # Long box, heavily beveled for rounded look
    chassis = box("chassis", size=(2.0, 1.1, 0.2), loc=(0, 0, 0.1), mat=MAT_BODY)
    bevel(chassis, width=0.06, segments=3)

    # --- Wheels & Axles ---
    # 4 large torus wheels (major=0.45, minor=0.18) on short cylinder axles
    wheel_positions = [
        (-0.95, -0.6, 0.18),  # Rear Left
        (-0.95,  0.6, 0.18),  # Rear Right
        ( 0.95, -0.6, 0.18),  # Front Left
        ( 0.95,  0.6, 0.18),  # Front Right
    ]
    for i, (x, y, z) in enumerate(wheel_positions):
        # Wheel (Torus oriented along Y axis for rolling along X)
        torus(f"wheel_{i}", major=0.45, minor=0.18, loc=(x, y, z), rot=(0, 90, 0),
              major_seg=16, minor_seg=6, mat=MAT_TIRE)
        # Axle (Cylinder along Y)
        cylinder(f"axle_{i}", radius=0.05, depth=0.25, loc=(x, y, z), rot=(0, 90, 0),
                 vertices=8, mat=MAT_TIRE)

    # --- Cabin (Half-Sphere) ---
    # Sphere radius 0.55, scaled Z=0.5 for half-sphere, sitting on chassis top (z=0.2)
    cabin = sphere("cabin", radius=0.55, loc=(0, 0, 0.475), rot=(0, 0, 0),
                   segments=12, rings=8, scale=(1, 1, 0.5), mat=MAT_GLASS)
    smooth(cabin)

    # --- Engine Intake (Flattened Cone on Rear) ---
    # Rear is -X. Box with bevel to simulate flattened cone.
    intake = box("intake", size=(0.35, 0.4, 0.15), loc=(-1.15, 0, 0.6), mat=MAT_BODY)
    bevel(intake, width=0.02, segments=2)

    # --- Roll Cage (Thin tubes, 6 sides) ---
    # Two arches (Front/Rear) + Top connector
    cage_radius = 0.02
    cage_verts = 6
    z_base = 0.2
    z_top = 0.95
    y_wide = 0.55
    x_front = 0.8
    x_rear = -0.8

    def cage_bar(name, p1, p2):
        # Helper to create cylinder between two points
        import math
        dx, dy, dz = p2[0]-p1[0], p2[1]-p1[1], p2[2]-p1[2]
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        cx, cy, cz = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2, (p1[2]+p2[2])/2
        # Rotate cylinder (default Z-up) to align with vector
        # Simplified: align to axes where possible, else skip complex math for headless stability
        # We'll stick to axis-aligned bars for the cage structure
        pass

    # Rear Arch (x = -0.8)
    # Left vertical
    cylinder("cage_rear_l_vert", cage_radius, z_top - z_base, loc=(x_rear, -y_wide, (z_base+z_top)/2), rot=(0,0,0), vertices=cage_verts, mat=MAT_BODY)
    # Right vertical
    cylinder("cage_rear_r_vert", cage_radius, z_top - z_base, loc=(x_rear, y_wide, (z_base+z_top)/2), rot=(0,0,0), vertices=cage_verts, mat=MAT_BODY)
    # Top horizontal
    cylinder("cage_rear_top", cage_radius, 2*y_wide, loc=(x_rear, 0, z_top), rot=(0,0,90), vertices=cage_verts, mat=MAT_BODY)

    # Front Arch (x = 0.8)
    cylinder("cage_front_l_vert", cage_radius, z_top - z_base, loc=(x_front, -y_wide, (z_base+z_top)/2), rot=(0,0,0), vertices=cage_verts, mat=MAT_BODY)
    cylinder("cage_front_r_vert", cage_radius, z_top - z_base, loc=(x_front, y_wide, (z_base+z_top)/2), rot=(0,0,0), vertices=cage_verts, mat=MAT_BODY)
    cylinder("cage_front_top", cage_radius, 2*y_wide, loc=(x_front, 0, z_top), rot=(0,0,90), vertices=cage_verts, mat=MAT_BODY)

    # Top Connector (along X at center Y)
    cylinder("cage_top_conn", cage_radius, x_front - x_rear, loc=(0, 0, z_top), rot=(0,0,90), vertices=cage_verts, mat=MAT_BODY)

    # --- Antenna (Front +X) ---
    ant_base_z = 0.9
    ant_height = 0.35
    ant_x = 1.05
    cylinder("antenna_pole", 0.01, ant_height, loc=(ant_x, 0, ant_base_z + ant_height/2), rot=(0,0,0), vertices=6, mat=MAT_BODY)
    sphere("antenna_tip", 0.03, loc=(ant_x, 0, ant_base_z + ant_height), rot=(0,0,0), segments=8, rings=6, mat=MAT_BODY)

    # --- Headlights (Two small boxes on Front) ---
    box("headlight_l", size=(0.05, 0.1, 0.1), loc=(1.1, -0.25, 0.25), mat=MAT_BODY)
    box("headlight_r", size=(0.05, 0.1, 0.1), loc=(1.1, 0.25, 0.25), mat=MAT_BODY)