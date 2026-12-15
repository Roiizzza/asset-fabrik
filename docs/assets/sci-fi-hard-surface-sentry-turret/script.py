import math
import random

def build():
    rng = random.Random(1)
    
    HULL = "titanium_hull"
    DARK = "dark_accent"
    GLASS = "emitter_glass"
    
    # --- 1. Standfüße (4 Ecken) ---
    # Basis: 0.6 x 0.6 m. Füße an den Ecken: 0.08 breit, 0.06 hoch
    foot_w = 0.08
    foot_h = 0.06
    base_half = 0.3
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        foot = box(f"foot_{i}", size=(foot_w, foot_w, foot_h), 
                   loc=(sx * (base_half - foot_w/2), sy * (base_half - foot_w/2), foot_h/2), mat=HULL)
        bevel(foot, 0.005)
        smooth(foot)
    
    # --- 2. Gelenk / Turret Base (Zylinderstumpf mittig) ---
    joint_h = 0.1
    joint_r = 0.15
    joint_z = foot_h + joint_h/2
    joint = cylinder("joint", radius=joint_r, depth=joint_h, loc=(0, 0, joint_z), mat=HULL, vertices=16)
    bevel(joint, 0.01)
    smooth(joint)
    # Oberer Ring am Gelenk
    ring = torus("joint_ring", major=joint_r*0.9, minor=0.008, loc=(0, 0, foot_h + joint_h - 0.005), rot=(90,0,0), major_seg=16, minor_seg=4, mat=DARK)
    smooth(ring)
    
    # --- 3. Hauptgehäuse (Chassis) ---
    # Größe: ca 0.4 breit, 0.3 tief, 0.5 hoch. Leicht nach vorne geneigt (-X Rotation).
    ch_w, ch_d, ch_h = 0.4, 0.3, 0.5
    ch_z = foot_h + joint_h + ch_h/2  # 0.06 + 0.1 + 0.25 = 0.41
    chassis = box("chassis", size=(ch_w, ch_d, ch_h), loc=(0, 0, ch_z), rot=(-5, 0, 0), mat=HULL)
    bevel(chassis, 0.02)
    smooth(chassis)
    
    # Frontplatte (DARK, leicht versenkt)
    front_plate = box("front_plate", size=(ch_w*0.9, 0.02, ch_h*0.9), 
                      loc=(0, -ch_d/2 - 0.01, ch_z), rot=(-5, 0, 0), mat=DARK)
    bevel(front_plate, 0.005)
    smooth(front_plate)
    
    # Obere Platte (DARK)
    top_plate = box("top_plate", size=(ch_w*0.95, ch_d*0.9, 0.02), 
                    loc=(0, 0, ch_z + ch_h/2 - 0.01), rot=(-5, 0, 0), mat=DARK)
    bevel(top_plate, 0.005)
    smooth(top_plate)
    
    # --- 4. Laufrohre (2 parallele Zylinder, links vorne) ---
    # Länge 0.25, Durchmesser 0.07 (Radius 0.035)
    b_len = 0.25
    b_rad = 0.035
    # Position: Links vorne am Gehäuse. Gehäuse Links: -0.2, Vorne: -0.15 (Center 0,0,0.41 rot -5)
    # Wir platzieren sie relativ zum Gehäusezentrum (0,0,ch_z) und rotieren mit.
    # Einfacher: Absolute Weltkoordinaten berechnen.
    # Gehäuse Front-Unterkante links ca: x=-0.2, y=-0.15, z=ch_z - ch_h/2*cos(5deg) ~ 0.16
    # Laufrohre horizontal (rot 90,0,0), nebeneinander in X.
    barrel_y = -0.15 - b_len/2  # Start an Gehäusefront
    barrel_z = ch_z - 0.05      # Leicht unter Mittellinie
    barrel_x_left = -0.18       # Links vom Zentrum
    spacing = 0.09              # Abstand Mitte-Mitte
    
    for i in range(2):
        bx = barrel_x_left + i * spacing
        # Laufrohr
        b = cylinder(f"barrel_{i}", radius=b_rad, depth=b_len, 
                     loc=(bx, barrel_y, barrel_z), rot=(90, 0, 0), mat=HULL, vertices=12)
        bevel(b, 0.01)
        smooth(b)
        
        # Mündungsbremse (Cone)
        mb = cone(f"muzzle_{i}", radius1=b_rad*1.2, radius2=b_rad*0.6, depth=0.05, 
                  loc=(bx, barrel_y - b_len/2 - 0.025, barrel_z), rot=(90, 0, 0), mat=DARK, vertices=12)
        bevel(mb, 0.005)
        smooth(mb)
        
        # Objektiv (Glassphere)
        lens = sphere(f"lens_{i}", radius=b_rad*0.85, 
                      loc=(bx, barrel_y - b_len/2 - 0.05, barrel_z), segments=10, rings=8, mat=GLASS)
        smooth(lens)
        
        # Ringe (Metallbänder) - 2 Stück pro Rohr
        for r_idx in range(2):
            ry = barrel_y + b_len * (0.25 + r_idx * 0.4)
            band = torus(f"band_{i}_{r_idx}", major=b_rad*1.1, minor=0.006, 
                         loc=(bx, ry, barrel_z), rot=(90, 0, 0), major_seg=12, minor_seg=4, mat=DARK)
            smooth(band)
            
    # --- 5. Seitenkasten (Rechts am Gehäuse) ---
    # 0.2 x 0.2 x 0.15 m, mit Klappen
    box_w, box_d, box_h = 0.2, 0.2, 0.15
    # Gehäuse Rechts: x = 0.2. Kasten daran: Center x = 0.2 + 0.1 = 0.3. Y=0 (zentriert). Z = ch_z (zentriert vertikal)
    side_box = box("side_box", size=(box_w, box_d, box_h), loc=(0.3, 0, ch_z), mat=HULL)
    bevel(side_box, 0.015)
    smooth(side_box)
    
    # Deckel/Klappe oben
    lid = box("side_lid", size=(box_w*1.05, box_d*1.05, 0.025), loc=(0.3, 0, ch_z + box_h/2 + 0.012), mat=DARK)
    bevel(lid, 0.005)
    smooth(lid)
    # Vorderklappe
    flap = box("side_flap", size=(box_w*0.9, 0.02, box_h*0.6), loc=(0.3, box_d/2 + 0.01, ch_z), mat=DARK)
    bevel(flap, 0.005)
    smooth(flap)
    # Verschlussriegel
    latch = box("side_latch", size=(0.02, 0.03, 0.04), loc=(0.3 + box_w/2 - 0.01, box_d/2 + 0.015, ch_z), mat=DARK)
    bevel(latch, 0.002)
    smooth(latch)
    
    # --- 6. Sensor Array (Hinten oben auf Gehäuse) ---
    # Kugel mit Kegel-Linse
    sensor_z = ch_z + ch_h/2 + 0.05
    sensor = sphere("sensor_head", radius=0.04, loc=(0, 0.1, sensor_z), segments=12, rings=8, mat=HULL)
    smooth(sensor)
    sensor_lens = cone("sensor_lens", radius1=0.035, radius2=0, depth=0.04, 
                       loc=(0, 0.14, sensor_z), rot=(-90, 0, 0), vertices=10, mat=GLASS)
    smooth(sensor_lens)
    
    # --- 7. Lüftungsschlitze (Vents) ---
    # Oben auf Gehäuse (hinten)
    vent_top = box("vent_top", size=(0.15, 0.02, 0.06), loc=(0, 0.1, ch_z + ch_h/2 - 0.02), rot=(-5, 0, 0), mat=DARK)
    bevel(vent_top, 0.002)
    smooth(vent_top)
    # Seite Links
    vent_side = box("vent_side", size=(0.02, 0.1, 0.08), loc=(-ch_w/2 - 0.01, 0, ch_z), rot=(-5, 0, 0), mat=DARK)
    bevel(vent_side, 0.002)
    smooth(vent_side)
    # Hinten
    vent_back = box("vent_back", size=(0.15, 0.02, 0.08), loc=(0, ch_d/2 + 0.01, ch_z), rot=(-5, 0, 0), mat=DARK)
    bevel(vent_back, 0.002)
    smooth(vent_back)
    
    # --- 8. Kühlrippen (Heat Sinks) Hinten ---
    for i in range(4):
        hs = box(f"heat_sink_{i}", size=(0.015, 0.05, 0.12), 
                 loc=(0, ch_d/2 + 0.02, ch_z - 0.1 + i * 0.04), rot=(-5, 0, 0), mat=DARK)
        bevel(hs, 0.002)
        smooth(hs)
        
    # --- 9. Nieten (Rivets) an allen Kanten/Platten ---
    rivet_rad = 0.004
    rivet_dep = 0.004
    rivet_verts = 6
    
    def add_rivets_grid(name_prefix, center, size, rot, count_x, count_z, mat=DARK, offset_z=0):
        cx, cy, cz = center
        sx, sy, sz = size
        rx, ry, rz = rot
        # Lokale Koordinaten -> Welt
        for ix in range(count_x):
            for iz in range(count_z):
                # Lokale Position auf der Fläche (z.B. Front: y = -sy/2)
                # Wir machen es einfach: 4 Ecken der Box-Flächen
                pass # Wir nutzen die alte Logik: 4 Ecken pro Box
    
    # Einfacher: Für jede Hauptbox 8 Ecken (oben/unten) + Kantenmitten
    rivet_objects = [
        ("joint", (0,0,joint_z), (joint_r*2, joint_r*2, joint_h)),
        ("chassis", (0,0,ch_z), (ch_w, ch_d, ch_h), (-5,0,0)),
        ("side_box", (0.3, 0, ch_z), (box_w, box_d, box_h)),
        ("front_plate", (0, -ch_d/2 - 0.01, ch_z), (ch_w*0.9, 0.02, ch_h*0.9), (-5,0,0)),
    ]
    
    ridx = 0
    for entry in rivet_objects:
        name = entry[0]
        loc = entry[1]
        size = entry[2]
        rot = entry[3] if len(entry) > 3 else (0,0,0)
        
        cx, cy, cz = loc
        sx, sy, sz = size
        rx, ry, rz = rot
        
        # 8 Ecken der Box
        corners = []
        for ix in (-1, 1):
            for iy in (-1, 1):
                for iz in (-1, 1):
                    lx = ix * sx/2
                    ly = iy * sy/2
                    lz = iz * sz/2
                    # Rotate around Y (ry) then X (rx) - assuming Euler order
                    # Simple approximation: Rotate X then Z (ry is 0 usually)
                    # rx = -5 deg
                    cos_rx = math.cos(math.radians(rx))
                    sin_rx = math.sin(math.radians(rx))
                    # Rotate X
                    ly_r = ly * cos_rx - lz * sin_rx
                    lz_r = ly * sin_rx + lz * cos_rx
                    # Rotate Z (rz)
                    cos_rz = math.cos(math.radians(rz))
                    sin_rz = math.sin(math.radians(rz))
                    lx_r = lx * cos_rz - ly_r * sin_rz
                    ly_f = lx * sin_rz + ly_r * cos_rz
                    lz_f = lz_r
                    
                    wx = cx + lx_r
                    wy = cy + ly_f
                    wz = cz + lz_f
                    corners.append((wx, wy, wz))
        
        for (wx, wy, wz) in corners:
            jx = rng.uniform(-0.003, 0.003)
            jy = rng.uniform(-0.003, 0.003)
            jz = rng.uniform(-0.002, 0.002)
            rv = cylinder(f"rivet_{ridx}", radius=rivet_rad, depth=rivet_dep, 
                          loc=(wx+jx, wy+jy, wz+jz), mat=DARK, vertices=rivet_verts)
            smooth(rv)
            ridx += 1
            
    # Zusätzliche Nieten an Laufrohr-Basis (manuell)
    for i in range(2):
        bx = barrel_x_left + i * spacing
        for r_idx in range(2):
            ry = barrel_y + b_len * (0.1 + r_idx * 0.4)
            rv = cylinder(f"rivet_barrel_{i}_{r_idx}", radius=0.003, depth=0.003, 
                          loc=(bx, ry, barrel_z), mat=DARK, vertices=6)
            smooth(rv)
            ridx += 1

    # --- 10. Kantenverstärkungen (Panel Strips) ---
    # Oben auf Chassis Kanten
    strip_w = 0.01
    strip_h = 0.015
    # Vorne links/rechts vertikal
    for sx in (-1, 1):
        strip = box(f"edge_strip_front_{sx}", size=(strip_w, strip_h, ch_h*0.8), 
                    loc=(sx*ch_w/2, -ch_d/2, ch_z), rot=(-5, 0, 0), mat=DARK)
        smooth(strip)
    # Hinten links/rechts
    for sx in (-1, 1):
        strip = box(f"edge_strip_back_{sx}", size=(strip_w, strip_h, ch_h*0.8), 
                    loc=(sx*ch_w/2, ch_d/2, ch_z), rot=(-5, 0, 0), mat=DARK)
        smooth(strip)
    # Oben vorne/hinten horizontal
    for sy in (-1, 1):
        strip = box(f"edge_strip_top_{sy}", size=(ch_w*0.9, strip_w, strip_h), 
                    loc=(0, sy*ch_d/2, ch_z + ch_h/2), rot=(-5, 0, 0), mat=DARK)
        smooth(strip)