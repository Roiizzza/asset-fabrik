def build():
    # Projector Base (flat box centered at origin, height 0.02)
    base = box("base", (0.06, 0.04, 0.02), (0, 0, 0.01), mat="projector_base")
    bevel(base, 0.0015, segments=2)
    smooth(base, True)

    # Magnetic Mount (cylinder on back -Y face of base)
    # Base back face at y=-0.02. Cylinder depth 0.01, radius 0.008. Rotated -90 deg on X to point along -Y.
    mount = cylinder("mount", 0.008, 0.01, (0, -0.025, 0.01), (-90, 0, 0), vertices=8, mat="projector_base")
    smooth(mount, True)

    # Wing Geometry Definition (3x3 grid in XZ plane, normal along +Y)
    # Local coords: Root at x=0, Tip at x=-0.03 (Left Wing). Height 0.1.
    # Verts pushed along +Y (normal) for faceted feather shape.
    wing_verts = [
        # v=0 (z=0.0) - Root row, no push
        (0.0,     0.0,    0.0),
        (-0.015,  0.0,    0.0),
        (-0.03,   0.0,    0.0),
        # v=1 (z=0.05) - Mid row
        (0.0,     0.0,    0.05),
        (-0.015,  0.003,  0.05),
        (-0.03,   0.006,  0.05),
        # v=2 (z=0.1) - Tip row
        (0.0,     0.0,    0.1),
        (-0.015,  0.005,  0.1),
        (-0.03,   0.01,   0.1),
    ]

    # Faces: 4 Quads -> 8 Tris (CCW winding for normal +Y)
    wing_faces = [
        (0, 1, 4), (0, 4, 3),  # Quad 0
        (1, 2, 5), (1, 5, 4),  # Quad 1
        (3, 4, 7), (3, 7, 6),  # Quad 2
        (4, 5, 8), (4, 8, 7),  # Quad 3
    ]

    # Left Wing (attached at base left edge x=-0.03)
    # Local root (x=0) -> World x=-0.03. Tip (x=-0.03) -> World x=-0.06.
    wing_L = mesh("wing_L", wing_verts, wing_faces, (-0.03, 0, 0), (0, 0, 0), mat="hardlight_frame")
    smooth(wing_L, False)  # Faceted look

    # Right Wing (Mirrored across Y-axis: X -> -X)
    wing_verts_R = [(-x, y, z) for (x, y, z) in wing_verts]
    # Local root (x=0) -> World x=0.03. Tip (x=0.03) -> World x=0.06.
    wing_R = mesh("wing_R", wing_verts_R, wing_faces, (0.03, 0, 0), (0, 0, 0), mat="hardlight_frame")
    smooth(wing_R, False)