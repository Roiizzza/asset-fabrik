import math
import random

def build():
    rng = random.Random(1)
    
    STEEL = "steel_body"
    RUBBER = "rubber_grip"
    PAINT = "paint_highlight"
    
    def finish(obj, width=0.01, seg=2):
        bevel(obj, width, seg)
        smooth(obj)
    
    # ===== Griffkörper (chunky, kurz, breit, grau) =====
    handle = box("handle_main", (0.05, 0.05, 0.12), (0, 0, -0.07), mat=RUBBER)
    finish(handle, 0.008, 2)
    
    # Rechteckige Griffmulde mittig (Vertiefung)
    grip_inlay = box("grip_inlay", (0.035, 0.004, 0.08), (0, 0.027, -0.01), mat=RUBBER)
    finish(grip_inlay, 0.002, 2)
    
    # Griffende unten: Abgerundete Kappe
    handle_bottom = box("handle_bottom", (0.052, 0.052, 0.01), (0, 0, -0.13), mat=RUBBER)
    finish(handle_bottom, 0.006, 2)
    
    # Sechseckige Öffnung mit Zahnrädern am unteren Ende
    handle_gear_frame = cylinder("handle_gear_frame", 0.022, 0.012, (0, 0, -0.136), (0, 0, 0), vertices=6, mat=STEEL)
    finish(handle_gear_frame, 0.004, 2)
    
    # Sichtbare Zahnräder innen (kupferfarben)
    gear_positions = [
        (0.012, 0.007), (-0.012, 0.007), (0.012, -0.007), (-0.012, -0.007),
        (0.02, 0), (-0.02, 0)
    ]
    for i, (gx, gy) in enumerate(gear_positions):
        gear = cylinder(f"handle_gear_{i}", 0.004, 0.01, (gx, gy, -0.136), (0, 0, 0), vertices=6, mat=STEEL)
        finish(gear, 0.002, 2)
    
    # ===== Kopfansatz =====
    head_base = box("head_base", (0.055, 0.055, 0.025), (0, 0, -0.01), mat=RUBBER)
    finish(head_base, 0.006, 2)
    
    # ===== Backen (Maul) massiv und breit =====
    fixed_jaw = box("fixed_jaw", (0.012, 0.07, 0.05), (-0.028, 0, 0.015), mat=RUBBER)
    finish(fixed_jaw, 0.006, 2)
    
    movable_jaw = box("movable_jaw", (0.012, 0.07, 0.045), (0.028, 0, 0.02), mat=RUBBER)
    finish(movable_jaw, 0.006, 2)
    
    # ===== Stellhebel (rot) seitlich am Kopfansatz =====
    adjust_screw = cylinder("adjust_screw", 0.006, 0.018, (0, -0.032, 0.025), (90, 0, 0), vertices=8, mat=PAINT)
    finish(adjust_screw, 0.003, 2)
    
    adjust_knob = box("adjust_knob", (0.014, 0.014, 0.006), (0, -0.032, 0.034), mat=PAINT)
    finish(adjust_knob, 0.003, 2)
    
    # ===== Kappe: rote Abdeckung auf oberer Backe =====
    top_cap = box("top_cap", (0.05, 0.01, 0.008), (0, 0, 0.04), mat=PAINT)
    finish(top_cap, 0.003, 2)
    
    # ===== Zahnräder im Kopf (sichtbar zwischen den Backen, kupfer) =====
    head_gear_1 = cylinder("head_gear_1", 0.005, 0.012, (-0.015, 0, 0.035), (0, 0, 0), vertices=8, mat=STEEL)
    finish(head_gear_1, 0.002, 2)
    
    head_gear_2 = cylinder("head_gear_2", 0.005, 0.012, (0.015, 0, 0.035), (0, 0, 0), vertices=8, mat=STEEL)
    finish(head_gear_2, 0.002, 2)
    
    head_gear_3 = cylinder("head_gear_3", 0.004, 0.008, (0, 0.025, 0.03), (0, 0, 0), vertices=8, mat=STEEL)
    finish(head_gear_3, 0.002, 2)
    
    # ===== Unterseite-Abdeckung =====
    handle_underside = box("handle_underside", (0.045, 0.02, 0.006), (0, -0.025, -0.07), mat=RUBBER)
    finish(handle_underside, 0.004, 2)