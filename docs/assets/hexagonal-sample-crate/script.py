def build():
    import math

    # Main Body: Hexagonal Prism (flat sides along X, width=0.6, depth=0.52, height=0.45)
    # Radius (circumradius) = 0.3. Height = 0.45. Center Z = 0.225.
    body = cylinder("body", radius=0.3, depth=0.45, loc=(0.0, 0.0, 0.225), rot=(0, 0, 0), vertices=6, mat="composite_shell")
    smooth(body)
    bevel(body, width=0.004, segments=2)

    # Top & Bottom Inset Panels (radius 0.27, depth 0.02)
    top_panel = cylinder("top_panel", radius=0.27, depth=0.02, loc=(0.0, 0.0, 0.44), rot=(0, 0, 0), vertices=6, mat="composite_shell")
    smooth(top_panel)
    bevel(top_panel, width=0.002, segments=2)

    bot_panel = cylinder("bot_panel", radius=0.27, depth=0.02, loc=(0.0, 0.0, 0.01), rot=(0, 0, 0), vertices=6, mat="composite_shell")
    smooth(bot_panel)
    bevel(bot_panel, width=0.002, segments=2)

    # Middle Panel Line (Hexagonal Ring at half height)
    mid_ring = cylinder("mid_ring", radius=0.28, depth=0.005, loc=(0.0, 0.0, 0.225), rot=(0, 0, 0), vertices=6, mat="trim_lights")
    smooth(mid_ring)

    # Edge Trims: 12 vertical strips (6 outer corners, 6 inner panel corners)
    # Outer radius 0.3, Inner radius 0.27. Height 0.45. Cross-section 0.01 (radial) x 0.02 (tangential).
    for i in range(6):
        angle_deg = i * 60.0
        angle_rad = math.radians(angle_deg)
        c, s = math.cos(angle_rad), math.sin(angle_rad)

        # Outer Edge Trim
        x_o, y_o = 0.3 * c, 0.3 * s
        trim_o = box(f"trim_outer_{i}", size=(0.01, 0.02, 0.45), loc=(x_o, y_o, 0.225), rot=(0, 0, angle_deg), mat="trim_lights")
        smooth(trim_o)

        # Inner Edge Trim
        x_i, y_i = 0.27 * c, 0.27 * s
        trim_i = box(f"trim_inner_{i}", size=(0.01, 0.02, 0.45), loc=(x_i, y_i, 0.225), rot=(0, 0, angle_deg), mat="trim_lights")
        smooth(trim_i)

    # Data Port: Small cylinder on +X face (face index 0, normal +X)
    # Face center approx (0.26, 0). Port sticks out 0.03m.
    port = cylinder("data_port", radius=0.025, depth=0.03, loc=(0.275, 0.0, 0.225), rot=(0, 90, 0), vertices=8, mat="trim_lights")
    smooth(port)
    bevel(port, width=0.001, segments=2)

    # Magnetic Locks: 6 Cubes at top corners (Z=0.45 + half cube)
    for i in range(6):
        angle_rad = math.radians(i * 60.0)
        x = 0.3 * math.cos(angle_rad)
        y = 0.3 * math.sin(angle_rad)
        lock = box(f"mag_lock_{i}", size=(0.03, 0.03, 0.03), loc=(x, y, 0.465), rot=(0, 0, 0), mat="trim_lights")
        smooth(lock)
        bevel(lock, width=0.003, segments=2)

    # Handle: Rectangular Torus segment (approximated as vertical ring) recessed on top face center
    # Major radius 0.12 (width 0.24), Minor 0.015. Standing up (rot X=90).
    handle = torus("handle", major=0.12, minor=0.015, loc=(0.0, 0.0, 0.45), rot=(90, 0, 0), major_seg=16, minor_seg=4, mat="handle_grip")
    smooth(handle)