import math
import random

def build():
    rng = random.Random(1)
    # Materials: "steel" (Blue #3a6ea5), "rubber" (Black #1a1a1a), "brass" (Gold #b5a642)
    # Target Size: X=0.35 (Length), Y=0.2 (Width), Z=0.15 (Height)
    # Target Tri Budget: 2500

    # --- Main Body (Centered at X=0, Z=0) ---
    # Radius 0.06 (Diam 0.12), Length 0.14 (X: -0.07 to +0.07)
    body_r = 0.06
    body_len = 0.14
    body = cylinder("body_main", body_r, body_len, (0.0, 0.0, 0.0), (0, 90, 0), vertices=16, mat="steel")
    bevel(body, 0.003)
    smooth(body)

    # --- Barrel (Left / -X) ---
    # Attached at body front face (X=-0.07). Radius 0.02, Length 0.105 (to -0.175)
    barrel_r = 0.02
    barrel_len = 0.105
    barrel_start_x = -0.07
    barrel_center_x = barrel_start_x - barrel_len / 2.0
    barrel = cylinder("barrel", barrel_r, barrel_len, (barrel_center_x, 0.0, 0.0), (0, 90, 0), vertices=12, mat="steel")
    smooth(barrel)

    # Barrel Tip (Brass, Hollow Cone) at X=-0.175
    tip_h = 0.025
    tip_center_x = -0.175 - tip_h / 2.0
    barrel_tip = cone("barrel_tip", 0.022, 0.008, tip_h, (tip_center_x, 0.0, 0.0), (0, 90, 0), vertices=12, mat="brass")
    smooth(barrel_tip)

    # Mounting Ring (Brass) at Barrel/Body Junction (X=-0.07)
    ring1 = torus("mount_ring_1", body_r + 0.002, 0.006, (-0.07, 0.0, 0.0), (0, 90, 0), major_seg=16, minor_seg=6, mat="brass")
    smooth(ring1)

    # --- Extension (Right / +X) ---
    # Attached at body rear face (X=+0.07). Radius 0.03, Length 0.105 (to +0.175)
    ext_r = 0.03
    ext_len = 0.105
    ext_start_x = 0.07
    ext_center_x = ext_start_x + ext_len / 2.0
    extension = cylinder("extension", ext_r, ext_len, (ext_center_x, 0.0, 0.0), (0, 90, 0), vertices=12, mat="steel")
    smooth(extension)

    # End Cap (Blue/Steel) at X=+0.175
    cap_h = 0.02
    cap_center_x = 0.175 + cap_h / 2.0
    end_cap = cylinder("end_cap", ext_r + 0.005, cap_h, (cap_center_x, 0.0, 0.0), (0, 90, 0), vertices=12, mat="steel")
    bevel(end_cap, 0.002)
    smooth(end_cap)

    # End Cap Brass Ring at edge (X=+0.185)
    ring2 = torus("end_ring", ext_r + 0.007, 0.005, (0.185, 0.0, 0.0), (0, 90, 0), major_seg=16, minor_seg=6, mat="brass")
    smooth(ring2)

    # --- Stripe Band (Red-White-Blue) at Transition Body/Extension (X=+0.07) ---
    # Width ~0.02m total. Three thin tori stacked along X.
    stripe_r = body_r + 0.002 # 0.062
    stripe_minor = 0.003
    # Red (Brass)
    stripe_r1 = torus("stripe_red", stripe_r, stripe_minor, (0.062, 0.0, 0.0), (0, 90, 0), major_seg=16, minor_seg=4, mat="brass")
    smooth(stripe_r1)
    # White (Steel - closest available)
    stripe_w = torus("stripe_white", stripe_r, stripe_minor, (0.070, 0.0, 0.0), (0, 90, 0), major_seg=16, minor_seg=4, mat="steel")
    smooth(stripe_w)
    # Blue (Steel)
    stripe_b = torus("stripe_blue", stripe_r, stripe_minor, (0.078, 0.0, 0.0), (0, 90, 0), major_seg=16, minor_seg=4, mat="steel")
    smooth(stripe_b)

    # --- Grip (Bottom / -Z) ---
    # Attached at Body Bottom (Z=-0.06). Length 0.09 (to Z=-0.15). Radius 0.025.
    grip_r = 0.025
    grip_len = 0.09
    grip_top_z = -0.06
    grip_center_z = grip_top_z - grip_len / 2.0 # -0.105
    grip = cylinder("grip", grip_r, grip_len, (0.0, 0.0, grip_center_z), (0, 0, 0), vertices=12, mat="rubber")
    bevel(grip, 0.002)
    smooth(grip)

    # Grip Grooves (3 rings around grip)
    for i in range(3):
        gz = grip_top_z - 0.015 - i * 0.025 # -0.075, -0.10, -0.125
        gr = torus(f"grip_groove_{i}", grip_r + 0.002, 0.0015, (0.0, 0.0, gz), (0, 0, 0), major_seg=12, minor_seg=3, mat="rubber")
        smooth(gr)

    # Grip Bottom Brass Ring at Z=-0.15
    ring3 = torus("grip_bottom_ring", grip_r + 0.005, 0.006, (0.0, 0.0, -0.15), (0, 0, 0), major_seg=16, minor_seg=6, mat="brass")
    smooth(ring3)

    # --- Trigger Detail (Red/Brass) Under Body Rear ---
    # Position X=0.05 (rear), Z=-0.10 (below body bottom -0.06)
    trig_h = 0.03
    trig_center_z = -0.06 - trig_h / 2.0 - 0.01 # -0.085
    trigger = cone("trigger", 0.015, 0.005, trig_h, (0.05, 0.0, trig_center_z), (-90, 0, 0), vertices=8, mat="brass")
    smooth(trigger)

    # --- Rivets / Screws on Main Body (Silver/Steel) ---
    # Diameter 0.01 (Radius 0.005), Depth 0.006
    rivet_r = 0.005
    rivet_d = 0.006
    rivet_positions = [
        # Front Face (X=-0.07), Normal -X
        (-0.07 - rivet_d/2, 0.0, 0.0, (0, 90, 0)),
        (-0.07 - rivet_d/2, 0.0, 0.045, (0, 90, 0)),
        (-0.07 - rivet_d/2, 0.0, -0.045, (0, 90, 0)),
        # Side Right (Y=+0.06), Normal +Y
        (-0.02, 0.06 + rivet_d/2, 0.03, (90, 0, 0)),
        (0.02, 0.06 + rivet_d/2, -0.03, (90, 0, 0)),
        # Side Left (Y=-0.06), Normal -Y
        (-0.02, -0.06 - rivet_d/2, 0.03, (-90, 0, 0)),
        (0.02, -0.06 - rivet_d/2, -0.03, (-90, 0, 0)),
    ]
    for i, (rx, ry, rz, rot) in enumerate(rivet_positions):
        riv = cylinder(f"rivet_{i}", rivet_r, rivet_d, (rx, ry, rz), rot, vertices=6, mat="steel")
        smooth(riv)

    # --- Exhaust Port (Back/Right Side) ---
    # On End Cap face (X=0.185), Top-Right
    exhaust = cylinder("exhaust", 0.008, 0.015, (0.185, 0.02, 0.03), (0, 90, 0), vertices=6, mat="steel")
    smooth(exhaust)

    # --- Power Cable (Rubber) ---
    # From Grip Bottom Rear
    cable = cylinder("cable", 0.003, 0.18, (0.05, 0.0, -0.2), (0, 30, -20), vertices=5, mat="rubber")
    smooth(cable)

    # --- Safety Switch (Brass) ---
    # On Body Side Right (Y=+0.06), Rear Top
    safety = box("safety_switch", (0.015, 0.008, 0.012), (0.02, 0.068, 0.03), (0, 0, 0), mat="brass")