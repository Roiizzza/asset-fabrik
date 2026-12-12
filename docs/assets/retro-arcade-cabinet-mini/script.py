def build():
    # Materials
    # mat="cabinet_body", mat="screen_glass", mat="controls", mat="marquee", mat="screen_frame"

    # 1. Main Cabinet Body (Target size [0.15, 0.18, 0.25])
    # Box: 12 tris. Bevel segments=1 adds moderate detail without exploding count.
    body = box("cabinet_body", size=(0.15, 0.18, 0.25), loc=(0, 0, 0.125), mat="cabinet_body")
    bevel(body, width=0.008, segments=1)
    smooth(body)

    # 2. Marquee Top Box
    marquee = box("marquee", size=(0.16, 0.07, 0.04), loc=(0, 0.095, 0.27), mat="marquee")
    bevel(marquee, width=0.005, segments=1)
    smooth(marquee)

    # 3. Curved Monitor Bezel / Housing
    # Reduce vertices from 16 to 10. Radius 0.075 fits width 0.15.
    monitor_bezel = cylinder("monitor_bezel", radius=0.075, depth=0.04, loc=(0, 0.09, 0.18), rot=(90, 0, 0), vertices=10, mat="screen_frame")
    smooth(monitor_bezel)

    # 4. Screen Glass (Inside bezel)
    screen = box("screen_glass", size=(0.12, 0.01, 0.14), loc=(0, 0.075, 0.18), mat="screen_glass")
    # No bevel on glass to save tris, smooth shading handles it
    smooth(screen)

    # 5. Control Panel (Vertical at bottom front)
    cp = box("control_panel", size=(0.14, 0.03, 0.09), loc=(0, 0.105, 0.045), mat="cabinet_body")
    bevel(cp, width=0.004, segments=1)
    smooth(cp)

    # 6. Joystick (Left side)
    js_x = -0.04
    js_y = 0.118
    js_z = 0.07

    # Base: Cylinder vertices 8
    js_base = cylinder("js_base", radius=0.018, depth=0.015, loc=(js_x, js_y, js_z - 0.01), rot=(0, 0, 0), vertices=8, mat="controls")
    smooth(js_base)

    # Stick: Cylinder vertices 6
    js_stick = cylinder("js_stick", radius=0.006, depth=0.04, loc=(js_x, js_y, js_z + 0.015), rot=(0, 0, 0), vertices=6, mat="controls")
    smooth(js_stick)

    # Top: Cone (cheaper than sphere) vertices 6
    js_top = cone("js_ball", radius1=0.012, radius2=0.0, depth=0.015, loc=(js_x, js_y, js_z + 0.045), rot=(0, 0, 0), vertices=6, mat="controls")
    smooth(js_top)

    # 7. Three Buttons (Right side)
    btn_y = 0.118
    btn_z = 0.07
    btn_radius = 0.016
    btn_depth = 0.012
    start_x = 0.02
    spacing = 0.035

    for i in range(3):
        x = start_x + i * spacing
        # Vertices 8, no bevel
        btn = cylinder(f"button_{i}", radius=btn_radius, depth=btn_depth, loc=(x, btn_y, btn_z), rot=(0, 0, 0), vertices=8, mat="controls")
        smooth(btn)

    # 8. Coin Slot
    coin = box("coin_slot", size=(0.03, 0.01, 0.01), loc=(0.05, 0.105, 0.01), mat="controls")
    # No bevel, no smooth needed for flat detail