import math
import random

def build():
    # Zielmaße: Breite 0.05 (X), Tiefe 0.05 (Y), Höhe 0.12 (Z)
    W, D, H_total = 0.05, 0.05, 0.12
    H_body = 0.10  # Hauptkörper ohne Endkappen
    cap_h = 0.01   # Höhe jeder Endkappe
    cap_r = 0.024  # Radius der Endkappen (passt in 0.05 Querschnitt)
    
    hw, hd, hh = W/2, D/2, H_body/2
    
    # ------------------------------------------------------------
    # 1. Hauptkörper (Polymer Shell) - vertikaler Quader
    # ------------------------------------------------------------
    body = box("body_main", (W, D, H_body), (0, 0, 0), mat="polymer_shell")
    bevel(body, 0.0012, segments=2)
    smooth(body, False)

    # ------------------------------------------------------------
    # 2. Endkappen (Oberes & Unteres Ende) - geriffelte Silberzylinder
    # ------------------------------------------------------------
    for side, z_pos in [("top", hh + cap_h/2), ("bottom", -hh - cap_h/2)]:
        cap = cylinder(f"cap_{side}", cap_r, cap_h, (0, 0, z_pos), (0, 0, 0), vertices=16, mat="foil_wrapper")
        bevel(cap, 0.001, segments=2)
        smooth(cap, True)
        
        # Geriffelte Ringe auf jeder Endkappe (3 Ringe pro Kappe)
        for i, offset in enumerate([-0.0025, 0.0, 0.0025]):
            ring = torus(f"cap_ring_{side}_{i}", cap_r*0.92, 0.001, 
                         (0, 0, z_pos + offset), (0, 0, 0), 
                         major_seg=24, minor_seg=6, mat="foil_wrapper")
            smooth(ring, True)

    # ------------------------------------------------------------
    # 3. Folienränder (versiegelte Ränder oben & unten an Endkappen)
    # ------------------------------------------------------------
    foil_edge_r = cap_r * 1.03
    foil_edge_t = 0.005
    for side, z_pos in [("top", hh + cap_h), ("bottom", -hh - cap_h)]:
        edge = torus(f"foil_edge_{side}", foil_edge_r, foil_edge_t/2, 
                     (0, 0, z_pos), (0, 0, 0), 
                     major_seg=24, minor_seg=4, mat="foil_wrapper")
        smooth(edge, True)

    # ------------------------------------------------------------
    # 4. Etikett (Vorderseite, zentral, abgerundete Ecken)
    # ------------------------------------------------------------
    label_w, label_h = 0.04, 0.08
    label_y = -hd - 0.0006  # knapp vor der Vorderseite
    label = box("label_main", (label_w, 0.001, label_h), (0, label_y, 0), mat="label_print")
    bevel(label, 0.002, segments=3)  # abgerundete Ecken
    smooth(label, False)

    # ------------------------------------------------------------
    # 5. QR-Code Detail (erhaben auf Etikett)
    # ------------------------------------------------------------
    qr_size = 0.012
    qr = box("label_qr", (qr_size, 0.0015, qr_size), 
             (0.01, label_y - 0.0007, 0.02), mat="polymer_shell")
    bevel(qr, 0.0003, segments=1)
    smooth(qr, False)

    # ------------------------------------------------------------
    # 6. Textblock Simulation auf Etikett (mehrere dünne Boxen)
    # ------------------------------------------------------------
    rng = random.Random(42)
    for i in range(6):
        tw = rng.uniform(0.012, 0.025)
        th = 0.0018
        tx = rng.uniform(-0.015, 0.015)
        tz = rng.uniform(-0.03, 0.03)
        txt = box(f"label_text_{i}", (tw, 0.0012, th), 
                  (tx, label_y - 0.0005, tz), mat="polymer_shell")
        smooth(txt, False)

    # ------------------------------------------------------------
    # 7. Griffrillen (kleine erhabene Rillen an den Seiten)
    # ------------------------------------------------------------
    ridge_w = 0.0015
    ridge_d = D * 0.85
    ridge_h = 0.003
    for i in range(5):
        z_off = rng.uniform(-0.04, 0.04)
        
        # Linke Seite
        ridge_l = box(f"grip_left_{i}", (ridge_w, ridge_d, ridge_h), 
                      (-hw - 0.0004, 0, z_off), mat="polymer_shell")
        bevel(ridge_l, 0.0005, segments=1)
        smooth(ridge_l, False)
        
        # Rechte Seite
        ridge_r = box(f"grip_right_{i}", (ridge_w, ridge_d, ridge_h), 
                      (hw + 0.0004, 0, z_off), mat="polymer_shell")
        bevel(ridge_r, 0.0005, segments=1)
        smooth(ridge_r, False)