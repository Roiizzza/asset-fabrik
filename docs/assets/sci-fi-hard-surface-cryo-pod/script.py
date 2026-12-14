import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    TOTAL_H = 2.3
    BASE_R = 0.55
    BASE_H = 0.25
    TUBE_R = 0.45
    TUBE_H = 1.55
    DOME_H = 0.5
    INNER_R = 0.40
    INNER_H = 1.45
    
    # Z-levels
    Z_BASE_BOT = 0.0
    Z_BASE_TOP = BASE_H
    Z_TUBE_BOT = BASE_H
    Z_TUBE_TOP = BASE_H + TUBE_H
    Z_INNER_BOT = BASE_H + 0.05
    Z_INNER_TOP = Z_TUBE_TOP - 0.05
    Z_DOME_BOT = Z_TUBE_TOP
    Z_DOME_TOP = Z_DOME_BOT + DOME_H
    
    MAT_WHITE = "white_composite"
    MAT_GLASS = "reinforced_glass"
    MAT_METAL = "gunmetal_trim"
    
    # --- Base Unit ---
    base = cylinder("base", BASE_R, BASE_H, (0, 0, BASE_H/2), mat=MAT_WHITE, vertices=16)
    bevel(base, 0.015, segments=2)
    smooth(base)
    
    # Base Cooling Fins (Vertical ribs around base circumference)
    fin_count = 24
    fin_h = BASE_H * 0.9
    fin_w = 0.015
    fin_d = 0.08
    for i in range(fin_count):
        a = math.radians(i * 360.0 / fin_count)
        x = (BASE_R + fin_d/2) * math.cos(a)
        y = (BASE_R + fin_d/2) * math.sin(a)
        rot_z = math.degrees(a)
        fin = box(f"base_fin_{i}", (fin_w, fin_d, fin_h), (x, y, BASE_H/2), (0, 0, rot_z), mat=MAT_WHITE)
        bevel(fin, 0.003, segments=1)
        smooth(fin)
    
    # Floor Ring (Transition Base -> Tube)
    ring = torus("floor_ring", TUBE_R + 0.02, 0.02, (0, 0, Z_BASE_TOP), mat=MAT_WHITE, major_seg=24, minor_seg=6)
    smooth(ring)
    
    # --- Inner Cylinder (Ribbed) ---
    inner = cylinder("inner_tube", INNER_R, INNER_H, (0, 0, Z_INNER_BOT + INNER_H/2), mat=MAT_WHITE, vertices=16)
    smooth(inner)
    # Inner Ribs (Horizontal rings)
    rib_count = 6
    for i in range(rib_count):
        t = (i + 1) / (rib_count + 1)
        z = Z_INNER_BOT + t * INNER_H
        rib = torus(f"inner_rib_{i}", INNER_R + 0.005, 0.008, (0, 0, z), mat=MAT_WHITE, major_seg=16, minor_seg=4)
        smooth(rib)
    
    # --- Glass Cylinder ---
    glass = cylinder("glass_tube", TUBE_R, TUBE_H, (0, 0, Z_TUBE_BOT + TUBE_H/2), mat=MAT_GLASS, vertices=24)
    smooth(glass)
    
    # Door Frame (Thin ring on tube)
    frame_z = Z_TUBE_BOT + TUBE_H * 0.5
    frame = torus("door_frame", TUBE_R + 0.005, 0.015, (0, 0, frame_z), mat=MAT_METAL, major_seg=24, minor_seg=6)
    smooth(frame)
    # Frame vertical bars (2 sides)
    for side in [-1, 1]:
        bar = box(f"frame_bar_{side}", (0.01, 0.02, TUBE_H * 0.8), (side * (TUBE_R + 0.01), 0, frame_z), mat=MAT_METAL)
        bevel(bar, 0.002, segments=1)
        smooth(bar)
    
    # --- Cooling Fin Rows (Mid-section, radiating) ---
    row_z_positions = [Z_TUBE_BOT + TUBE_H * 0.3, Z_TUBE_BOT + TUBE_H * 0.5, Z_TUBE_BOT + TUBE_H * 0.7]
    fins_per_row = 8
    fin_len = 0.25
    fin_thick = 0.01
    fin_height = 0.15
    for r_idx, z in enumerate(row_z_positions):
        for i in range(fins_per_row):
            a = math.radians(i * 360.0 / fins_per_row + rng.uniform(-2, 2))
            x = (TUBE_R + 0.01) * math.cos(a)
            y = (TUBE_R + 0.01) * math.sin(a)
            # Fin extends radially outward
            cx = x + (fin_len/2) * math.cos(a)
            cy = y + (fin_len/2) * math.sin(a)
            rot_z = math.degrees(a)
            fin = box(f"cool_fin_{r_idx}_{i}", (fin_thick, fin_len, fin_height), (cx, cy, z), (0, 0, rot_z), mat=MAT_WHITE)
            bevel(fin, 0.002, segments=1)
            smooth(fin)
    
    # --- Top Dome (Flattened Cone) ---
    dome = cone("dome", TUBE_R, 0.08, DOME_H, (0, 0, Z_DOME_BOT + DOME_H/2), mat=MAT_WHITE, vertices=16)
    bevel(dome, 0.01, segments=2)
    smooth(dome)
    # Dome Top Cap (Small cylinder)
    cap = cylinder("dome_cap", 0.08, 0.04, (0, 0, Z_DOME_TOP + 0.02), mat=MAT_METAL, vertices=12)
    bevel(cap, 0.005, segments=1)
    smooth(cap)
    
    # --- Control Panel (Front Base) ---
    panel_w, panel_d, panel_h = 0.35, 0.12, 0.25
    panel_x = 0
    panel_y = BASE_R + panel_d/2 - 0.02 # Slightly in front of base
    panel_z = BASE_H * 0.5
    panel = box("control_panel", (panel_w, panel_d, panel_h), (panel_x, panel_y, panel_z), mat=MAT_WHITE)
    bevel(panel, 0.01, segments=2)
    smooth(panel)
    
    # Panel Display (Inset)
    disp = box("display", (0.2, 0.01, 0.12), (panel_x, panel_y + panel_d/2, panel_z), mat=MAT_METAL)
    smooth(disp)
    # Green Button (Small cylinder)
    btn = cylinder("button", 0.015, 0.01, (panel_x + 0.12, panel_y + panel_d/2 + 0.005, panel_z - 0.05), (90, 0, 0), mat=MAT_METAL, vertices=8)
    smooth(btn)
    # Status Lights (Tiny spheres)
    for i in range(4):
        lx = panel_x - 0.1 + i * 0.065
        ly = panel_y + panel_d/2 + 0.005
        lz = panel_z + 0.08
        light = sphere(f"status_light_{i}", 0.008, (lx, ly, lz), mat=MAT_METAL, segments=6, rings=4)
        smooth(light)
    
    # Handle / Lever on Panel (Right side)
    handle_base = box("handle_base", (0.02, 0.03, 0.04), (panel_x + panel_w/2 - 0.01, panel_y + panel_d/2, panel_z), mat=MAT_METAL)
    smooth(handle_base)
    handle_lever = cylinder("handle_lever", 0.008, 0.1, (panel_x + panel_w/2, panel_y + panel_d/2 + 0.02, panel_z + 0.02), (0, -30, 0), mat=MAT_METAL, vertices=6)
    smooth(handle_lever)
    
    # --- Pipe Connectors (Rear) ---
    pipe_r = 0.03
    pipe_l = 0.15
    pipe_z = Z_TUBE_BOT + TUBE_H * 0.2
    for i in range(3):
        angle = math.radians(180 + (i-1) * 30) # Rear, spread slightly
        px = (TUBE_R + 0.02) * math.cos(angle)
        py = (TUBE_R + 0.02) * math.sin(angle)
        pz = pipe_z + i * 0.2
        rot_y = math.degrees(angle) - 90
        pipe = cylinder(f"pipe_{i}", pipe_r, pipe_l, (px, py, pz), (0, rot_y, 0), mat=MAT_METAL, vertices=8)
        bevel(pipe, 0.003, segments=1)
        smooth(pipe)
        # Pipe flange
        flange = cylinder(f"pipe_flange_{i}", pipe_r + 0.01, 0.01, (px + (pipe_l/2)*math.cos(angle), py + (pipe_l/2)*math.sin(angle), pz), (0, rot_y, 0), mat=MAT_METAL, vertices=8)
        smooth(flange)
    
    # --- Internal Brackets / Struts (Vertical inside tube) ---
    strut_count = 4
    for i in range(strut_count):
        a = math.radians(i * 360.0 / strut_count)
        x = INNER_R * 0.7 * math.cos(a)
        y = INNER_R * 0.7 * math.sin(a)
        strut = cylinder(f"strut_{i}", 0.015, INNER_H, (x, y, Z_INNER_BOT + INNER_H/2), mat=MAT_WHITE, vertices=6)
        smooth(strut)
    
    # --- Rivets / Bolts (Details on Base and Dome) ---
    rivet_r = 0.006
    # Base rivets (around perimeter)
    for i in range(16):
        a = math.radians(i * 22.5)
        x = (BASE_R - 0.03) * math.cos(a)
        y = (BASE_R - 0.03) * math.sin(a)
        z = BASE_H * 0.5
        rivet = sphere(f"rivet_base_{i}", rivet_r, (x, y, z), mat=MAT_METAL, segments=6, rings=4)
        smooth(rivet)
    # Dome rivets (around base of dome)
    for i in range(12):
        a = math.radians(i * 30)
        x = (TUBE_R - 0.02) * math.cos(a)
        y = (TUBE_R - 0.02) * math.sin(a)
        z = Z_DOME_BOT + 0.02
        rivet = sphere(f"rivet_dome_{i}", rivet_r, (x, y, z), mat=MAT_METAL, segments=6, rings=4)
        smooth(rivet)
    # Panel rivets (corners)
    for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1)]:
        x = panel_x + dx * (panel_w/2 - 0.02)
        y = panel_y + dy * (panel_d/2)
        z = panel_z + dy * (panel_h/2 - 0.02)
        rivet = sphere(f"rivet_panel_{dx}_{dy}", rivet_r, (x, y, z), mat=MAT_METAL, segments=6, rings=4)
        smooth(rivet)

    # --- Cables (Rear, connecting pipes to base) ---
    cable_r = 0.008
    for i in range(2):
        a = math.radians(180 + (i-0.5) * 40)
        sx = (BASE_R - 0.05) * math.cos(a)
        sy = (BASE_R - 0.05) * math.sin(a)
        sz = BASE_H * 0.8
        ex = (TUBE_R + 0.05) * math.cos(a)
        ey = (TUBE_R + 0.05) * math.sin(a)
        ez = Z_TUBE_BOT + TUBE_H * 0.15
        # Simple cylinder approximating cable curve (straight line for low poly)
        dx, dy, dz = ex-sx, ey-sy, ez-sz
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        mx, my, mz = (sx+ex)/2, (sy+ey)/2, (sz+ez)/2
        rot_y = math.degrees(math.atan2(dx, dy))
        rot_x = -math.degrees(math.atan2(dz, math.sqrt(dx*dx+dy*dy)))
        cable = cylinder(f"cable_{i}", cable_r, length, (mx, my, mz), (rot_x, rot_y, 0), mat=MAT_METAL, vertices=5)
        smooth(cable)