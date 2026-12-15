import math
import random

def build():
    MAT_STONE = "stone_base"
    MAT_WOOD = "wood_tower"
    MAT_METAL = "metal_blades"
    rng = random.Random(12345)

    # --- Dimensions (Target Size ~4x4x8, Blades span ~6m) ---
    base_size = 4.0
    base_h = 1.5
    tower_h = 5.5
    tower_r_bot = 1.6
    tower_r_top = 0.9
    roof_h = 1.2
    roof_overhang_r = 2.2  # Wider than tower top
    hub_r = 0.25
    hub_d = 0.4
    blade_len = 3.0       # 3m radius -> 6m diameter (wider than tower)
    blade_root_w = 0.5
    blade_tip_w = 0.15
    blade_thick = 0.06
    blade_pitch = 18.0    # degrees

    # --- 1. Stone Foundation (3 Courses, Blocky) ---
    course_h = base_h / 3.0
    blocks_per_side = 4
    block_w = base_size / blocks_per_side
    for i in range(3):
        z = course_h / 2.0 + i * course_h
        # Slight taper for perspective
        s = base_size * (1.0 - i * 0.015)
        bw = s / blocks_per_side
        for bx in range(blocks_per_side):
            for by in range(blocks_per_side):
                # Random slight offset for mortar look
                ox = (bx - blocks_per_side/2 + 0.5) * bw + rng.uniform(-0.01, 0.01)
                oy = (by - blocks_per_side/2 + 0.5) * bw + rng.uniform(-0.01, 0.01)
                b = box(f"base_blk_{i}_{bx}_{by}", (bw*0.98, bw*0.98, course_h*0.98), (ox, oy, z), mat=MAT_STONE)
                bevel(b, 0.02)

    # --- 2. Wooden Tower (Tapered Cylinder = Vertical Planks) ---
    tower_z_base = base_h
    tower_z_center = tower_z_base + tower_h / 2.0
    # 12 vertices -> 12 vertical planks
    tower = cone("tower", tower_r_bot, tower_r_top, tower_h, (0, 0, tower_z_center), vertices=12, mat=MAT_WOOD)
    smooth(tower, 30.0) # Smooth shading for roundness, hard edges remain at plank seams

    # Horizontal Rings (Bands) at 1/3 and 2/3 height
    ring_h = 0.15
    for level in [1, 2]:
        z = tower_z_base + tower_h * level / 3.0
        r = tower_r_bot + (tower_r_top - tower_r_bot) * level / 3.0
        # Thin cylinder ring
        ring = cylinder(f"ring_{level}", r, ring_h, (0, 0, z), vertices=12, mat=MAT_WOOD)
        bevel(ring, 0.02)

    # --- 3. Roof (4-Sided Pyramid) ---
    roof_z_base = tower_z_base + tower_h
    roof_z_center = roof_z_base + roof_h / 2.0
    # vertices=4 makes a pyramid. Radius is circumradius of base square.
    # Overhang r = half diagonal of base square -> side = sqrt(2)*r.
    roof = cone("roof", roof_overhang_r, 0.05, roof_h, (0, 0, roof_z_center), vertices=4, mat=MAT_WOOD)
    smooth(roof, 30.0)
    bevel(roof, 0.03)

    # --- 4. Hub / Nacelle (Center of rotation at roof peak) ---
    hub_z = roof_z_base + roof_h + hub_d / 2.0
    hub = cylinder("hub", hub_r, hub_d, (0, 0, hub_z), rot=(90, 0, 0), vertices=10, mat=MAT_METAL)
    smooth(hub, 30.0)
    bevel(hub, 0.01)

    # --- 5. Blades (4 Prisms + Cross Bracing) ---
    # Profile in XY: Root at x=0, Tip at x=blade_len. Chord along Y.
    profile = [
        (0, -blade_root_w / 2.0),
        (blade_len, -blade_tip_w / 2.0),
        (blade_len, blade_tip_w / 2.0),
        (0, blade_root_w / 2.0)
    ]
    # Prism extrudes along Z (thickness). We want blade flat in XZ plane (horizontal).
    # So Rot X = -90. Then Rot Z for radial angle. Then add Pitch to X.
    # Rotation order in helper: X, Y, Z.
    # Final Rot X = -90 + pitch. Z = angle_z.
    
    brace_count = 3 # Querstreben at 25%, 50%, 75% span
    for i in range(4):
        angle_z = i * 90.0
        # Main Blade Plate
        b = prism(f"blade_{i}", profile, blade_thick, (0, 0, hub_z), 
                  rot=(-90 + blade_pitch, 0, angle_z), mat=MAT_METAL)
        smooth(b, 60.0)
        bevel(b, 0.01)

        # Cross Bracing (Querstreben) - Thin boxes spanning chord width at intervals
        # In blade local space (before rot): X=span, Y=chord, Z=thickness.
        # After Rot X=-90: X=span, Y=thickness (vertical), Z=-chord.
        # After Rot Z: Rotated around hub.
        # Easier: Create brace in world space at hub, rotate same as blade.
        # Brace profile: Thin along span (X), full chord width (Y), thick (Z).
        for j in range(1, brace_count + 1):
            span_frac = j / (brace_count + 1) # 0.25, 0.5, 0.75
            x_pos = blade_len * span_frac
            # Chord width at this span (linear interpolation)
            chord_w = blade_root_w + (blade_tip_w - blade_root_w) * span_frac
            brace_thick = 0.04
            # Create vertical brace (along Y local) then rotate with blade?
            # Let's create a box centered at hub, scaled, then rotated.
            # Local coords: X=span, Y=chord, Z=thick.
            # We want a box at x_pos, spanning chord_w in Y, thin in X (0.1), thick in Z (brace_thick).
            # But prism is easier for the plate. For brace, use box.
            # Box center in blade-local: (x_pos, 0, 0). Size: (0.1, chord_w, brace_thick).
            # Then apply same rotation as blade.
            # Helper `box` takes world loc and rot.
            # We can compute world position of brace center.
            # Blade Root at Hub (0,0,hub_z). Blade extends along angle_z direction (horizontal).
            # Pitch tilts it up.
            rad_z = math.radians(angle_z)
            rad_pitch = math.radians(blade_pitch)
            
            # Local vector from hub to brace center: (x_pos, 0, 0)
            # Apply Pitch (Rot X): (x_pos, 0, 0) -> (x_pos, 0, 0) ... wait.
            # Blade is flat. Pitch rotates around Span (X-axis).
            # So local coordinate: X along span, Y along chord (horizontal initially), Z thickness (vertical initially).
            # Rot X by pitch: Y -> Y*cos - Z*sin, Z -> Y*sin + Z*cos.
            # Since brace center is at Y=0, Z=0 in local blade coords. It stays at (x_pos, 0, 0).
            # Then Rot Z by angle_z: World X = x_pos * cos(angle_z), World Y = x_pos * sin(angle_z), World Z = 0.
            # Then add Hub Z.
            wx = x_pos * math.cos(rad_z)
            wy = x_pos * math.sin(rad_z)
            wz = hub_z # Pitch rotation around X-axis (span) keeps Z=0 for points on X-axis.
            
            # But the blade is rotated -90 deg first (to lay flat).
            # Let's trace: Profile in XY. Prism -> Vertical wall along Z (thickness).
            # Rot X -90: Wall lies flat in XY plane (Horizontal). Span along X, Chord along Y. Normal along Z.
            # Rot X +Pitch: Tilts leading edge (Y+) up. Normal tilts.
            # Rot Z: Spins around Z.
            # Brace center local: (x_pos, 0, 0).
            # After Rot X(-90+pitch): (x_pos, 0, 0) -> unchanged (on axis).
            # After Rot Z(angle_z): (x_pos*cos, x_pos*sin, 0).
            # World Pos: (wx, wy, hub_z).
            
            # Brace Orientation: 
            # It spans Chord direction (Local Y). 
            # After Rot X(-90+pitch): Local Y -> (0, cos(pitch), sin(pitch)) approx (0, 0.95, 0.3).
            # After Rot Z: Rotated around Z.
            # So brace is a box oriented along chord direction.
            # We can approximate by creating a box at world pos, rotated.
            # Rot X = -90 + pitch (makes chord vertical? No.)
            # Let's just use the same rotation as the blade for the brace box.
            # Box size: Span thickness (0.1), Chord width (chord_w), Brace thickness (0.04).
            # But box axes are fixed. If we rotate box with blade rot, its local X aligns with blade span.
            # We want brace to span chord (Blade Local Y).
            # So we need a box where Local Y = Chord.
            # Create box with size (chord_w, 0.1, brace_thick) -> Local X = Chord.
            # Then Rot X = -90 + pitch, Rot Z = angle_z.
            # Wait: Blade Rot: X=-90+pitch, Z=angle_z.
            # If Box Rot = Blade Rot: Box Local X -> Blade Local X (Span). Box Local Y -> Blade Local Y (Chord). Box Local Z -> Blade Local Z (Thick).
            # We want Box Local X to be Chord. So swap size X and Y.
            # Size: (0.1, chord_w, brace_thick) -> X=0.1 (Span), Y=chord_w (Chord), Z=Thick.
            # Rot same as blade: Box X aligns Span, Box Y aligns Chord. Perfect.
            
            brace = box(f"brace_{i}_{j}", (0.1, chord_w, brace_thick), (wx, wy, wz), 
                        rot=(-90 + blade_pitch, 0, angle_z), mat=MAT_METAL)
            bevel(brace, 0.005)

    # --- 6. Details: Door & Windows ---
    door_w, door_h = 1.0, 2.0
    door_z = base_h + door_h / 2.0
    # Door on +Y face (front)
    door_y = tower_r_bot + 0.06
    door = box("door", (door_w, 0.1, door_h), (0, door_y, door_z), mat=MAT_WOOD)
    bevel(door, 0.02)

    win_size = 0.5
    for level in range(3):
        z = base_h + 1.2 + level * 1.4
        # Radius at this height
        t = (z - base_h) / tower_h
        r_at_z = tower_r_bot + (tower_r_top - tower_r_bot) * t
        for side in range(4):
            ang = side * 90.0 + 45.0 # Offset 45 deg to sit between planks? Or on planks. Ref: "vertical planks". Windows on planks.
            ang = side * 90.0 # Centered on planks (0, 90, 180, 270)
            rad = math.radians(ang)
            x = math.sin(rad) * (r_at_z + 0.06)
            y = math.cos(rad) * (r_at_z + 0.06)
            rot_z = ang + 180 # Face outward
            win = box(f"win_{level}_{side}", (win_size, 0.06, win_size), (x, y, z), rot=(0, 0, rot_z), mat=MAT_METAL)
            bevel(win, 0.01)

    # --- 7. Ladder (on +X side for example) ---
    ladder_x = tower_r_bot + 0.1
    ladder_y = 0.0
    rung_count = int(tower_h / 0.45)
    for i in range(rung_count):
        z = base_h + 0.4 + i * 0.45
        # Rung along Y axis
        rung = cylinder(f"rung_{i}", 0.025, 0.5, (ladder_x, ladder_y, z), rot=(0, 90, 0), vertices=6, mat=MAT_METAL)
    # Side rails
    rail_h = tower_h - 0.5
    rail_z = base_h + 0.25 + rail_h/2
    for side in [-0.25, 0.25]:
        rail = cylinder(f"rail_{side}", 0.025, rail_h, (ladder_x, side, rail_z), rot=(90, 0, 0), vertices=6, mat=MAT_METAL)

    # --- Final Polish ---
    bevel(tower, 0.01)