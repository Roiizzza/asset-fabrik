import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions (Target: 0.8 x 0.05 x 0.6) ---
    W, D, H = 0.8, 0.05, 0.6
    # Base centered at Y=D/2=0.025
    cx, cy, cz = 0.0, D * 0.5, 0.0
    base_thick = 0.015
    front_y = cy + base_thick * 0.5  # 0.0325
    back_y = cy - base_thick * 0.5   # 0.0175
    
    MAT_RUST = "rusted_metal"
    MAT_PAINT = "paint"
    MAT_BOLT = "bolt_metal"
    LOW_SEG = 6  # Low poly segments for cylinders
    
    # --- 1. Background Plaque (Base) ---
    base = box("base_plaque", (W, base_thick, H), (cx, cy, cz), (0, 0, 0), mat=MAT_RUST)
    bevel(base, 0.003)
    
    # --- 2. Folded Edge Lips (Front Face Only) ---
    lip_h = 0.008
    lip_t = 0.002
    lip_y_base = front_y + lip_t * 0.5
    
    # Vertical Lips
    for side, x_pos in [("left", cx - W*0.5), ("right", cx + W*0.5)]:
        lip = box(f"lip_v_{side}", (lip_t, lip_h, H), (x_pos, lip_y_base, cz), (90, 0, 0), mat=MAT_RUST)
        bevel(lip, 0.001)
        lip.rotation_euler = (math.radians(90 + rng.uniform(-2, 2)), 
                              math.radians(rng.uniform(-1, 1)), 
                              math.radians(rng.uniform(-1, 1)))
    
    # Horizontal Lips
    for side, z_pos in [("bottom", cz - H*0.5), ("top", cz + H*0.5)]:
        lip = box(f"lip_h_{side}", (W, lip_h, lip_t), (cx, lip_y_base, z_pos), (90, 0, 0), mat=MAT_RUST)
        bevel(lip, 0.001)
        lip.rotation_euler = (math.radians(90 + rng.uniform(-2, 2)), 
                              math.radians(rng.uniform(-1, 1)), 
                              math.radians(rng.uniform(-1, 1)))

    # --- 3. Two Overlapping Rusted Plates (Layers) ---
    plate_t = 0.005
    plate_y_start = front_y + lip_t + 0.001 # 0.0355
    
    plates_data = [
        {"scale": (0.85, 0.82), "offset": (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02)), "y_off": 0.002},
        {"scale": (0.65, 0.60), "offset": (rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)), "y_off": 0.010},
    ]
    
    max_plate_y = plate_y_start
    for i, p in enumerate(plates_data):
        pw, ph = W * p["scale"][0], H * p["scale"][1]
        px, pz = cx + p["offset"][0], cz + p["offset"][1]
        py = plate_y_start + p["y_off"]
        max_plate_y = max(max_plate_y, py + plate_t * 0.5)
        
        plate = box(f"plate_{i}", (pw, plate_t, ph), (px, py, pz), (0, 0, 0), mat=MAT_RUST)
        bevel(plate, 0.002)
        plate.rotation_euler = (math.radians(rng.uniform(-1.5, 1.5)), 
                                math.radians(rng.uniform(-1.5, 1.5)), 
                                math.radians(rng.uniform(-2.5, 2.5)))

    # --- 4. Four Corner Bolts (Hex, Low Poly, No Bevel) ---
    bolt_r = 0.01
    bolt_len = (max_plate_y + 0.008) - back_y # Pierce through to frame top approx
    bolt_cy = back_y + bolt_len * 0.5
    inset = 0.035
    
    bolt_positions = [
        (-W*0.5 + inset, -H*0.5 + inset),
        ( W*0.5 - inset, -H*0.5 + inset),
        (-W*0.5 + inset,  H*0.5 - inset),
        ( W*0.5 - inset,  H*0.5 - inset),
    ]
    
    for i, (bx, bz) in enumerate(bolt_positions):
        # Shaft
        bolt = cylinder(f"bolt_{i}", bolt_r, bolt_len, 
                        (cx + bx, bolt_cy, cz + bz), (90, 0, 0), vertices=LOW_SEG, mat=MAT_BOLT)
        smooth(bolt, True)
        # Head (Front)
        head = cylinder(f"bolt_h_{i}", bolt_r * 1.7, 0.004, 
                        (cx + bx, max_plate_y + 0.008 + 0.002, cz + bz), (90, 0, 0), vertices=LOW_SEG, mat=MAT_BOLT)
        smooth(head, True)
        # Nut (Back)
        nut = cylinder(f"bolt_n_{i}", bolt_r * 1.2, 0.003, 
                       (cx + bx, back_y - 0.0015, cz + bz), (90, 0, 0), vertices=5, mat=MAT_BOLT)
        smooth(nut, True)

    # --- 5. Front Central Emblem (Backing + Paint) ---
    emblem_y = max_plate_y + 0.006
    # Backing
    e_back = box("emblem_back", (0.28, 0.004, 0.28), (cx, emblem_y, cz), (0, 0, 0), mat=MAT_RUST)
    bevel(e_back, 0.002)
    # Paint
    e_paint_y = emblem_y + 0.002 + 0.0015
    e_paint = box("emblem_paint", (0.18, 0.003, 0.12), (cx, e_paint_y, cz), (0, 0, 0), mat=MAT_PAINT)
    bevel(e_paint, 0.001)

    # --- 6. Backside Emblem (Flat) ---
    back_emb_y = back_y - 0.003 - 0.002 # Behind base
    b_back = box("back_emblem", (0.18, 0.004, 0.12), (cx, back_emb_y, cz), (0, 0, 0), mat=MAT_RUST)
    bevel(b_back, 0.002)
    b_paint = box("back_paint", (0.14, 0.002, 0.09), (cx, back_emb_y - 0.002 - 0.001, cz), (0, 0, 0), mat=MAT_PAINT)
    bevel(b_paint, 0.001)

    # --- 7. Rough Frame Around Edge (Front, on Plates) ---
    frame_w = 0.03
    frame_d = 0.008
    frame_t = 0.008
    frame_y = max_plate_y + frame_d * 0.5 + 0.003
    
    # Verticals
    for side, x_pos in [("L", cx - W*0.5 + frame_w*0.5), ("R", cx + W*0.5 - frame_w*0.5)]:
        f = box(f"frame_v_{side}", (frame_w, frame_d, H - frame_w), (x_pos, frame_y, cz), (0, 0, 0), mat=MAT_RUST)
        bevel(f, 0.002)
        f.rotation_euler = (math.radians(rng.uniform(-2,2)), 0, math.radians(rng.uniform(-1,1)))
    
    # Horizontals
    for side, z_pos in [("B", cz - H*0.5 + frame_w*0.5), ("T", cz + H*0.5 - frame_w*0.5)]:
        f = box(f"frame_h_{side}", (W - frame_w*2, frame_d, frame_w), (cx, frame_y, z_pos), (0, 0, 0), mat=MAT_RUST)
        bevel(f, 0.002)
        f.rotation_euler = (math.radians(rng.uniform(-2,2)), 0, math.radians(rng.uniform(-1,1)))

    # --- 8. Random Scrap Details (3 pieces) ---
    for i in range(3):
        sw = rng.uniform(0.04, 0.08)
        sh = rng.uniform(0.04, 0.08)
        sx = rng.uniform(cx - W*0.4, cx + W*0.4)
        sz = rng.uniform(cz - H*0.4, cz + H*0.4)
        sy = frame_y + frame_d*0.5 + rng.uniform(0.002, 0.008)
        
        scrap = box(f"scrap_{i}", (sw, 0.004, sh), (sx, sy, sz), 
                    (0, 0, rng.uniform(0, 360)), mat=MAT_RUST)
        bevel(scrap, 0.001)
        scrap.rotation_euler = (math.radians(rng.uniform(-5,5)), 
                                math.radians(rng.uniform(-5,5)), 
                                scrap.rotation_euler[2])
        
        if rng.random() < 0.3:
            rivet = cylinder(f"scr_riv_{i}", 0.003, 0.006, 
                             (sx, sy + 0.005, sz), (90, 0, 0), vertices=5, mat=MAT_BOLT)
            smooth(rivet, True)