import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    # Overall height 2.5m. Pole top at 2.5. Banner bottom at 0.65. Pole bottom = Banner bottom = 0.65.
    pole_top_z = 2.5
    pole_r = 0.05
    crossbar_w = 1.5
    crossbar_d = 0.1
    crossbar_h = 0.1
    crossbar_z = 2.2  # Center of crossbar (upper quarter)
    
    banner_w = 1.4
    banner_d = 0.02
    banner_h = 1.5
    banner_top_z = crossbar_z - crossbar_h / 2  # 2.15
    banner_center_z = banner_top_z - banner_h / 2  # 1.4
    banner_bottom_z = banner_center_z - banner_h / 2  # 0.65
    
    # Pole shortened to end at banner bottom
    pole_bottom_z = banner_bottom_z  # 0.65
    pole_h = pole_top_z - pole_bottom_z  # 1.85
    pole_center_z = pole_bottom_z + pole_h / 2  # 1.575
    
    finial_r = 0.07
    # Metal Bands (Pole-Crossbar): Rings on crossbar flanking pole
    band_pc_r = 0.06
    band_pc_len = 0.12  # Along Y (depth)
    band_pc_x = pole_r + band_pc_r + 0.01  # 0.12
    
    # Metal Bands (Banner-Crossbar): Rings on crossbar at banner edges
    band_bc_r = 0.04
    band_bc_len = 0.14  # Along Y (depth)
    band_bc_x = banner_w / 2  # 0.7
    
    rope_r = 0.008
    rope_len = 0.15
    tassel_h = 0.15
    tassel_r = 0.025
    num_tassels = 7
    
    # --- Materials ---
    MAT_WOOD = "wood_pole"
    MAT_FABRIC = "fabric_banner"
    MAT_METAL = "metal_fittings"
    
    # --- 1. Vertical Pole (Shortened) ---
    pole = cylinder("pole", pole_r, pole_h, (0.0, 0.0, pole_center_z), (0, 0, 0), vertices=16, mat=MAT_WOOD)
    bevel(pole, 0.015)
    smooth(pole, True)
    
    # --- 2. Finial (Top Sphere) ---
    finial = sphere("finial", finial_r, (0.0, 0.0, pole_top_z + finial_r), (0, 0, 0), segments=12, rings=8, mat=MAT_METAL)
    bevel(finial, 0.01)
    smooth(finial, True)
    
    # --- 3. Crossbar ---
    crossbar = box("crossbar", (crossbar_w, crossbar_d, crossbar_h), (0.0, 0.0, crossbar_z), (0, 0, 0), mat=MAT_WOOD)
    bevel(crossbar, 0.02)
    # Flat shading for stylized wood look
    
    # --- 4. Pole-Crossbar Metal Bands (Two Rings on Crossbar, Left/Right of Pole) ---
    # Orientation: Along Y-axis (depth) -> Rotate 90 deg on X
    for x_pos in (-band_pc_x, band_pc_x):
        band = cylinder(f"band_pole_crossbar_{x_pos}", band_pc_r, band_pc_len, (x_pos, 0.0, crossbar_z), (90, 0, 0), vertices=12, mat=MAT_METAL)
        bevel(band, 0.005)
        smooth(band, True)
    
    # --- 5. Banner Fabric ---
    banner = box("banner", (banner_w, banner_d, banner_h), (0.0, 0.0, banner_center_z), (0, 0, 0), mat=MAT_FABRIC)
    bevel(banner, 0.01)
    
    # --- 6. Banner-Crossbar Metal Bands (Two Rings at Banner Top Edges) ---
    # Orientation: Along Y-axis (depth) -> Rotate 90 deg on X
    # Position Z at banner top (crossbar bottom)
    for x_pos in (-band_bc_x, band_bc_x):
        band = cylinder(f"band_banner_crossbar_{x_pos}", band_bc_r, band_bc_len, (x_pos, 0.0, banner_top_z), (90, 0, 0), vertices=12, mat=MAT_METAL)
        bevel(band, 0.005)
        smooth(band, True)
    
    # --- 7. Rope Ties (Two per side: Front/Back of Crossbar) ---
    rope_x_positions = [-banner_w / 2 + 0.1, banner_w / 2 - 0.1]  # Inset from edges
    rope_y_positions = [-crossbar_d / 2, crossbar_d / 2]
    for i, x_pos in enumerate(rope_x_positions):
        for j, y_pos in enumerate(rope_y_positions):
            rope_z = crossbar_z - crossbar_h / 2 - rope_len / 2  # Hanging from crossbar bottom
            rope = cylinder(f"rope_{i}_{j}", rope_r, rope_len, (x_pos, y_pos, rope_z), (0, 0, 0), vertices=8, mat=MAT_METAL)
            bevel(rope, 0.002)
            smooth(rope, True)
    
    # --- 8. Tassels (7 Cones along Bottom Edge of Banner) ---
    tassel_z = banner_bottom_z - tassel_h / 2
    for k in range(num_tassels):
        x_pos = -banner_w / 2 + (banner_w / (num_tassels - 1)) * k
        rot_z = rng.uniform(-5, 5)
        scale_var = rng.uniform(0.9, 1.1)
        ts = cone(f"tassel_{k}", tassel_r * scale_var, 0.0, tassel_h * scale_var, (x_pos, 0.0, tassel_z), (180, 0, rot_z), vertices=8, mat=MAT_FABRIC)
        bevel(ts, 0.005)
        smooth(ts, True)