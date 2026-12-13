import math
import random

def build():
    rng = random.Random(1)
    
    # --- Main Body (Rounded Box / Squircle) ---
    # Size 0.4 x 0.35 x 0.2, centered at z=0.1 so bottom is at 0
    body = box("body", size=(0.4, 0.35, 0.2), loc=(0, 0, 0.1), mat="glow_accent")
    bevel(body, 0.025, segments=3)
    smooth(body)
    
    # --- Front Panel (Screen) ---
    # Inset on front face (y = -0.175), slightly proud
    screen = box("screen", size=(0.3, 0.01, 0.15), loc=(0, -0.18, 0.1), mat="pastel_plastic")
    bevel(screen, 0.005, segments=2)
    smooth(screen)
    
    # --- Antenna (Top) ---
    # Thin cylinder from top of body (z=0.2) up to ~0.5 total height
    ant_base_z = 0.2
    ant_height = 0.3
    antenna = cylinder("antenna", radius=0.008, depth=ant_height, loc=(0, 0, ant_base_z + ant_height/2), 
                       vertices=8, mat="metal_trim")
    smooth(antenna)
    # Glowing tip
    tip = sphere("antenna_tip", radius=0.015, loc=(0, 0, ant_base_z + ant_height), 
                 segments=8, rings=4, mat="glow_accent")
    smooth(tip)
    
    # --- Control Knobs (3 on Right Side) ---
    for i in range(3):
        y = rng.uniform(-0.12, 0.12)
        z = rng.uniform(0.05, 0.15)
        # Torus standing upright on side face (x=0.2), rotated 90 deg on Y to face outward
        knob = torus(f"knob_{i}", major=0.022, minor=0.007, 
                     loc=(0.21, y, z), rot=(0, 90, 0), 
                     major_seg=12, minor_seg=6, mat="metal_trim")
        smooth(knob)
    
    # --- Cooling Vents (4 on Left Side) ---
    for i in range(4):
        z = 0.04 + i * 0.04
        # Thin horizontal slats
        vent = box(f"vent_{i}", size=(0.01, 0.1, 0.06), loc=(-0.205, 0, z), mat="metal_trim")
        bevel(vent, 0.001, segments=2)
        smooth(vent)
        
    # --- Light Strips (Bottom Front & Back Edge) ---
    strip_f = box("light_strip_front", size=(0.35, 0.01, 0.01), loc=(0, -0.18, 0.005), mat="glow_accent")
    bevel(strip_f, 0.002)
    strip_b = box("light_strip_back", size=(0.35, 0.01, 0.01), loc=(0, 0.18, 0.005), mat="glow_accent")
    bevel(strip_b, 0.002)
    
    # --- Cable Ports (Rear, 2 small cylinders) ---
    for i, x in enumerate([-0.12, 0.12]):
        port = cylinder(f"port_{i}", radius=0.012, depth=0.02, 
                        loc=(x, 0.185, 0.06), rot=(0, 90, 0), 
                        vertices=8, mat="metal_trim")
        smooth(port)
        
    # --- Hologram Projector (Top Front) ---
    # Cone pointing up/forward from top-front edge
    proj = cone("holo_projector", radius1=0.025, radius2=0.005, depth=0.06, 
                loc=(0.1, -0.15, 0.22), rot=(0, 0, 0), vertices=8, mat="metal_trim")
    bevel(proj, 0.003)
    smooth(proj)
    # Emitter lens
    lens = sphere("holo_lens", radius=0.012, loc=(0.1, -0.15, 0.25), 
                  segments=8, rings=4, mat="glow_accent")
    smooth(lens)
    
    # --- Face Details on Screen (Reference Image) ---
    face_y = -0.186  # Slightly in front of screen surface
    
    # Left Eye (Blue)
    eye_l = sphere("eye_l", radius=0.018, loc=(-0.07, face_y, 0.14), 
                   segments=10, rings=6, mat="pastel_plastic")
    smooth(eye_l)
    
    # Right Eye (Peach/Pink)
    eye_r = sphere("eye_r", radius=0.018, loc=(0.07, face_y, 0.14), 
                   segments=10, rings=6, mat="glow_accent")
    smooth(eye_r)
    
    # Cheek Mark (Teardrop, Pink)
    cheek = cone("cheek", radius1=0.015, radius2=0.0, depth=0.02, 
                 loc=(-0.09, face_y, 0.1), rot=(180, 0, 0), vertices=8, mat="glow_accent")
    smooth(cheek)
    
    # Mouth (Curved dark strip - approximated by thin box)
    mouth = box("mouth", size=(0.1, 0.004, 0.004), loc=(0, face_y, 0.04), mat="metal_trim")
    bevel(mouth, 0.001)
    
    # Droplets (Melt effect under mouth)
    for i, x in enumerate([-0.03, 0.0, 0.03]):
        drop = sphere(f"droplet_{i}", radius=0.008, loc=(x, face_y, 0.01), 
                      segments=6, rings=4, mat="pastel_plastic")
        smooth(drop)