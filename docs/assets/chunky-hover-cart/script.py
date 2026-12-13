def build():
    # Chassis: 2x1x0.5m box centered at z=0.25 (bottom at z=0)
    chassis = box("chassis", (2.0, 1.0, 0.5), (0, 0, 0.25), mat="plastic")
    bevel(chassis, width=0.05, segments=2)
    smooth(chassis)

    # Wheels: 4 flattened cylinders (disks) radius 0.4m, thickness 0.2m at chassis corners
    wheel_r = 0.4
    wheel_d = 0.2
    wheel_z = wheel_r  # Center at 0.4m so bottom sits at z=0
    corners = [(-1, -0.5), (1, -0.5), (-1, 0.5), (1, 0.5)]
    for i, (cx, cy) in enumerate(corners):
        # Axis along X (rot 0,90,0) -> disk faces +/-X
        wheel = cylinder(f"wheel_{i}", wheel_r, wheel_d, (cx, cy, wheel_z), (0, 90, 0), vertices=16, mat="rubber")
        bevel(wheel, width=0.02, segments=2)  # Round the rim for chunky tire look
        smooth(wheel)

    # Cargo box: 1.5x0.8x0.8m on top of chassis (chassis top at z=0.5)
    cargo = box("cargo", (1.5, 0.8, 0.8), (0, 0, 0.9), mat="plastic")
    bevel(cargo, width=0.03, segments=2)
    smooth(cargo)

    # Side rails: thin boxes on chassis long sides (X-axis) at y=+/-0.5, on chassis top (z=0.5)
    rail_len = 1.9      # Slightly shorter than chassis length 2.0
    rail_thick = 0.05   # Thin in Y
    rail_h = 0.2        # Height in Z
    rail_y = 0.5        # Chassis half-width
    rail_z = 0.5 + rail_h / 2  # Sit on chassis top face
    for side, sy in enumerate((-1, 1)):
        rail = box(f"rail_{side}", (rail_len, rail_thick, rail_h), (0, sy * rail_y, rail_z), mat="metal")
        bevel(rail, width=0.01, segments=2)
        smooth(rail)

    # Hover engine: flattened cone at rear (y=-0.5), pointing down (-Z)
    # Base radius 0.5, top radius 0.3, height 0.2 -> flat cone profile
    # Center at (0, -0.5, 0.1): base at z=0.2, tip at z=0.0 (ground)
    engine = cone("hover_engine", 0.5, 0.3, 0.2, (0, -0.5, 0.1), (180, 0, 0), vertices=12, mat="metal")
    bevel(engine, width=0.02, segments=2)
    smooth(engine)