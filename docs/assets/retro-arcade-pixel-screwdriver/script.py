import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    total_h = 0.3
    
    # Part heights per reference proportions
    h_tip = 0.03      # ca. 1/10 der Gesamtlänge
    h_handle = 0.10   # ca. 1/3 der Gesamtlänge
    h_shaft = 0.03    # ca. 1/10 der Gesamtlänge
    h_body = 0.12     # ca. 2/5 der Gesamtlänge
    h_cap = 0.02      # Rest
    
    # Z centers (bottom at 0)
    z_tip = h_tip / 2.0
    z_handle_bot = h_tip
    z_handle = z_handle_bot + h_handle / 2.0
    z_shaft_bot = z_handle_bot + h_handle
    z_shaft = z_shaft_bot + h_shaft / 2.0
    z_body_bot = z_shaft_bot + h_shaft
    z_body = z_body_bot + h_body / 2.0
    z_cap_bot = z_body_bot + h_body
    z_cap = z_cap_bot + h_cap / 2.0
    
    # Radii (schlanke Silhouette, max Breite deutlich unter 0.05 m)
    r_tip = 0.008
    r_handle_bot = 0.014
    r_handle_top = 0.012
    r_shaft = 0.006
    r_body_bot = 0.010
    r_body_top = 0.008
    r_cap = 0.007
    
    MAT_HANDLE = "plastic_handle"
    MAT_SHAFT = "metal_shaft"
    MAT_TIP = "plastic_tip"
    
    def finish(obj, width=0.008, seg=2):
        bevel(obj, width, seg)
        smooth(obj)
    
    # ===== 1. ORANGE TIP (flaches Sechskantprisma, ca. 1/10 der Länge) =====
    tip_pts = [(r_tip * math.cos(math.radians(a)), r_tip * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    tip = prism("tip", tip_pts, h_tip, (0, 0, z_tip), (0, 0, 0), mat=MAT_TIP)
    finish(tip, 0.003, 2)
    
    # ===== 2. CYAN HANDLE (taperndes Vieleckprisma, ca. 1/3 der Länge) =====
    def octagon_pts(r):
        return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 45)]
    
    handle = cone("handle", r_handle_bot, r_handle_top, h_handle, (0, 0, z_handle), (0, 0, 0), vertices=8, mat=MAT_HANDLE)
    finish(handle, 0.006, 2)
    
    # Grip-Ringe (dünne Torusse) am Griff
    ring_count = 3
    for i in range(ring_count):
        t = (i + 1) / (ring_count + 1)
        z_ring = z_handle_bot + t * h_handle
        r_ring = r_handle_bot + (r_handle_top - r_handle_bot) * t
        ring = torus(f"grip_ring_{i}", r_ring, 0.001, (0, 0, z_ring), (90, 0, 0), major_seg=12, minor_seg=3, mat=MAT_SHAFT)
        finish(ring, 0.0005, 1)
    
    # Griff-Endring (dunkler Separator)
    handle_top_ring = torus("handle_top_ring", r_handle_top, 0.0015, (0, 0, z_shaft_bot), (90, 0, 0), major_seg=12, minor_seg=3, mat=MAT_SHAFT)
    finish(handle_top_ring, 0.0005, 1)
    
    # Griff-Glanzstreifen (schmal, +Y Seite)
    h_facet_h = h_handle * 0.7
    h_facet_w = 0.0003
    h_facet_d = r_handle_bot * 0.9
    h_facet_y = r_handle_bot + h_facet_w / 2.0
    h_facet = box("handle_highlight", (h_facet_d * 2, h_facet_w, h_facet_h), (0, h_facet_y, z_handle), (0, 0, 0), mat=MAT_HANDLE)
    finish(h_facet, 0.0001, 1)
    
    # ===== 3. GRAY MITTELSCHAFT (facettierter Zylinder, ca. 1/10 der Länge) =====
    shaft = cylinder("shaft", r_shaft, h_shaft, (0, 0, z_shaft), (0, 0, 0), vertices=10, mat=MAT_SHAFT)
    finish(shaft, 0.004, 2)
    
    # ===== 4. CYAN KORPUS (tapernd, ca. 2/5 der Länge) =====
    body = cone("body", r_body_bot, r_body_top, h_body, (0, 0, z_body), (0, 0, 0), vertices=8, mat=MAT_HANDLE)
    finish(body, 0.005, 2)
    
    # ===== 5. CAP (Abschluss, Rest) =====
    cap = cylinder("cap", r_cap, h_cap, (0, 0, z_cap), (0, 0, 0), vertices=8, mat=MAT_SHAFT)
    finish(cap, 0.002, 1)