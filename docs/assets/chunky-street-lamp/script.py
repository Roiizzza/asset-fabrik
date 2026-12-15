import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    total_h = 3.5
    base_h = 0.3
    base_w = 0.45
    pole_r = 0.1
    pole_h = 2.0
    housing_h = 0.35
    housing_w = 0.35
    collar_h = 0.08
    collar_r = 0.13
    globe_r = 0.22
    rim_major = 0.28
    rim_minor = 0.025
    dome_r = 0.14
    finial_h = 0.08
    finial_r = 0.03
    
    # Z positions (bottom at 0)
    z_base_bot = 0
    z_base_top = base_h
    z_pole_bot = z_base_top
    z_pole_top = z_pole_bot + pole_h
    z_housing_bot = z_pole_top
    z_housing_top = z_housing_bot + housing_h
    z_housing_mid = (z_housing_bot + z_housing_top) / 2
    z_collar_bot = z_housing_top
    z_collar_top = z_collar_bot + collar_h
    z_globe_center = z_collar_top + globe_r
    z_rim = z_globe_center + globe_r  # sits on top of globe
    z_dome_center = z_rim + dome_r * 0.5  # hemisphere sitting on rim
    z_finial_bot = z_dome_center + dome_r * 0.5
    z_finial_top = z_finial_bot + finial_h
    
    # Materials
    MAT_POLE = "metal_pole"
    MAT_GLASS = "glass_globe"
    MAT_ACCENT = "paint_accent"
    
    # --- Base ---
    base = box("base", (base_w, base_w, base_h), (0, 0, z_base_top / 2), mat=MAT_POLE)
    bevel(base, 0.025, segments=2)
    smooth(base)
    
    # Base Stripe (Yellow)
    stripe_h = 0.025
    stripe = cylinder("base_stripe", base_w / 2 + 0.01, stripe_h, (0, 0, stripe_h / 2), vertices=24, mat=MAT_ACCENT)
    smooth(stripe)
    
    # --- Pole ---
    pole = cylinder("pole", pole_r, pole_h, (0, 0, z_pole_bot + pole_h / 2), vertices=16, mat=MAT_POLE)
    smooth(pole)
    bevel(pole, 0.01, segments=1)  # slight bevel on top/bottom edges
    
    # --- Lantern Housing ---
    housing = box("housing", (housing_w, housing_w, housing_h), (0, 0, z_housing_mid), mat=MAT_POLE)
    bevel(housing, 0.015, segments=2)
    smooth(housing)
    
    # --- Collar (Yellow Ring under Globe) ---
    collar = cylinder("collar", collar_r, collar_h, (0, 0, z_collar_bot + collar_h / 2), vertices=16, mat=MAT_ACCENT)
    smooth(collar)
    
    # --- Glass Globe ---
    globe = sphere("globe", globe_r, (0, 0, z_globe_center), segments=16, rings=10, mat=MAT_GLASS)
    smooth(globe)
    
    # --- Roof Rim (Yellow Torus over Globe) ---
    rim = torus("roof_rim", rim_major, rim_minor, (0, 0, z_rim), major_seg=24, minor_seg=8, mat=MAT_ACCENT)
    smooth(rim)
    
    # --- Dome (Yellow Hemisphere on Rim) ---
    # Use sphere with scale Z=0.5 for hemisphere
    dome = sphere("dome", dome_r, (0, 0, z_dome_center), segments=16, rings=8, scale=(1, 1, 0.5), mat=MAT_ACCENT)
    smooth(dome)
    
    # --- Finial (Cone on Dome) ---
    finial = cone("finial", finial_r, 0.0, finial_h, (0, 0, z_finial_bot + finial_h / 2), vertices=12, mat=MAT_ACCENT)
    smooth(finial)
    
    # --- Decorative Brackets (4x around housing) ---
    bracket_w = 0.12  # radial length
    bracket_d = 0.05  # thickness
    bracket_h = 0.2   # height
    # Distance from center to housing face
    housing_half = housing_w / 2
    pole_to_housing = housing_half - pole_r
    bracket_center_r = pole_r + pole_to_housing / 2
    
    for i in range(4):
        angle = math.radians(i * 90 + 45)  # 45 deg offset to sit on corners
        x = bracket_center_r * math.cos(angle)
        y = bracket_center_r * math.sin(angle)
        # Rotate bracket to point radially
        rot_z = math.degrees(angle)
        b = box(f"bracket_{i}", (bracket_w, bracket_d, bracket_h), (x, y, z_housing_mid), rot=(0, 0, rot_z), mat=MAT_ACCENT)
        bevel(b, 0.008, segments=1)
        smooth(b)
        
        # Bolts on brackets (2 per bracket)
        bolt_r = 0.01
        bolt_d = bracket_d + 0.01  # stick out slightly
        for j, offset in enumerate((-bracket_w / 3, bracket_w / 3)):
            bx = x + offset * math.cos(angle)
            by = y + offset * math.sin(angle)
            bolt = cylinder(f"bolt_{i}_{j}", bolt_r, bolt_d, (bx, by, z_housing_mid), rot=(90, 0, rot_z), vertices=8, mat=MAT_POLE)
            smooth(bolt)
    
    # --- Light Emitter (Front of Housing) ---
    emitter_w = 0.15
    emitter_d = 0.02
    emitter_h = 0.12
    front_y = housing_half + emitter_d / 2
    emitter = box("emitter", (emitter_w, emitter_d, emitter_h), (0, front_y, z_housing_mid), mat=MAT_ACCENT)
    bevel(emitter, 0.005, segments=1)
    smooth(emitter)