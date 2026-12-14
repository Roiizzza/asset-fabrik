def build():
    rng = random.Random(1)

    # Target approx. size_m [0.3, 0.2, 0.15], adjusted for the taller reference silhouette
    w, d, h = 0.30, 0.20, 0.20
    cx, cy, cz = 0.0, 0.0, h / 2.0

    # ------------------------------------------------------------------
    # Main casing
    # ------------------------------------------------------------------
    case = box("case_main", size=(w * 0.93, d * 0.90, h * 0.90), loc=(cx, cy, cz), mat="metal_case")
    bevel(case, width=0.02, segments=2)
    smooth(case)

    # ------------------------------------------------------------------
    # Front plasma ring and opening
    # ------------------------------------------------------------------
    front_y = cy - d / 2.0 + 0.005
    ring_z = cz

    front_ring = torus("front_ring", major=0.085, minor=0.012,
                       loc=(cx, front_y, ring_z), rot=(90, 0, 0), mat="metal_case")
    bevel(front_ring, width=0.008, segments=2)
    smooth(front_ring)

    front_black_ring = torus("front_black_ring", major=0.092, minor=0.006,
                             loc=(cx, front_y - 0.003, ring_z), rot=(90, 0, 0), mat="metal_case")
    bevel(front_black_ring, width=0.004, segments=1)
    smooth(front_black_ring)

    plasma = cylinder("plasma_core", radius=0.065, depth=0.008,
                      loc=(cx, front_y + 0.002, ring_z), mat="plasma_core")
    smooth(plasma)

    # Vertical groove right of the opening
    groove = box("groove_right", size=(0.008, 0.02, 0.12),
                 loc=(cx + 0.06, front_y - 0.002, ring_z), mat="metal_case")
    bevel(groove, width=0.002, segments=1)
    smooth(groove)

    # ------------------------------------------------------------------
    # Side panel (+X) with circular grid and central knob
    # ------------------------------------------------------------------
    side_x = cx + w / 2.0 - 0.005
    side_panel = box("side_panel", size=(0.015, d * 0.70, h * 0.75),
                     loc=(side_x, cy, cz), mat="metal_case")
    bevel(side_panel, width=0.005, segments=1)
    smooth(side_panel)

    side_grid = cylinder("side_grid", radius=0.035, depth=0.006,
                         loc=(side_x + 0.008, cy, cz), rot=(0, 90, 0), mat="metal_case")
    bevel(side_grid, width=0.002, segments=1)
    smooth(side_grid)

    side_knob = sphere("side_knob", radius=0.014,
                       loc=(side_x + 0.009, cy, cz), segments=8, rings=6, mat="metal_case")
    smooth(side_knob)

    # ------------------------------------------------------------------
    # Top: small round indentation
    # ------------------------------------------------------------------
    top_indent = cylinder("top_indent", radius=0.018, depth=0.004,
                          loc=(cx, cy, cz + h / 2.0 - 0.002), mat="metal_case")
    bevel(top_indent, width=0.002, segments=1)
    smooth(top_indent)

    # ------------------------------------------------------------------
    # Bottom: four feet
    # ------------------------------------------------------------------
    foot_positions = [
        (cx - w * 0.40, cy - d * 0.40, 0.010),
        (cx + w * 0.40, cy - d * 0.40, 0.010),
        (cx - w * 0.40, cy + d * 0.40, 0.010),
        (cx + w * 0.40, cy + d * 0.40, 0.010),
    ]
    for i, pos in enumerate(foot_positions):
        foot = cylinder(f"foot_{i}", radius=0.009, depth=0.020, loc=pos, mat="metal_case")
        smooth(foot)

    # ------------------------------------------------------------------
    # Rivets / screws at corners and edges
    # ------------------------------------------------------------------
    rivet_locs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            rivet_locs.append((cx + sx * w * 0.45, cy + sy * d * 0.45, 0.020))
            rivet_locs.append((cx + sx * w * 0.45, cy + sy * d * 0.45, h - 0.020))
            rivet_locs.append((cx + sx * w * 0.45, cy + sy * d * 0.45, cz))

    for i, pos in enumerate(rivet_locs):
        rx = pos[0] + rng.uniform(-0.002, 0.002)
        ry = pos[1] + rng.uniform(-0.002, 0.002)
        rz = pos[2] + rng.uniform(-0.002, 0.002)
        rivet = sphere(f"rivet_{i}", radius=0.005, loc=(rx, ry, rz),
                       segments=6, rings=4, mat="metal_case")
        smooth(rivet)

    # ------------------------------------------------------------------
    # Angular edge reinforcements at vertical corners
    # ------------------------------------------------------------------
    for sx in (-1, 1):
        for sy in (-1, 1):
            reinf = box(f"reinf_{sx}_{sy}", size=(0.010, 0.010, h * 0.80),
                        loc=(cx + sx * (w / 2.0 - 0.010), cy + sy * (d / 2.0 - 0.010), cz),
                        mat="metal_case")
            bevel(reinf, width=0.003, segments=1)
            smooth(reinf)

    # ------------------------------------------------------------------
    # Connector ports on left side (-X)
    # ------------------------------------------------------------------
    port_x = cx - w / 2.0 + 0.005
    for i, yy in enumerate([-0.05, 0.05]):
        port = cylinder(f"port_{i}", radius=0.008, depth=0.015,
                        loc=(port_x - 0.005, cy + yy, cz), rot=(0, 90, 0), mat="metal_case")
        bevel(port, width=0.002, segments=1)
        smooth(port)

    # ------------------------------------------------------------------
    # Status lights on front, below plasma core
    # ------------------------------------------------------------------
    for i, xx in enumerate([-0.04, 0.0, 0.04]):
        light = sphere(f"status_light_{i}", radius=0.006,
                       loc=(cx + xx, front_y - 0.004, 0.04),
                       segments=6, rings=4, mat="plasma_core")
        smooth(light)

    # ------------------------------------------------------------------
    # Label plate on back side (+Y)
    # ------------------------------------------------------------------
    label = box("label_plate", size=(0.12, 0.01, 0.04),
                loc=(cx, cy + d / 2.0 - 0.005, 0.03), mat="metal_case")
    bevel(label, width=0.002, segments=1)
    smooth(label)