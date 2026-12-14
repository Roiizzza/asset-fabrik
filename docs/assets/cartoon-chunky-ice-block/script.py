import math
import random

def build():
    rng = random.Random(42)
    
    mat_ice = "ice"
    mat_frost = "frost"
    
    # Target size approx 0.5 m cube
    body_h = 0.34
    lid_h = 0.14
    
    body_w = 0.44
    body_d = 0.44
    lid_w = 0.50
    lid_d = 0.50
    
    body_z = body_h / 2
    lid_z = body_h + lid_h / 2
    seam_z = body_h
    
    # --- Main Body: continuous rounded cuboid, no separate base plate ---
    body = box("body", (body_w, body_d, body_h), (0, 0, body_z), mat=mat_ice)
    bevel(body, 0.04, 3)
    smooth(body, True)
    
    # --- Lid: slightly overhanging, frost material ---
    lid = box("lid", (lid_w, lid_d, lid_h), (0, 0, lid_z), mat=mat_frost)
    bevel(lid, 0.04, 3)
    smooth(lid, True)
    
    # --- Wavy melt transition between lid and body (no hard seam) ---
    num_melt_bridges = 16
    for i in range(num_melt_bridges):
        angle = (i / num_melt_bridges) * 2 * math.pi + rng.uniform(-0.12, 0.12)
        r = rng.uniform(0.225, 0.245)
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        z = seam_z + rng.uniform(-0.004, 0.004)
        sz = rng.uniform(0.016, 0.026)
        blob = sphere(f"melt_bridge_{i}", sz, (x, y, z),
                      segments=5, rings=3,
                      scale=(1.0, 1.0, rng.uniform(0.3, 0.5)),
                      mat=mat_frost)
        smooth(blob, True)
    
    # --- Hanging drips on lower edge of lid (~0.02 m long) ---
    num_drips = 16
    for i in range(num_drips):
        angle = (i / num_drips) * 2 * math.pi + rng.uniform(-0.12, 0.12)
        r = rng.uniform(0.245, 0.255)
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        drip_len = 0.02
        drip_r = rng.uniform(0.006, 0.010)
        drip = cone(f"drip_{i}", drip_r, 0.0, drip_len,
                    (x, y, seam_z - drip_len / 2),
                    (180, 0, 0), vertices=6, mat=mat_frost)
        smooth(drip, True)
    
    # --- Frost particles on body ---
    num_frost_body = 18
    for i in range(num_frost_body):
        face = rng.randint(0, 5)
        u = rng.uniform(-0.42, 0.42)
        v = rng.uniform(-0.42, 0.42)
        px, py, pz = 0, 0, 0
        offset = 0.002
        hw, hh, hd = body_w / 2, body_h / 2, body_d / 2
        if face == 0:
            px = hw + offset; py = u * body_w; pz = v * body_h
        elif face == 1:
            px = -hw - offset; py = u * body_w; pz = v * body_h
        elif face == 2:
            py = hd + offset; px = u * body_w; pz = v * body_h
        elif face == 3:
            py = -hd - offset; px = u * body_w; pz = v * body_h
        elif face == 4:
            pz = hh + offset; px = u * body_w; py = v * body_d
        else:
            continue
        pz += body_z
        r = rng.uniform(0.003, 0.007)
        p = sphere(f"frost_body_{i}", r, (px, py, pz),
                   segments=4, rings=3, mat=mat_frost)
        smooth(p, True)
    
    # --- Frost particles on lid ---
    num_frost_lid = 14
    for i in range(num_frost_lid):
        face = rng.randint(0, 5)
        u = rng.uniform(-0.48, 0.48)
        v = rng.uniform(-0.48, 0.48)
        px, py, pz = 0, 0, 0
        offset = 0.002
        hw, hh, hd = lid_w / 2, lid_h / 2, lid_d / 2
        if face == 0:
            px = hw + offset; py = u * lid_w; pz = v * lid_h
        elif face == 1:
            px = -hw - offset; py = u * lid_w; pz = v * lid_h
        elif face == 2:
            py = hd + offset; px = u * lid_w; pz = v * lid_h
        elif face == 3:
            py = -hd - offset; px = u * lid_w; pz = v * lid_h
        elif face == 4:
            pz = hh + offset; px = u * lid_w; py = v * lid_d
        else:
            continue
        pz += lid_z
        r = rng.uniform(0.003, 0.007)
        p = sphere(f"frost_lid_{i}", r, (px, py, pz),
                   segments=4, rings=3, mat=mat_frost)
        smooth(p, True)