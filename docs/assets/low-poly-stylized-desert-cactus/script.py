import math
import random

def build():
    rng = random.Random(1)
    
    mat_cactus = "cactus_skin"
    mat_flower = "flower_pink"
    mat_ground = "sand_rock"
    
    # --- Dimensions ---
    total_h = 2.0
    trunk_h = 1.7
    trunk_r_bot = 0.13
    trunk_r_top = 0.06
    attach_h = trunk_h * 0.5  # Mittlere Höhe
    
    # --- Trunk (Low poly tapered cylinder/cone, hard edges) ---
    # Vertices=10 for distinct low-poly facets
    trunk = cone("trunk", trunk_r_bot, trunk_r_top, trunk_h,
                 (0, 0, trunk_h / 2), (0, 0, 0), vertices=10, mat=mat_cactus)
    smooth(trunk, False)
    
    # --- Base Root Mound (Flattened low-poly sphere, sand color) ---
    base_r = 0.16
    base = sphere("base_root", base_r, (0, 0, -base_r * 0.3), (0, 0, 0),
                  segments=8, rings=4, scale=(1.0, 1.0, 0.3), mat=mat_ground)
    smooth(base, False)
    
    # --- Ground Mound (Wider, flatter, low poly) ---
    mound_r = 0.42
    mound = sphere("ground_mound", mound_r, (0, 0, -mound_r * 0.6), (0, 0, 0),
                   segments=10, rings=5, scale=(1.3, 1.3, 0.2), mat=mat_ground)
    smooth(mound, False)
    
    # --- Arms (Exactly 2 Arms: Left & Right) ---
    # Specs: ~0.3m thick (diameter) -> radius 0.15m base? No, 0.3m diameter = 0.15 radius. 
    # But trunk base is 0.13 radius. Arms should be thinner. 
    # Reviewer: "ca. 0.3 m dick" -> likely diameter. Radius ~0.07-0.08m. 
    # Length 0.8m. 45° up. Mid height attach.
    arm_configs = [
        {"name": "left", "azimuth": 180, "sign": -1},  # Left (-X)
        {"name": "right", "azimuth": 0, "sign": 1},    # Right (+X)
    ]
    
    # Arm Segments: 2 segments for curve. Total length ~0.8m.
    # Seg 1: 0.45m @ 45° tilt. Seg 2: 0.35m @ 10° tilt (curving up).
    seg_params = [
        (0.45, 45, 0.08, 0.05),  # length, tilt_deg, r_start, r_end
        (0.35, 10, 0.05, 0.025),
    ]
    
    arm_tips = [] # Store (x, y, z, azimuth) for flowers
    
    for cfg in arm_configs:
        az_deg = cfg["azimuth"]
        az = math.radians(az_deg)
        dir_x = math.cos(az)
        dir_y = math.sin(az)
        
        cur_x, cur_y, cur_z = 0.0, 0.0, attach_h
        
        for si, (length, tilt_deg, r1, r2) in enumerate(seg_params):
            tilt = math.radians(tilt_deg)
            # Direction vector components
            dx = dir_x * math.sin(tilt)
            dy = dir_y * math.sin(tilt)
            dz = math.cos(tilt)
            
            # Center of segment
            cx = cur_x + dx * (length / 2)
            cy = cur_y + dy * (length / 2)
            cz = cur_z + dz * (length / 2)
            
            # Rotation for cone (Default axis +Z).
            # Tilt around axis perpendicular to azimuth (Y-axis in local space).
            # Euler XYZ: Rotate Y by -tilt (pitch up), then Z by azimuth (yaw).
            rot = (0, -tilt_deg, az_deg)
            
            seg = cone(f"arm_{cfg['name']}_seg{si}", r1, r2, length,
                       (cx, cy, cz), rot, vertices=8, mat=mat_cactus)
            smooth(seg, False)
            
            # Advance cursor
            cur_x += dx * length
            cur_y += dy * length
            cur_z += dz * length
        
        arm_tips.append((cur_x, cur_y, cur_z, az_deg))
    
    # --- Flowers (Multi-layered on BOTH arm tips) ---
    # "Mehrlagige Blütenform": 3 layered cones (petals) + center
    for i, (tx, ty, tz, az_deg) in enumerate(arm_tips):
        # Layer 1: Large lower petals
        f1 = cone(f"flower_{i}_layer1", 0.09, 0.04, 0.06,
                  (tx, ty, tz + 0.03), (0, 0, 0), vertices=8, mat=mat_flower)
        smooth(f1, False)
        
        # Layer 2: Smaller upper petals
        f2 = cone(f"flower_{i}_layer2", 0.05, 0.01, 0.05,
                  (tx, ty, tz + 0.06 + 0.025), (0, 0, 0), vertices=8, mat=mat_flower)
        smooth(f2, False)
        
        # Layer 3: Center bud (small cone or sphere)
        f3 = cone(f"flower_{i}_center", 0.02, 0.0, 0.03,
                  (tx, ty, tz + 0.11 + 0.015), (0, 0, 0), vertices=6, mat=mat_flower)
        smooth(f3, False)

    # --- NO Spikes / Floating Geometry (Removed per Reviewer) ---