def build():
    import math
    import random
    import itertools

    MAT_STEEL = "rusted_steel"
    MAT_SCRAP = "scrap_metal"
    MAT_RUBBER = "rubber_tire"
    rng = random.Random(42)

    # ------------------------------------------------------------
    # 1. CHASSIS & SKID PLATE
    # ------------------------------------------------------------
    chassis = box("chassis", (3.2, 1.8, 0.25), (0, 0, 0.125), mat=MAT_STEEL)
    bevel(chassis, 0.03)
    smooth(chassis)

    skid = box("skid_plate", (3.0, 1.6, 0.04), (0, 0, 0.02), mat=MAT_STEEL)
    bevel(skid, 0.01)
    smooth(skid)

    # Chassis crossmembers (visible through open sides)
    for cx in [-1.2, -0.4, 0.4, 1.2]:
        cm = box(f"crossmember_{cx}", (0.1, 1.7, 0.15), (cx, 0, 0.2), mat=MAT_STEEL)
        bevel(cm, 0.01)
        smooth(cm)

    # ------------------------------------------------------------
    # 2. WHEELS - MASSIVE OFF-ROAD TIRES (0.9m Dia, 0.35m Wide)
    # ------------------------------------------------------------
    wheel_r = 0.45
    wheel_w = 0.35
    wheel_z = wheel_r
    # Track width ~1.9m (spec), Wheelbase ~2.4m
    positions = [(-1.2, -0.95), (1.2, -0.95), (-1.2, 0.95), (1.2, 0.95)]

    for i, (wx, wy) in enumerate(positions):
        # Tire (Axis X)
        tire = cylinder(f"tire_{i}", wheel_r, wheel_w, (wx, wy, wheel_z), (0, 90, 0), vertices=16, mat=MAT_RUBBER)
        bevel(tire, 0.02)
        smooth(tire)

        # Tire Tread Blocks (simple cylinders around circumference)
        for t in range(16):
            ang = math.radians(t * 22.5)
            tx = 0.38 * math.cos(ang)
            tz = 0.38 * math.sin(ang) + wheel_z
            # Stagger rows
            ty_off = (wheel_w * 0.35) * (1 if t % 2 == 0 else -1)
            tread = box(f"tread_{i}_{t}", (0.06, 0.04, 0.06), (wx + tx, wy + ty_off, tz), (0, 0, math.degrees(ang)), mat=MAT_RUBBER)
            smooth(tread)

        # Hub / Rim (Torus Axis X)
        hub = torus(f"hub_{i}", 0.18, 0.04, (wx, wy, wheel_z), (0, 90, 0), major_seg=12, minor_seg=6, mat=MAT_SCRAP)
        smooth(hub)

        # Center Cap
        cap = cylinder(f"cap_{i}", 0.12, 0.05, (wx, wy, wheel_z), (0, 90, 0), vertices=10, mat=MAT_STEEL)
        smooth(cap)

        # Lug Nuts (6 per wheel)
        for j in range(6):
            ang = math.radians(j * 60 + rng.uniform(-2, 2))
            hx = 0.14 * math.cos(ang)
            hy = 0.14 * math.sin(ang)
            nut = cylinder(f"nut_{i}_{j}", 0.025, 0.03, (wx + hx, wy + hy, wheel_z), (0, 90, 0), vertices=6, mat=MAT_STEEL)
            smooth(nut)

        # Brake Rotor (visible inside)
        rotor = cylinder(f"rotor_{i}", 0.16, 0.02, (wx, wy, wheel_z), (0, 90, 0), vertices=12, mat=MAT_STEEL)
        smooth(rotor)

    # ------------------------------------------------------------
    # 3. ROLL CAGE - OPEN TUBE FRAME, NO ROOF
    # ------------------------------------------------------------
    tube_r = 0.04
    segs = 8
    z_base = 0.25
    z_top = 1.55
    cx, cy = 1.25, 0.85

    # 4 Main Verticals
    for j, (vx, vy) in enumerate([(-cx, -cy), (cx, -cy), (-cx, cy), (cx, cy)]):
        vert = cylinder(f"cage_vert_{j}", tube_r, z_top - z_base, (vx, vy, (z_base + z_top) / 2), (0, 0, 0), vertices=segs, mat=MAT_STEEL)
        smooth(vert)

    # Front Hoop (Curved top front)
    # Lower front cross
    cylinder("cage_f_low", tube_r, 2*cy, (cx, 0, z_base + 0.1), (90, 0, 0), vertices=segs, mat=MAT_STEEL)
    # Upper front hoop (two sides + top curve approximated)
    cylinder("cage_f_up_l", tube_r, z_top - z_base - 0.1, (cx, -cy, (z_base + z_top)/2), (0, 0, 0), vertices=segs, mat=MAT_STEEL)
    cylinder("cage_f_up_r", tube_r, z_top - z_base - 0.1, (cx, cy, (z_base + z_top)/2), (0, 0, 0), vertices=segs, mat=MAT_STEEL)
    cylinder("cage_f_top", tube_r, 2*cy, (cx, 0, z_top), (90, 0, 0), vertices=segs, mat=MAT_STEEL)

    # Rear Hoop (Roll bar behind seats/engine)
    cylinder("cage_r_low", tube_r, 2*cy, (-cx, 0, z_base + 0.1), (90, 0, 0), vertices=segs, mat=MAT_STEEL)
    cylinder("cage_r_up_l", tube_r, z_top - z_base - 0.1, (-cx, -cy, (z_base + z_top)/2), (0, 0, 0), vertices=segs, mat=MAT_STEEL)
    cylinder("cage_r_up_r", tube_r, z_top - z_base - 0.1, (-cx, cy, (z_base + z_top)/2), (0, 0, 0), vertices=segs, mat=MAT_STEEL)
    cylinder("cage_r_top", tube_r, 2*cy, (-cx, 0, z_top), (90, 0, 0), vertices=segs, mat=MAT_STEEL)

    # Side Diagonals (X-bracing) - Critical for "open frame" look
    for side, sy in [(-1, -cy), (1, cy)]:
        # Forward diagonal
        d1 = cylinder(f"cage_diag_f_{side}", tube_r, math.hypot(2*cx, z_top-z_base-0.2), (0, sy, (z_base+z_top)/2), (0, side * -45, 0), vertices=segs, mat=MAT_STEEL)
        smooth(d1)
        # Rearward diagonal
        d2 = cylinder(f"cage_diag_r_{side}", tube_r, math.hypot(2*cx, z_top-z_base-0.2), (0, sy, (z_base+z_top)/2), (0, side * 45, 0), vertices=segs, mat=MAT_STEEL)
        smooth(d2)

    # Rear diagonal braces (engine protection)
    for sy in [-cy, cy]:
        bd = cylinder(f"cage_brace_eng_{sy}", tube_r, math.hypot(0.5, 0.8), (-1.0, sy, 1.0), (0, -55, 0), vertices=segs, mat=MAT_STEEL)
        smooth(bd)

    # ------------------------------------------------------------
    # 4. ENGINE BLOCK (REAR, EXPOSED)
    # ------------------------------------------------------------
    eng_pos_x = -1.55
    eng = box("engine_block", (0.65, 0.75, 0.65), (eng_pos_x, 0, 0.6), mat=MAT_STEEL)
    bevel(eng, 0.02)
    smooth(eng)

    # Cylinder Head / Valve Cover
    head = box("engine_head", (0.3, 0.7, 0.25), (eng_pos_x - 0.1, 0, 1.0), mat=MAT_SCRAP)
    bevel(head, 0.01)
    smooth(head)

    # Intake Manifold / Scoop
    intake = box("intake", (0.35, 0.4, 0.3), (eng_pos_x - 0.1, 0, 1.3), mat=MAT_SCRAP)
    bevel(intake, 0.01)
    smooth(intake)
    # Air Filter (cylindrical)
    filter = cylinder("air_filter", 0.12, 0.25, (eng_pos_x - 0.1, 0, 1.45), (0, 0, 0), vertices=10, mat=MAT_SCRAP)
    smooth(filter)

    # Exhaust Manifold & Pipes (Dual exit up/back)
    for side, sy in [(-1, -0.25), (1, 0.25)]:
        # Manifold runners
        man = cylinder(f"manifold_{side}", 0.045, 0.4, (eng_pos_x + 0.1, sy, 0.7), (0, 90, 0), vertices=8, mat=MAT_SCRAP)
        smooth(man)
        # Up pipe
        up = cylinder(f"ex_up_{side}", 0.055, 0.6, (eng_pos_x - 0.3, sy, 1.0), (0, 0, 0), vertices=8, mat=MAT_SCRAP)
        smooth(up)
        # Muffler / Tip
        muff = cylinder(f"muffler_{side}", 0.07, 0.3, (eng_pos_x - 0.3, sy, 1.65), (0, 0, 0), vertices=8, mat=MAT_SCRAP)
        smooth(muff)

    # Engine Details: Alternator, Pulley, Belts hint
    alt = cylinder("alternator", 0.08, 0.12, (eng_pos_x + 0.35, 0.4, 0.7), (0, 90, 0), vertices=8, mat=MAT_STEEL)
    smooth(alt)
    fan = cylinder("fan", 0.15, 0.04, (eng_pos_x + 0.35, 0, 0.6), (0, 90, 0), vertices=12, mat=MAT_SCRAP)
    smooth(fan)

    # ------------------------------------------------------------
    # 5. BODY PANELS - MINIMAL, FRONT FENDERS, ROCK SLIDERS, REAR OPEN
    # ------------------------------------------------------------
    p_thick = 0.035

    # Front Sloped Armor / Bullbar
    f_pan = box("panel_front", (0.3, 1.5, 1.1), (1.55, 0, 0.7), (0, -25, 0), mat=MAT_SCRAP)
    bevel(f_pan, 0.02)
    smooth(f_pan)

    # Front Fenders (Over front wheels)
    for side, sy in [(-1, -0.95), (1, 0.95)]:
        # Curved fender approximated by box + bevel
        fend = box(f"fender_f_{side}", (0.8, p_thick, 0.7), (0.9, sy + side * 0.2, 0.8), (0, side * -15, 0), mat=MAT_SCRAP)
        bevel(fend, 0.02)
        smooth(fend)

    # Rear Fenders (Over rear wheels, protect engine sides slightly)
    for side, sy in [(-1, -0.95), (1, 0.95)]:
        fend = box(f"fender_r_{side}", (0.7, p_thick, 0.6), (-0.9, sy + side * 0.2, 0.75), (0, side * 15, 0), mat=MAT_SCRAP)
        bevel(fend, 0.02)
        smooth(fend)

    # Rock Sliders / Running Boards (Side protection, open frame)
    for side, sy in [(-1, -1.0), (1, 1.0)]:
        slider = box(f"slider_{side}", (2.8, 0.15, 0.1), (0, sy, 0.35), mat=MAT_STEEL)
        bevel(slider, 0.02)
        smooth(slider)
        # Support gussets
        for gx in [-1.0, 0.0, 1.0]:
            gus = box(f"gusset_{side}_{gx}", (0.15, 0.05, 0.3), (gx, sy + side * 0.05, 0.25), (0, side * 45, 0), mat=MAT_STEEL)
            smooth(gus)

    # Panel Bolts (Reduced count, lower poly)
    bolt_pos = []
    # Front
    for bx in [-0.8, 0.0, 0.8]:
        for bz in [0.5, 1.0]:
            bolt_pos.append((bx, 0, bz, (0, -25, 0)))
    # Fenders
    for side, sy in [(-1, -0.95), (1, 0.95)]:
        for bx in [0.6, 1.2]:
            for bz in [0.6, 1.0]:
                bolt_pos.append((bx, sy, bz, (0, side * -15, 0)))
        for bx in [-1.2, -0.6]:
            for bz in [0.5, 0.9]:
                bolt_pos.append((bx, sy, bz, (0, side * 15, 0)))

    for i, (bx, by, bz, rot) in enumerate(bolt_pos):
        bolt = cylinder(f"pbolt_{i}", 0.012, 0.035, (bx, by, bz), rot, vertices=5, mat=MAT_STEEL)
        smooth(bolt)

    # ------------------------------------------------------------
    # 6. GUN MOUNT - SWIVELING TURRET ON REAR CAGE
    # ------------------------------------------------------------
    # Pedestal Base (Welded to rear cage crossmember)
    base = box("gun_base", (0.35, 0.35, 0.25), (-1.3, 0, 1.55), mat=MAT_STEEL)
    bevel(base, 0.02)
    smooth(base)

    # Vertical Pivot (Turret Ring) - Distinct cylinder
    pivot = cylinder("gun_pivot_ring", 0.12, 0.15, (-1.3, 0, 1.7), (0, 0, 0), vertices=12, mat=MAT_SCRAP)
    smooth(pivot)

    # Horizontal Trunnion (Cradle Pivot Axis) - Goes through pivot ring
    trunnion = cylinder("gun_trunnion", 0.05, 0.5, (-1.3, 0, 1.78), (0, 90, 0), vertices=8, mat=MAT_STEEL)
    smooth(trunnion)

    # Gun Cradle (U-Shape holding barrel) - Mounted on Trunnion
    cradle = box("gun_cradle", (0.9, 0.2, 0.2), (-1.3, 0, 1.88), mat=MAT_STEEL)
    bevel(cradle, 0.01)
    smooth(cradle)
    # Cradle side plates (visual)
    for sy in [-0.15, 0.15]:
        plate = box(f"cradle_plate_{sy}", (0.8, 0.03, 0.3), (-1.3, sy, 1.88), mat=MAT_STEEL)
        smooth(plate)

    # Gun Barrel (Heavy Machine Gun / Cannon)
    barrel = cylinder("gun_barrel", 0.07, 1.3, (-1.9, 0, 1.88), (0, 90, 0), vertices=10, mat=MAT_SCRAP)
    smooth(barrel)
    # Muzzle Brake
    brake = cylinder("muzzle_brake", 0.1, 0.1, (-2.55, 0, 1.88), (0, 90, 0), vertices=8, mat=MAT_STEEL)
    smooth(brake)
    # Breech / Receiver
    breech = box("gun_breech", (0.3, 0.25, 0.25), (-1.55, 0, 1.88), mat=MAT_STEEL)
    bevel(breech, 0.01)
    smooth(breech)

    # Ammo Can / Feed Tray
    ammo = box("ammo_box", (0.4, 0.2, 0.25), (-1.3, 0.3, 1.75), mat=MAT_SCRAP)
    bevel(ammo, 0.01)
    smooth(ammo)

    # ------------------------------------------------------------
    # 7. FUEL CANS (REAR FENDERS / SIDES)
    # ------------------------------------------------------------
    can_sz = (0.28, 0.16, 0.45)
    for side, sy in [(-1, -1.1), (1, 1.1)]:
        can = box(f"fuel_can_{side}", can_sz, (-1.0, sy, 0.5), mat=MAT_SCRAP)
        bevel(can, 0.015)
        smooth(can)
        # Cap
        cap = cylinder(f"fuel_cap_{side}", 0.04, 0.03, (-1.0, sy, 0.92), (0, 0, 0), vertices=8, mat=MAT_STEEL)
        smooth(cap)
        # Handle
        hnd = torus(f"fuel_handle_{side}", 0.08, 0.01, (-1.0, sy + side * 0.08, 0.7), (90, 0, 0), major_seg=8, minor_seg=4, mat=MAT_STEEL)
        smooth(hnd)
        # Straps
        strap = box(f"fuel_strap_{side}", (0.3, 0.02, 0.5), (-1.0, sy, 0.5), (0, 0, 0), mat=MAT_STEEL)
        smooth(strap)

    # ------------------------------------------------------------
    # 8. DETAILS: SNORKEL, LIGHTS, BATTERY, JACK
    # ------------------------------------------------------------
    # Snorkel (Front Right, leans back)
    snork = cylinder("snorkel", 0.07, 1.6, (1.0, 0.95, 0.9), (0, -50, 0), vertices=8, mat=MAT_SCRAP)
    smooth(snork)
    # FIX: cone helper expects (radius1, radius2, depth). Added 0.0 for top radius (tip).
    snork_head = cone("snorkel_head", 0.12, 0.0, 0.15, (1.05, 1.1, 2.1), (0, -50, 0), vertices=8, mat=MAT_SCRAP)
    smooth(snork_head)

    # Headlights (Front Bullbar)
    for ly in [-0.45, 0.45]:
        light = cylinder(f"light_{ly}", 0.08, 0.08, (1.65, ly, 0.55), (90, 0, 0), vertices=8, mat=MAT_SCRAP)
        smooth(light)
        glass = cylinder(f"light_glass_{ly}", 0.07, 0.01, (1.69, ly, 0.55), (90, 0, 0), vertices=8, mat=MAT_SCRAP) # Scrap metal for lens protector
        smooth(glass)

    # Rear Work Light (On cage)
    rlight = cylinder("light_rear", 0.06, 0.06, (-1.3, 0, 1.5), (90, 0, 0), vertices=8, mat=MAT_SCRAP)
    smooth(rlight)

    # Battery Box (Front Left Chassis)
    bat = box("battery", (0.25, 0.18, 0.2), (1.3, -0.8, 0.35), mat=MAT_SCRAP)
    bevel(bat, 0.01)
    smooth(bat)
    # Terminals
    cylinder("bat_term_pos", 0.015, 0.03, (1.35, -0.7, 0.5), (0,0,0), vertices=5, mat=MAT_STEEL)
    cylinder("bat_term_neg", 0.015, 0.03, (1.25, -0.7, 0.5), (0,0,0), vertices=5, mat=MAT_STEEL)

    # Hi-Lift Jack (Side Left)
    jack = box("jack", (0.08, 0.08, 1.2), (1.0, -1.05, 0.7), (0, 0, 10), mat=MAT_STEEL)
    smooth(jack)

    # ------------------------------------------------------------
    # 9. WEATHERING / DECALS (Simulated via small geometry)
    # ------------------------------------------------------------
    # Dents on panels (small inverted boxes/cylinders) - skip for poly budget, rely on texture/normal map
    # Rust streaks - geometry too heavy.

    print("Post-Apocalyptic Scrap Buggy Build Complete.")