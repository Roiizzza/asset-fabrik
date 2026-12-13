import math
import random

def build():
    rng = random.Random(42)
    MAT_HULL = "hull_metal"
    MAT_SOLAR = "solar_panel"
    MAT_GLASS = "glass"

    # --- Central Sphere (Hull) ---
    # Radius 1.5, Center Z 1.5 -> Top 3.0, Bottom 0.0. Scale Z 0.93 for slight flatten bottom.
    hull = sphere("hull", radius=1.5, loc=(0, 0, 1.5), scale=(1.0, 1.0, 0.93), segments=16, rings=10, mat=MAT_HULL)
    smooth(hull)

    # --- Horizontal Bands (3x Low-Poly Torus) ---
    band_zs = [0.6, 1.5, 2.4]
    band_rivets_data = []
    for z in band_zs:
        r = math.sqrt(max(0, 1.5**2 - (z - 1.5)**2)) * 0.93
        if r > 0.1:
            b = torus(f"band_{z}", major=r, minor=0.03, loc=(0, 0, z), major_seg=12, minor_seg=3, mat=MAT_HULL)
            smooth(b)
            band_rivets_data.append((0, 0, z, r))

    # --- Top Platform (Flat Cylinder) ---
    # Diameter 1.0 (Radius 0.5), Height 0.2. Bottom at Sphere Top (3.0). Center at 3.1.
    plat = cylinder("platform", radius=0.5, depth=0.2, loc=(0, 0, 3.1), vertices=16, mat=MAT_HULL)
    smooth(plat)

    # --- Antenna (Thin Vertical Rod) ---
    # Base on Platform Top (3.2), Height ~1.0. Center at 3.7.
    ant = cylinder("antenna", radius=0.025, depth=1.0, loc=(0, 0, 3.7), vertices=6, mat=MAT_HULL)
    smooth(ant)

    # --- Small Cylinder on Platform (Left of Antenna) ---
    # Height 0.3, Diameter 0.15 (Radius 0.075). Base on Platform Top (3.2). Center at 3.35. X = -0.4.
    sc = cylinder("sensor_cyl", radius=0.075, depth=0.3, loc=(-0.4, 0, 3.35), vertices=8, mat=MAT_HULL)
    smooth(sc)

    # --- Arched Pipe on Platform (Right of Antenna) ---
    # Arch Height 0.4 -> Major Radius 0.2. Minor 0.03. Center on Platform Top (3.2). X = 0.4.
    # Rot X=90 to stand in XZ plane.
    arch = torus("arch_pipe", major=0.2, minor=0.03, loc=(0.4, 0, 3.2), rot=(90, 0, 0), major_seg=12, minor_seg=3, mat=MAT_HULL)
    smooth(arch)

    # --- Hatches (Left & Right) ---
    hatch_radius = 0.45
    hatch_z = 1.5
    lh_x = -1.5
    rh_x = 1.5
    rim_minor = 0.04

    def make_hatch_rim(name, x, rot_y):
        rim = torus(name, major=hatch_radius, minor=rim_minor, loc=(x, 0, hatch_z), rot=(0, rot_y, 0), major_seg=16, minor_seg=3, mat=MAT_HULL)
        smooth(rim)
        return rim

    make_hatch_rim("hatch_rim_L", lh_x, -90)
    make_hatch_rim("hatch_rim_R", rh_x, 90)

    # Hatch Left Interior: Grid (4 Vertical + 4 Horizontal Bars)
    grid_count = 4
    grid_span = hatch_radius * 1.8
    bar_w = 0.02
    bar_d = 0.05
    # Offset from sphere surface (x=-1.5) minus rim (0.04) minus gap (0.01) minus half bar depth
    base_x_L = lh_x - rim_minor - 0.01 - bar_d/2
    
    v_bars = []
    h_bars = []

    for i in range(grid_count):
        y_pos = -grid_span/2 + (i+0.5) * grid_span/grid_count
        # Vertical bars (along Z)
        v_bar = box(f"hatch_L_vbar_{i}", size=(bar_d, bar_w, grid_span), loc=(base_x_L, y_pos, hatch_z), rot=(0, 90, 0), mat=MAT_HULL)
        bevel(v_bar, 0.005)
        smooth(v_bar)
        v_bars.append(v_bar)
        # Horizontal bars (along Y)
        z_pos = hatch_z - grid_span/2 + (i+0.5) * grid_span/grid_count
        h_bar = box(f"hatch_L_hbar_{i}", size=(bar_d, grid_span, bar_w), loc=(base_x_L, 0, z_pos), rot=(0, 90, 0), mat=MAT_HULL)
        bevel(h_bar, 0.005)
        smooth(h_bar)
        h_bars.append(h_bar)

    # Hatch Right Interior: Glass Plate
    plate_w = hatch_radius * 1.4
    plate_h = hatch_radius * 1.4
    plate_d = 0.04
    base_x_R = rh_x + rim_minor + 0.01 + plate_d/2
    plate = box("hatch_R_plate", size=(plate_d, plate_w, plate_h), loc=(base_x_R, 0, hatch_z), rot=(0, 90, 0), mat=MAT_GLASS)
    smooth(plate)

    # --- Rivets (Low Count, Low Poly) ---
    rivet_r = 0.015
    def place_rivets(center_x, center_y, center_z, radius, count, base_name, seg=4, ring=3):
        for i in range(count):
            ang = math.radians(i * 360.0 / count)
            y = radius * math.cos(ang)
            z = radius * math.sin(ang)
            loc = (center_x, center_y + y, center_z + z)
            rv = sphere(f"{base_name}_{i}", radius=rivet_r, loc=loc, segments=seg, rings=ring, mat=MAT_HULL)
            smooth(rv)

    # Hatch Rivets (8 each)
    place_rivets(lh_x, 0, hatch_z, hatch_radius + 0.02, 8, "rivet_L")
    place_rivets(rh_x, 0, hatch_z, hatch_radius + 0.02, 8, "rivet_R")

    # Band Rivets (4 each)
    for (cx, cy, cz, r) in band_rivets_data:
        place_rivets(cx, cy, cz, r, 4, f"rivet_band_{cz}")

    # Platform Edge Rivets (8)
    place_rivets(0, 0, 3.15, 0.48, 8, "rivet_plat")

    # --- Solar Panels (4 Boxes, Pairs Left/Right, Slightly Tilted Outwards/Up) ---
    panel_w = 2.2  # X span
    panel_h = 1.6  # Z span
    panel_d = 0.06 # Y thickness
    # Left Pair: Center X = -1.5 (sphere) - 0.15 (gap) - 1.1 (half panel) = -2.75
    # Face Outwards (-X) -> Rot Y ~180. Tilt Up -> Rot Y 165 / 195 (or Rot X). Use Rot Y for yaw.
    left_cx = -2.75
    for i, z_off in enumerate([0.6, -0.6]):
        # Yaw 165 (tilted up/back), 195 (tilted down/back) -> 165 and -165 (195)
        yaw = 165 if i == 0 else -165
        p = box(f"solar_L_{i}", size=(panel_w, panel_d, panel_h), loc=(left_cx, 0, hatch_z + z_off), rot=(0, yaw, 0), mat=MAT_SOLAR)
        bevel(p, 0.01)
        smooth(p)
    # Right Pair: Center X = 2.75. Face Outwards (+X) -> Rot Y 0. Tilt Up -> Rot Y 15 / -15.
    right_cx = 2.75
    for i, z_off in enumerate([0.6, -0.6]):
        yaw = 15 if i == 0 else -15
        p = box(f"solar_R_{i}", size=(panel_w, panel_d, panel_h), loc=(right_cx, 0, hatch_z + z_off), rot=(0, yaw, 0), mat=MAT_SOLAR)
        bevel(p, 0.01)
        smooth(p)

    # --- Small Box under Left Hatch ---
    # Size 0.4 x 0.3 x 0.3 (X, Y, Z). Attached at X=-1.5. Center X = -1.5 - 0.2 = -1.7.
    # "Under" -> Z lower than hatch (1.5). Center Z = 1.0.
    box_w, box_d, box_h = 0.4, 0.3, 0.3
    bx = -1.7
    bz = 1.0
    small_box = box("aux_box", size=(box_w, box_d, box_h), loc=(bx, 0, bz), mat=MAT_HULL)
    bevel(small_box, 0.02)
    smooth(small_box)

    # --- Landing Struts (4 Low-Poly Cylinders) ---
    strut_r = 0.08
    strut_h = 0.35
    strut_z = strut_h / 2.0 # Bottom at 0.0
    # Positions at ~70% sphere radius (1.05) on X/Y axes
    positions = [(1.05, 0), (-1.05, 0), (0, 1.05), (0, -1.05)]
    for i, (x, y) in enumerate(positions):
        s = cylinder(f"strut_{i}", radius=strut_r, depth=strut_h, loc=(x, y, strut_z), vertices=8, mat=MAT_HULL)
        smooth(s)