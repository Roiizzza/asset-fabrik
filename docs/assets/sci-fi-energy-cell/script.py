import math
import random

def build():
    rng = random.Random(1)

    # Dimensions
    length = 0.5
    radius_front = 0.15   # Left (Core side)
    radius_rear = 0.123   # Right (End plate side), tapered ~0.82
    core_radius = 0.05    # Diameter 0.1m
    seal_major = 0.07     # Diameter 0.14m
    seal_minor = 0.012
    band_width = 0.02
    vent_w = 0.02
    vent_h = 0.08
    vent_d = 0.02

    # --- Main Hull: Tapered Cylinder (Cone) along X ---
    # Centered at 0, so ends at -0.25 and +0.25
    hull = cone("hull_main", radius1=radius_front, radius2=radius_rear, depth=length,
                loc=(0, 0, 0), rot=(0, 90, 0), vertices=16, mat="hull_metal")
    bevel(hull, 0.015, 2)
    smooth(hull)

    # --- Left End: Core Opening & Glowing Core ---
    core_x = -length / 2  # -0.25
    # Core Glow (recessed slightly)
    core = cylinder("core_glow", core_radius, 0.03,
                    (core_x - 0.01, 0, 0), rot=(0, 90, 0), vertices=16, mat="core_glow")
    smooth(core)
    # Seal Ring (Rubber)
    seal = torus("seal_rubber", major=seal_major, minor=seal_minor,
                 loc=(core_x, 0, 0), rot=(0, 90, 0), major_seg=24, minor_seg=8, mat="seal_rubber")
    bevel(seal, 0.005, 1)
    smooth(seal)
    # Rivets on Seal Ring
    for i in range(6):
        a = math.radians(i * 60)
        yy = seal_major * math.cos(a)
        zz = seal_major * math.sin(a)
        riv = sphere(f"rivet_seal_{i}", 0.005, (core_x, yy, zz), segments=6, rings=4, mat="hull_metal")
        smooth(riv)

    # --- Right End: End Plate with Recess & Vents ---
    end_x = length / 2  # 0.25
    plate_thick = 0.025
    # End Plate (Flat cylinder via box or thin cylinder)
    end_plate = cylinder("end_plate", radius_rear, plate_thick,
                         (end_x - plate_thick/2, 0, 0), rot=(0, 90, 0), vertices=16, mat="hull_metal")
    bevel(end_plate, 0.01, 1)
    smooth(end_plate)

    # Oval Recess / Port on End Plate (Centered)
    recess_r = radius_rear * 0.5
    recess = cylinder("end_recess", recess_r, 0.025,
                      (end_x + 0.015, 0, 0), rot=(0, 90, 0), vertices=12, mat="hull_metal")
    bevel(recess, 0.005, 1)
    smooth(recess)

    # Vents on End Plate (4 slots in cross pattern)
    vent_positions_plate = [
        (0, recess_r * 0.7), (0, -recess_r * 0.7),  # Vertical
        (recess_r * 0.7, 0), (-recess_r * 0.7, 0)   # Horizontal
    ]
    for i, (yy, zz) in enumerate(vent_positions_plate):
        # Box: depth (x), width (y), height (z) -> vent_w (thick), vent_h (long), vent_d (wide)
        # Rotated to align long side with Y or Z
        if yy == 0: # Horizontal slot along Y
            vent = box(f"vent_plate_{i}", (vent_w, vent_h, vent_d),
                       (end_x + plate_thick/2 + 0.005, yy, zz), mat="hull_metal")
        else: # Vertical slot along Z
            vent = box(f"vent_plate_{i}", (vent_w, vent_d, vent_h),
                       (end_x + plate_thick/2 + 0.005, yy, zz), mat="hull_metal")
        bevel(vent, 0.002, 1)
        smooth(vent)

    # --- Vents on Lower Hull Half (Bottom -Z) ---
    # 3 longitudinal slots distributed along length
    num_hull_vents = 3
    for i in range(num_hull_vents):
        # X position along hull
        xx = -length/2 + 0.08 + i * (length - 0.16) / (num_hull_vents - 1)
        # Radius at this X (linear interpolation)
        t = (xx + length/2) / length
        r_at_x = radius_front + t * (radius_rear - radius_front)
        # Position at bottom (Z = -r)
        zz = -r_at_x + 0.01
        yy = 0.0
        # Vent box: length along X (0.1), width Y (0.02), height Z (0.02)
        vent = box(f"vent_hull_{i}", (0.1, vent_w, vent_d),
                   (xx, yy, zz), mat="hull_metal")
        bevel(vent, 0.002, 1)
        smooth(vent)

    # --- Bands around Hull (Middle & Rear) ---
    # Band 1: Middle (x=0)
    # Band 2: Rear-Middle (x=0.15)
    band_x_pos = [0.0, 0.15]
    for i, xx in enumerate(band_x_pos):
        t = (xx + length/2) / length
        r_at_x = radius_front + t * (radius_rear - radius_front)
        band = torus(f"band_{i}", major=r_at_x + 0.005, minor=band_width/2,
                     loc=(xx, 0, 0), rot=(0, 90, 0), major_seg=24, minor_seg=6, mat="hull_metal")
        bevel(band, 0.005, 1)
        smooth(band)

    # --- Side Port on Upper Hull (Detail) ---
    port_x = -0.05
    t = (port_x + length/2) / length
    r_port = radius_front + t * (radius_rear - radius_front)
    port = cylinder("side_port", 0.015, 0.04,
                    (port_x, 0, r_port + 0.02), rot=(0, 0, 0), vertices=8, mat="hull_metal")
    bevel(port, 0.003, 1)
    smooth(port)

    # --- Nose Protrusions on Right Rim (End Plate Edge) ---
    for i in range(4):
        a = math.radians(i * 90 + 45)
        yy = (radius_rear + 0.01) * math.cos(a)
        zz = (radius_rear + 0.01) * math.sin(a)
        nose = cylinder(f"nose_{i}", 0.01, 0.025,
                        (end_x + 0.01, yy, zz), rot=(0, 90, 0), vertices=8, mat="hull_metal")
        bevel(nose, 0.003, 1)
        smooth(nose)

    # --- Rivets Scattered on Hull ---
    for i in range(16):
        a = math.radians(i * 22.5)
        xx = rng.uniform(-0.22, 0.20)
        t = (xx + length/2) / length
        r_at_x = radius_front + t * (radius_rear - radius_front) + 0.01
        yy = r_at_x * math.cos(a)
        zz = r_at_x * math.sin(a)
        riv = sphere(f"rivet_body_{i}", 0.0045, (xx, yy, zz), segments=6, rings=4, mat="hull_metal")
        smooth(riv)

    # --- Mounting Brackets near Base (Bottom) ---
    for i in range(4):
        xx = rng.uniform(-0.18, 0.18)
        yy = rng.uniform(-0.1, 0.1)
        # Base Z approx -radius_front (0.15) at front, -radius_rear (0.12) at rear
        t = (xx + length/2) / length
        base_z = -(radius_front + t * (radius_rear - radius_front)) - 0.015
        br = box(f"bracket_{i}", (0.035, 0.02, 0.025),
                 (xx, yy, base_z), mat="hull_metal")
        bevel(br, 0.003, 1)
        smooth(br)