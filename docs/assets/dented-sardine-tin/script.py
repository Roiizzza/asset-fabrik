def build():
    import math
    import random
    import bmesh

    # Set seed for reproducibility
    random.seed(42)

    # Dimensions (meters) - Target size [0.085, 0.085, 0.05]
    body_radius = 0.0425
    body_height = 0.045
    # Spec: "second smaller cylinder on top for the lid rim"
    lid_radius = body_radius * 0.96
    lid_height = 0.004
    label_height = 0.03
    label_angle_span = 140  # degrees
    label_radius = body_radius + 0.0003
    label_segments = 16

    # 1. Main body cylinder (16 segments)
    body = cylinder(
        "body",
        body_radius,
        body_height,
        (0, 0, body_height / 2),
        (0, 0, 0),
        vertices=16,
        mat="rusted_metal"
    )

    # Deform vertices for STRONG dents and bulges
    bm = bmesh.new()
    bm.from_mesh(body.data)
    for v in bm.verts:
        # Stronger random displacement for post-apocalyptic look
        v.co.x += random.uniform(-0.006, 0.006)
        v.co.y += random.uniform(-0.006, 0.006)
        v.co.z += random.uniform(-0.003, 0.003)
    bm.to_mesh(body.data)
    bm.free()
    smooth(body)

    # 2. Lid rim cylinder (smaller radius, distinct rim)
    lid_loc_z = body_height + lid_height / 2
    lid = cylinder(
        "lid_rim",
        lid_radius,
        lid_height,
        (0, 0, lid_loc_z),
        (0, 0, 0),
        vertices=16,
        mat="rusted_metal"
    )
    smooth(lid)

    # 3. Pull-tab: Flattened torus SEGMENT attached to lid
    tab_major = 0.014
    tab_minor = 0.0012
    # Position at lid edge, centered on X-axis
    tab_loc = (lid_radius, 0, lid_loc_z + lid_height / 2)
    # Create full torus first
    tab = torus(
        "pull_tab",
        tab_major,
        tab_minor,
        tab_loc,
        (90, 0, 0),  # Rotate to stand upright (ring in XZ plane)
        major_seg=16,
        minor_seg=4,
        mat="rusted_metal"
    )

    # Convert to segment (keep ~180 degrees) and flatten
    bm = bmesh.new()
    bm.from_mesh(tab.data)
    # Delete vertices where angle > 90 deg from forward (X+) -> keep -90 to +90
    # Torus major circle goes around Y axis after 90deg X rot? 
    # Rotation (90,0,0) aligns major circle to XZ plane. Center at tab_loc.
    # Verts local X = major_radius * cos(u), Z = major_radius * sin(u)
    # We want segment facing "outward" (+X). Keep cos(u) > 0 -> -90 < u < 90.
    verts_to_del = []
    for v in bm.verts:
        # Local coords relative to tab_loc (object origin is at tab_loc)
        # Since object location is tab_loc, vertex coords are local.
        if v.co.x < -0.0001:  # Keep only front half (positive X)
            verts_to_del.append(v)
    for v in verts_to_del:
        bm.verts.remove(v)
    
    # Flatten the segment (squash Z height)
    for v in bm.verts:
        v.co.z *= 0.15  # Flatten strongly
    
    bm.to_mesh(tab.data)
    bm.free()
    smooth(tab)

    # 4. Label wrapper: Scaled box (prism) conforming to cylinder curvature
    inner_radius = label_radius - 0.0002
    outer_radius = label_radius + 0.0002
    points = []
    half_span = math.radians(label_angle_span / 2)
    # Outer arc (counter-clockwise)
    for i in range(label_segments + 1):
        angle = -half_span + i * (label_angle_span / label_segments) * math.pi / 180.0
        points.append((outer_radius * math.cos(angle), outer_radius * math.sin(angle)))
    # Inner arc (clockwise to close)
    for i in range(label_segments, -1, -1):
        angle = -half_span + i * (label_angle_span / label_segments) * math.pi / 180.0
        points.append((inner_radius * math.cos(angle), inner_radius * math.sin(angle)))

    label_loc = (0, 0, body_height / 2)
    label = prism(
        "label_wrapper",
        points,
        label_height,
        label_loc,
        (0, 0, 0),
        mat="paper_label"
    )
    smooth(label)

    # 5. Peeled label corners: Small separate box primitives
    corner_size = 0.006
    corner_thickness = 0.001
    # Two bottom corners, one top corner (peeling up)
    corner_angles = [-70, 70, -70]
    z_offsets = [-label_height / 2, -label_height / 2, label_height / 2]

    for i, (angle_deg, z_off) in enumerate(zip(corner_angles, z_offsets)):
        angle = math.radians(angle_deg)
        # Position slightly outside label outer radius
        r = outer_radius + corner_size * 0.6
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        z = body_height / 2 + z_off
        # Tilt up 35° on local X, align tangent via Z rotation
        rot = (35, 0, angle_deg)
        corner = box(
            f"peeled_corner_{i}",
            (corner_size, corner_size, corner_thickness),
            (x, y, z),
            rot,
            mat="paper_label"
        )
        smooth(corner)