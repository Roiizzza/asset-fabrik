import math
import random

def build():
    # Target size: 0.6 x 0.4 x 0.5 (W x D x H)
    W, D, H = 0.6, 0.4, 0.5
    body_h = 0.4
    lid_h = 0.08
    overhang = 0.02
    trim_h = 0.04
    trim_t = 0.03
    
    rng = random.Random(1)

    # --- Main Body ---
    body = box("body", size=(W, D, body_h), loc=(0, 0, body_h/2), mat="wood")
    bevel(body, 0.025, segments=3)
    smooth(body)

    # --- Lid ---
    lid = box("lid", size=(W + 2*overhang, D + 2*overhang, lid_h), 
              loc=(0, 0, body_h + lid_h/2), mat="wood")
    bevel(lid, 0.02, segments=3)
    smooth(lid)

    # --- Base Trim (4 pieces) ---
    trim_objs = []
    # Front
    trim_objs.append(box("trim_f", size=(W, trim_t, trim_h), loc=(0, D/2 - trim_t/2, trim_h/2), mat="wood"))
    # Back
    trim_objs.append(box("trim_b", size=(W, trim_t, trim_h), loc=(0, -D/2 + trim_t/2, trim_h/2), mat="wood"))
    # Left
    trim_objs.append(box("trim_l", size=(trim_t, D - 2*trim_t, trim_h), loc=(-W/2 + trim_t/2, 0, trim_h/2), mat="wood"))
    # Right
    trim_objs.append(box("trim_r", size=(trim_t, D - 2*trim_t, trim_h), loc=(W/2 - trim_t/2, 0, trim_h/2), mat="wood"))
    for t in trim_objs:
        bevel(t, 0.01, segments=2)
        smooth(t)

    # --- Corner Brackets (Front 4 vertical edges) ---
    br_w, br_d, br_h = 0.04, 0.04, 0.15
    bracket_z = [trim_h + br_h/2, body_h - br_h/2] # Bottom, Top
    bracket_x = [-W/2 + br_w/2, W/2 - br_w/2]      # Left, Right
    bracket_y = D/2 - br_d/2                       # Front face
    
    for i, x in enumerate(bracket_x):
        for j, z in enumerate(bracket_z):
            obj = box(f"bracket_{i}_{j}", size=(br_w, br_d, br_h), loc=(x, bracket_y, z), mat="metal")
            bevel(obj, 0.01, segments=2)
            smooth(obj)

    # --- Latches (Side & Center) ---
    latch_w, latch_d, latch_h = 0.03, 0.08, 0.2
    latch_y = D/2 - latch_d/2
    latch_z = body_h/2
    
    # Side Latches
    for i, x in enumerate([-0.25, 0.25]):
        obj = box(f"latch_side_{i}", size=(latch_w, latch_d, latch_h), loc=(x, latch_y, latch_z), mat="metal")
        bevel(obj, 0.008, segments=2)
        smooth(obj)
        
    # Center Latch
    cent_latch = box("latch_center", size=(0.1, latch_d, latch_h), loc=(0, latch_y, latch_z), mat="metal")
    bevel(cent_latch, 0.008, segments=2)
    smooth(cent_latch)

    # --- Padlock (on Center Latch) ---
    lock = box("padlock", size=(0.05, 0.06, 0.07), 
               loc=(0, D/2 - latch_d - 0.03, latch_z + latch_h/2 + 0.035), mat="metal")
    bevel(lock, 0.005, segments=2)
    smooth(lock)

    # --- Hinges (Back top edge, vertical pins) ---
    hinge_r, hinge_h = 0.015, 0.08
    hinge_x = [-W/2 + 0.05, W/2 - 0.05]
    hinge_y = -D/2 + hinge_r
    hinge_z = body_h - hinge_h/2
    for i, x in enumerate(hinge_x):
        obj = cylinder(f"hinge_{i}", radius=hinge_r, depth=hinge_h, 
                       loc=(x, hinge_y, hinge_z), rot=(0,0,0), vertices=8, mat="metal")
        smooth(obj)

    # --- Carrying Handle (U-shape on Lid top via Torus) ---
    # Major radius 0.12, standing up (rot 90 on X), centered on lid top rear
    handle = torus("handle", major=0.12, minor=0.02, 
                   loc=(0, -0.02, body_h + lid_h + 0.12), 
                   rot=(90, 0, 0), major_seg=12, minor_seg=6, mat="metal")
    smooth(handle)

    # --- Label Plate (Front) ---
    label = box("label", size=(0.2, 0.02, 0.1), loc=(0, D/2 - 0.01, 0.15), mat="paint")
    bevel(label, 0.005, segments=2)
    smooth(label)

    # --- Rivets Helper ---
    rivet_r, rivet_d, rivet_v = 0.008, 0.01, 6
    def add_rivet(name, loc, rot=(0,0,0)):
        obj = cylinder(name, radius=rivet_r, depth=rivet_d, loc=loc, rot=rot, vertices=rivet_v, mat="metal")
        smooth(obj)
        return obj

    # Rivets: Lid Corners (4)
    lid_cx = (W + 2*overhang)/2 - 0.04
    lid_cy = (D + 2*overhang)/2 - 0.04
    lid_cz = body_h + lid_h - 0.01
    for ix, x in enumerate([-lid_cx, lid_cx]):
        for iy, y in enumerate([-lid_cy, lid_cy]):
            add_rivet(f"rivet_lid_{ix}{iy}", (x, y, lid_cz), rot=(90,0,0))

    # Rivets: Brackets (4 brackets * 2 = 8)
    for i, x in enumerate(bracket_x):
        for j, z in enumerate(bracket_z):
            # On front face of bracket
            by = bracket_y + br_d/2 + 0.001
            add_rivet(f"rivet_br_{i}{j}_1", (x, by, z + br_h/3), rot=(0,90,0))
            add_rivet(f"rivet_br_{i}{j}_2", (x, by, z - br_h/3), rot=(0,90,0))

    # Rivets: Hinges (2)
    for i, x in enumerate(hinge_x):
        add_rivet(f"rivet_hinge_{i}", (x, hinge_y + hinge_r, hinge_z - hinge_h/2 + 0.01), rot=(90,0,0))

    # Rivets: Latches (3 latches * 2 = 6)
    latch_cx = [-0.25, 0.25, 0]
    for i, x in enumerate(latch_cx):
        ly = latch_y + latch_d/2 + 0.001
        add_rivet(f"rivet_latch_{i}_1", (x, ly, latch_z + latch_h/3), rot=(0,90,0))
        add_rivet(f"rivet_latch_{i}_2", (x, ly, latch_z - latch_h/3), rot=(0,90,0))

    # Rivets: Handle Base (2)
    add_rivet("rivet_handle_1", (-0.12, -0.02, body_h + lid_h + 0.01), rot=(90,0,0))
    add_rivet("rivet_handle_2", (0.12, -0.02, body_h + lid_h + 0.01), rot=(90,0,0))

    # Rivets: Padlock (2)
    lx, ly, lz = 0, D/2 - latch_d - 0.03, latch_z + latch_h/2 + 0.035
    add_rivet("rivet_lock_1", (lx - 0.015, ly + 0.03, lz + 0.02), rot=(0,90,0))
    add_rivet("rivet_lock_2", (lx + 0.015, ly + 0.03, lz + 0.02), rot=(0,90,0))