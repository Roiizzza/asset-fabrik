def build():
    rng = random.Random(1)
    BODY = "body"
    METAL = "metal_parts"

    def finish(obj, width=0.02):
        bevel(obj, width, 2)
        smooth(obj)

    # ---- Hauptgehäuse (dunkelgrau, leicht verjüngt nach vorne) ----
    body_main = box("body_main", (0.10, 0.07, 0.09), (-0.03, 0.0, 0.05), mat=BODY)
    finish(body_main, 0.018)

    body_front = box("body_front", (0.08, 0.06, 0.075), (-0.095, 0.0, 0.045), mat=BODY)
    finish(body_front, 0.018)

    # ---- Spannfutter & Bohrspitze (metall, facettiert) ----
    chuck = cylinder("chuck", 0.024, 0.05, (-0.15, 0.0, 0.05), (0, 90, 0), vertices=8, mat=METAL)
    smooth(chuck)

    chuck_collar = cylinder("chuck_collar", 0.03, 0.018, (-0.125, 0.0, 0.05), (0, 90, 0), vertices=8, mat=METAL)
    smooth(chuck_collar)

    drill_bit = cylinder("drill_bit", 0.007, 0.035, (-0.178, 0.0, 0.05), (0, 90, 0), vertices=6, mat=METAL)
    smooth(drill_bit)

    # ---- Endkappe hinten (hellgrau) ----
    end_cap = cylinder("end_cap", 0.042, 0.05, (0.045, 0.0, 0.055), (0, 90, 0), vertices=12, mat=METAL)
    smooth(end_cap)

    # ---- Griff (dunkelgrau, anguliert) ----
    handle_grip = box("handle_grip", (0.05, 0.05, 0.11), (0.025, -0.04, -0.035), (0, 0, 10), mat=BODY)
    finish(handle_grip, 0.015)

    grip_base = box("grip_base", (0.075, 0.065, 0.03), (0.055, -0.04, -0.095), mat=BODY)
    finish(grip_base, 0.015)

    grip_ring = torus("grip_ring", 0.03, 0.009, (0.025, -0.055, -0.01), (0, 0, 0), major_seg=16, minor_seg=6, mat=BODY)
    smooth(grip_ring)

    # ---- Abzug (dunkelgrau, unter dem Gehäuse) ----
    trigger = box("trigger", (0.03, 0.018, 0.045), (-0.02, -0.055, 0.015), (0, 0, 8), mat=BODY)
    finish(trigger, 0.012)

    # ---- Akkupack hinten unten (flacher Quader, dunkelgrau) ----
    battery_pack = box("battery_pack", (0.05, 0.07, 0.035), (0.065, -0.02, 0.025), mat=BODY)
    finish(battery_pack, 0.012)

    # ---- Vor-/Rücklauf-Wähler oben (metall) ----
    selector = cylinder("selector", 0.008, 0.022, (0.0, 0.038, 0.098), (0, 0, 0), vertices=6, mat=METAL)
    smooth(selector)

    # ---- Belüftungsschlitze oben rechts (dunkelgrau, dünne Quader mit Schlitzmuster) ----
    vent_frame = box("vent_frame", (0.045, 0.004, 0.018), (0.03, 0.036, 0.096), mat=BODY)
    finish(vent_frame, 0.003)
    for i, sx in enumerate((0.012, 0.03, 0.048)):
        sl = box(f"vent_slit_{i}", (0.007, 0.002, 0.014), (sx, 0.035, 0.09), mat=BODY)
        finish(sl, 0.002)

    # ---- Zwei Schrauben sichern das Spannfutter (metall) ----
    for i, sy in enumerate((0.018, -0.018)):
        sc = box(f"chuck_screw_{i}", (0.014, 0.005, 0.005), (-0.132, sy, 0.05), (0, 90, 0), mat=METAL)
        finish(sc, 0.002)

    # ---- Batterie-Arretierungsknopf (metall) ----
    release_btn = box("release_btn", (0.012, 0.006, 0.012), (0.06, -0.05, 0.03), mat=METAL)
    finish(release_btn, 0.002)