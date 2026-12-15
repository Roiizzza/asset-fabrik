import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions & Placement (Z-up, bottom at z=0) ---
    # Target size_m: [0.4, 0.4, 1.0]
    total_h = 1.0
    base_lower_h = 0.15
    base_upper_h = 0.10
    body_h = 0.65  # Adjusted to reach total height with rings
    body_bottom_z = base_lower_h + base_upper_h  # 0.25
    body_top_z = body_bottom_z + body_h          # 0.90
    
    base_lower_r = 0.20  # Width ~0.4 fits spec
    base_upper_r = 0.16
    body_r_bottom = base_upper_r                 # 0.16
    body_r_top = 0.07
    
    # Rear Flange: 8-sided, Diameter 0.35 -> Radius 0.175
    flange_r = 0.175
    flange_depth = 0.04
    # Position: Left-Rear on body at mid-height (z=0.55)
    flange_z = body_bottom_z + body_h * 0.5      
    # Body radius at flange_z: 0.16 - (0.16-0.07)*0.5 = 0.115
    body_r_at_flange = body_r_bottom - (body_r_bottom - body_r_top) * 0.5
    # Normal vector Left-Rear (-1, -1, 0) normalized
    nx, ny = -0.7071, -0.7071
    # Flange center sits on body surface + half depth along normal
    flange_cx = nx * (body_r_at_flange + flange_depth/2)
    flange_cy = ny * (body_r_at_flange + flange_depth/2)
    
    # Front Ring: Thick segmented ring, Outer Diam 0.25 -> Major Radius 0.125, Tube Radius 0.04
    front_ring_major = 0.125
    front_ring_minor = 0.04
    # Position: Front-Right (+X, +Y) at body top
    # Offset from body center so ring surrounds the opening
    front_ring_offset = 0.06
    front_ring_cx = front_ring_offset
    front_ring_cy = front_ring_offset
    front_ring_z = body_top_z
    
    glow_minor = 0.006
    strip_thick = 0.01
    
    # --- Materials ---
    MAT_METAL = "conduit_metal"
    MAT_CONNECTOR = "connector_metal"
    MAT_GLOW = "glow_strip"
    
    # --- Lower Base Ring (Wide) ---
    base_lower = cylinder("base_lower", base_lower_r, base_lower_h, 
                          (0, 0, base_lower_h/2), mat=MAT_METAL, vertices=16)
    bevel(base_lower, 0.015)
    smooth(base_lower)
    
    # --- Upper Base Ring (Narrow) ---
    base_upper = cylinder("base_upper", base_upper_r, base_upper_h, 
                          (0, 0, base_lower_h + base_upper_h/2), mat=MAT_METAL, vertices=16)
    bevel(base_upper, 0.015)
    smooth(base_upper)
    
    # --- Glow Strip Base (Horizontal ring around lower base middle) ---
    glow_base = torus("glow_base", base_lower_r, glow_minor, 
                      (0, 0, base_lower_h/2), mat=MAT_GLOW, major_seg=24, minor_seg=6)
    smooth(glow_base)
    
    # --- Main Body (Truncated Cone, Octagonal for hard surface) ---
    body = cone("main_body", body_r_bottom, body_r_top, body_h, 
                (0, 0, body_bottom_z + body_h/2), mat=MAT_METAL, vertices=8)
    bevel(body, 0.015)
    smooth(body)
    
    # --- Glow Strip Top (Curved ring on upper body) ---
    # Radius at z=0.75 (upper third of body)
    # Body local z = 0.75 - 0.25 = 0.5. Fraction 0.5/0.65 = 0.77
    r_at_glow = body_r_bottom - (body_r_bottom - body_r_top) * 0.77
    glow_top = torus("glow_top", r_at_glow, glow_minor, 
                     (0, 0, 0.75), mat=MAT_GLOW, major_seg=24, minor_seg=6)
    smooth(glow_top)
    
    # --- Rear Flange (Octagonal Ring Flange) ---
    # Using a short cylinder (disk) for the flange plate. 
    # Orientation: Normal (-1,-1,0) -> Rot Z=45 (align octagon), Rot Y=-90 (point along -X)
    flange = cylinder("rear_flange", flange_r, flange_depth, 
                      (flange_cx, flange_cy, flange_z), 
                      rot=(0, -90, 45), vertices=8, mat=MAT_METAL)
    bevel(flange, 0.01)
    smooth(flange)
    
    # --- Glow Strip Left (Vertical on Flange Face) ---
    # Face center = Flange center + Normal * (Depth/2)
    face_x = flange_cx + nx * flange_depth/2
    face_y = flange_cy + ny * flange_depth/2
    # Vertical strip (World Z) on face. Width 0.02, Height 0.2
    # Local coords on face: X=Horizontal (along flange edge), Y=Vertical (World Z), Z=Normal
    # We place a box at face center, rotated to face normal.
    # Box dims: (thickness, width, height) -> (0.01, 0.02, 0.2)
    # Rot: Align Box Z to Normal (-1,-1,0). Box Y to World Z.
    # Rot Z=45 (aligns box X to flange horizontal), Rot Y=-90 (points box Z to -X), then Rot Z=45? 
    # Simpler: Rot Y=-90, Rot Z=45 matches flange orientation. Box Z is normal. Box Y is World Z.
    strip_left = box("glow_left", (strip_thick, 0.02, 0.2), 
                     (face_x, face_y, flange_z), 
                     rot=(0, 0, 45), mat=MAT_GLOW) # Rot Z=45 aligns width to flange horizontal
    # Correction: Box rot=(0,0,45) means Box X->(0.7,0.7), Box Y->(-0.7,0.7), Box Z->(0,0,1).
    # We need Box Z -> Normal (-0.7,-0.7,0). Box Y -> World Z (0,0,1).
    # So Box X -> Cross(Box Y, Box Z) = (0.7, -0.7, 0).
    # This is Rot Z=-45, Rot Y=90? Let's use the flange rot: (0, -90, 45).
    strip_left = box("glow_left", (strip_thick, 0.02, 0.2), 
                     (face_x, face_y, flange_z), 
                     rot=(0, -90, 45), mat=MAT_GLOW)
    bevel(strip_left, 0.002)
    smooth(strip_left)
    
    # --- Rivets on Flange Face (8 evenly distributed) ---
    rivet_r = 0.01 # Diam 0.02
    # On face circle radius ~0.12
    rivet_circle_r = 0.12
    for i in range(8):
        ang = i * (2*math.pi/8)
        # Local face coords: X horizontal (along flange edge), Y vertical (World Z)
        # Face X axis: (0.707, -0.707, 0) [Cross(WorldZ, Normal)]
        # Face Y axis: (0, 0, 1)
        # Normal: (-0.707, -0.707, 0)
        fx = rivet_circle_r * math.cos(ang)
        fy = rng.uniform(-0.08, 0.08) # Vertical jitter
        # World pos = FaceCenter + fx * FaceX + fy * FaceY
        rx = face_x + fx * 0.7071
        ry = face_y - fx * 0.7071
        rz = flange_z + fy
        rivet = sphere(f"rivet_{i}", rivet_r, (rx, ry, rz), segments=6, rings=4, mat=MAT_METAL)
        smooth(rivet)
    
    # --- Front Ring (Thick segmented ring, Connector Metal) ---
    # Position: Front-Right (+X, +Y) at body top
    # Orientation: Flat ring facing Up (Z-up) or Forward? "Öffnung nach vorne" -> Ring lies in XZ plane? 
    # "Runder Ring um Öffnung" usually sits like a washer. Normal along Body Axis (Z) or Forward (Y)?
    # "Vorne rechts" suggests the opening is on the side. Ring normal points Forward-Right.
    # Let's assume Ring Normal = (1, 1, 0) normalized.
    fr_nx, fr_ny = 0.7071, 0.7071
    front_ring = torus("front_ring", front_ring_major, front_ring_minor, 
                       (front_ring_cx, front_ring_cy, front_ring_z), 
                       rot=(90, 0, -45), mat=MAT_CONNECTOR, major_seg=8, minor_seg=8) 
    # Rot X=90 makes torus flat (XY plane). Rot Z=-45 aligns segments to Front-Right.
    # Normal becomes (0,0,1) -> Rot Z=-45 -> (0,0,1). Rot Y=0. 
    # To get Normal (0.7, 0.7, 0): Rot Y=90 (Normal->X), Rot Z=-45 (Normal->(0.7,0.7,0)).
    front_ring = torus("front_ring", front_ring_major, front_ring_minor, 
                       (front_ring_cx, front_ring_cy, front_ring_z), 
                       rot=(0, 90, -45), mat=MAT_CONNECTOR, major_seg=8, minor_seg=8)
    bevel(front_ring, 0.008)
    smooth(front_ring)
    
    # --- Glow Strip Front (Short strip on lower Front Ring) ---
    # At bottom of ring (local -Y), facing Forward-Right.
    # Ring Center + Normal * (-Minor) + Up * 0?
    strip_f_x = front_ring_cx - fr_ny * front_ring_minor # Normal Y component
    strip_f_y = front_ring_cy - fr_nx * front_ring_minor # Normal X component? Wait. Normal=(0.7,0.7). Bottom is -Normal.
    strip_f_x = front_ring_cx - fr_nx * front_ring_minor
    strip_f_y = front_ring_cy - fr_ny * front_ring_minor
    strip_f_z = front_ring_z
    # Box aligned with ring face (Normal). Width 0.05, Height 0.03, Thick 0.01
    strip_front = box("glow_front", (0.05, strip_thick, 0.03), 
                      (strip_f_x, strip_f_y, strip_f_z), 
                      rot=(0, 90, -45), mat=MAT_GLOW)
    bevel(strip_front, 0.002)
    smooth(strip_front)
    
    # --- Internal Support Ribs (Inside main body) ---
    for i, z_frac in enumerate([0.25, 0.5, 0.75]):
        z = body_bottom_z + z_frac * body_h
        r_at_z = body_r_bottom - (body_r_bottom - body_r_top) * z_frac
        # Cross shape
        rib1 = box(f"rib_{i}_a", (r_at_z*2, 0.008, 0.02), (0, 0, z), mat=MAT_METAL)
        rib2 = box(f"rib_{i}_b", (0.008, r_at_z*2, 0.02), (0, 0, z), mat=MAT_METAL)
        bevel(rib1, 0.001)
        bevel(rib2, 0.001)
        smooth(rib1)
        smooth(rib2)
    
    # --- Cylindrical Ports (Side linking ports) ---
    port_z = flange_z
    port_r = 0.03
    port_d = 0.06
    # Ports on sides (+X, -X) at mid height, slightly outside body radius
    body_r_mid = body_r_at_flange
    for side, x in [(1, body_r_mid*1.2), (-1, -body_r_mid*1.2)]:
        port = cylinder(f"port_{side}", port_r, port_d, 
                        (x, 0, port_z), rot=(0, 90, 0), vertices=8, mat=MAT_METAL)
        bevel(port, 0.005)
        smooth(port)