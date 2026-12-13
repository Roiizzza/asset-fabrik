def build():
    import math
    import random

    rnd = random.Random(12345)

    # Dimensions (Spec: 2.0, 1.5, 0.6 | Corrections: Base 0.2h, Cargo 0.7w/0.5h)
    base_w, base_d, base_h = 2.0, 1.5, 0.2
    cargo_w, cargo_d, cargo_h = 0.7, 0.5, 0.5
    rail_h, rail_t = 0.05, 0.02
    eng_r, eng_h = 0.12, 0.03  # Flat drive lights
    strip_w, strip_h = 0.02, 0.01

    # 1. Base Plate (Flat, 0.2m high)
    base = box("base_plate", (base_w, base_d, base_h), (0, 0, base_h / 2), mat="hull_metal")
    bevel(base, 0.02)
    smooth(base)

    # 2. Edge Rails (Thin boxes around perimeter top edge)
    rail_z = base_h + rail_h / 2
    rails = [
        box("rail_long_1", (base_w, rail_t, rail_h), (0, base_d / 2 - rail_t / 2, rail_z), mat="hull_metal"),
        box("rail_long_2", (base_w, rail_t, rail_h), (0, -base_d / 2 + rail_t / 2, rail_z), mat="hull_metal"),
        box("rail_short_1", (rail_t, base_d, rail_h), (base_w / 2 - rail_t / 2, 0, rail_z), mat="hull_metal"),
        box("rail_short_2", (rail_t, base_d, rail_h), (-base_w / 2 + rail_t / 2, 0, rail_z), mat="hull_metal"),
    ]
    for r in rails:
        bevel(r, 0.005)
        smooth(r)

    # 3. Hover Drive Lights (4 flat cylinders at corners, bottom/side, blue glow)
    # Positioned at base corners, centered on bottom edge (z=eng_h/2)
    corners = [
        (base_w / 2 - eng_r, base_d / 2 - eng_r),   # Front Right
        (base_w / 2 - eng_r, -base_d / 2 + eng_r),  # Rear Right
        (-base_w / 2 + eng_r, base_d / 2 - eng_r),  # Front Left
        (-base_w / 2 + eng_r, -base_d / 2 + eng_r), # Rear Left
    ]
    for i, (x, y) in enumerate(corners):
        # Flat cylinder facing down (along -Z), centered at z=eng_h/2
        light = cylinder(f"drive_light_{i}", eng_r, eng_h, (x, y, eng_h / 2), (0, 0, 0), vertices=16, mat="hover_glow")
        smooth(light)

    # 4. Glow Strips (Inset in rails: Front/Left Cyan, Rear/Right Pink-Magenta -> using hover_glow mat)
    strip_z = base_h + rail_h - strip_h / 2
    # Front (+Y) - Cyan
    box("glow_strip_front", (base_w - 2 * rail_t, strip_w, strip_h), (0, base_d / 2 - rail_t / 2, strip_z), mat="hover_glow")
    # Rear (-Y) - Pink/Magenta
    box("glow_strip_rear", (base_w - 2 * rail_t, strip_w, strip_h), (0, -base_d / 2 + rail_t / 2, strip_z), mat="hover_glow")
    # Left (-X) - Cyan
    box("glow_strip_left", (strip_w, base_d - 2 * rail_t, strip_h), (-base_w / 2 + rail_t / 2, 0, strip_z), mat="hover_glow")
    # Right (+X) - Pink/Magenta
    box("glow_strip_right", (strip_w, base_d - 2 * rail_t, strip_h), (base_w / 2 - rail_t / 2, 0, strip_z), mat="hover_glow")

    # 5. Cargo Container (Centered, smaller: 0.7x0.5x0.5)
    cargo_z = base_h + cargo_h / 2
    cargo = box("cargo_container", (cargo_w, cargo_d, cargo_h), (0, 0, cargo_z), mat="cargo_metal")
    bevel(cargo, 0.02)
    smooth(cargo)

    # 6. Cargo Corner Brackets (8 corners)
    br_size = 0.05
    c_hw, c_hd, c_hh = cargo_w / 2, cargo_d / 2, cargo_h / 2
    bracket_locs = [
        (c_hw, c_hd, c_hh), (c_hw, -c_hd, c_hh), (-c_hw, c_hd, c_hh), (-c_hw, -c_hd, c_hh),
        (c_hw, c_hd, -c_hh), (c_hw, -c_hd, -c_hh), (-c_hw, c_hd, -c_hh), (-c_hw, -c_hd, -c_hh)
    ]
    for i, (bx, by, bz) in enumerate(bracket_locs):
        b = box(f"cargo_bracket_{i}", (br_size, br_size, br_size), (bx, by, cargo_z + bz), mat="hull_metal")
        bevel(b, 0.01)

    # 7. Cargo Locks (Front face, +Y, vertical stack)
    lock_w, lock_t, lock_h = 0.1, 0.02, 0.12
    front_y = cargo_d / 2
    for i in range(3):
        lx = (i - 1) * (cargo_w / 4)
        lz = cargo_z + (i - 1) * 0.18  # Vertical spacing
        l = box(f"cargo_lock_{i}", (lock_w, lock_t, lock_h), (lx, front_y + lock_t / 2, lz), mat="hull_metal")
        bevel(l, 0.005)

    # 8. Control Panel (Front of base, +Y)
    panel_w, panel_d, panel_h = 0.4, 0.1, 0.08
    panel_y = base_d / 2 + panel_d / 2 + 0.02
    panel_z = base_h + panel_h / 2
    panel = box("control_panel", (panel_w, panel_d, panel_h), (0, panel_y, panel_z), mat="hull_metal")
    bevel(panel, 0.01)
    smooth(panel)
    for i in range(4):
        bx = (i - 1.5) * 0.07
        btn = cylinder(f"panel_btn_{i}", 0.012, 0.008, (bx, panel_y + panel_d / 2 + 0.004, panel_z), (90, 0, 0), vertices=8, mat="hover_glow")
        smooth(btn)

    # 9. Antenna (Rear of base, -Y)
    ant_r, ant_h = 0.008, 0.6
    ant_y = -base_d / 2 - 0.08
    ant_z = base_h + ant_h / 2
    ant = cylinder("antenna", ant_r, ant_h, (0, ant_y, ant_z), (0, 0, 0), vertices=8, mat="hull_metal")
    smooth(ant)
    tip = cone("antenna_tip", 0.015, 0, 0.04, (0, ant_y, ant_z + ant_h / 2 + 0.02), (0, 0, 0), vertices=8, mat="hover_glow")
    smooth(tip)

    # 10. Base Surface Panels (Deck details on top of base)
    panel_s_w, panel_s_d, panel_s_h = 0.45, 0.3, 0.008
    rows, cols = 2, 3
    for r in range(rows):
        for c in range(cols):
            px = (c - (cols - 1) / 2) * (base_w / cols) * 0.85 + rnd.uniform(-0.01, 0.01)
            py = (r - (rows - 1) / 2) * (base_d / rows) * 0.85 + rnd.uniform(-0.01, 0.01)
            p = box(f"deck_panel_{r}_{c}", (panel_s_w, panel_s_d, panel_s_h), (px, py, base_h + panel_s_h / 2), mat="hull_metal")
            bevel(p, 0.003)

    # 11. Underside Greebles (Minimal)
    for i in range(4):
        x = (i % 2 - 0.5) * base_w * 0.35
        y = (i // 2 - 0.5) * base_d * 0.35
        g = box(f"under_greeble_{i}", (0.18, 0.12, 0.04), (x, y, -0.02), mat="hull_metal")
        bevel(g, 0.005)

    # 12. Cargo Top Vent
    vent = box("cargo_vent", (0.25, 0.04, 0.04), (0, 0, cargo_z + c_hh + 0.02), mat="hover_glow")
    bevel(vent, 0.005)