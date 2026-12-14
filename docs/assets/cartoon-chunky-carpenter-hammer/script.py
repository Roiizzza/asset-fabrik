import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions & Placement ---
    # Target size: 0.12 x 0.12 x 0.4 (W, D, H)
    # Head centered at Z=0.1, Handle runs down to Z=-0.3
    head_center_z = 0.1
    head_w, head_d, head_h = 0.12, 0.10, 0.12
    handle_len = 0.40
    handle_r_top, handle_r_bot = 0.018, 0.012
    grip_z = -0.05
    cap_z = -0.3075
    tip_z = -0.325
    
    # Materials
    MAT_METAL = "metal_head"
    MAT_WOOD = "wood_handle"
    MAT_RUBBER = "rubber_grip"

    # --- 1. Hammer Head Main Block ---
    head = box(
        "head_main",
        (head_w, head_d, head_h),
        (0, 0, head_center_z),
        mat=MAT_METAL
    )
    bevel(head, 0.015)
    smooth(head)

    # --- 2. Striking Face (Right / +X) ---
    face_r = 0.055
    face_d = 0.035
    face_loc_x = head_w / 2.0 + face_d / 2.0
    face = cylinder(
        "head_face",
        face_r,
        face_d,
        (face_loc_x, 0, head_center_z),
        (0, 90, 0),
        vertices=16,
        mat=MAT_METAL
    )
    bevel(face, 0.005)
    smooth(face)

    rim = torus(
        "face_rim",
        face_r + 0.002,
        0.004,
        (face_loc_x, 0, head_center_z),
        (0, 90, 0),
        major_seg=16,
        minor_seg=6,
        mat=MAT_METAL
    )
    smooth(rim)

    # --- 3. Claw (Left / -X) - Two Tapered Prongs ---
    claw_len = 0.07
    claw_thick = 0.025
    claw_h = 0.04
    claw_base_x = -head_w / 2.0 - claw_len / 2.0
    
    claw1 = box(
        "claw_upper",
        (claw_len, claw_thick, claw_h),
        (claw_base_x, 0.02, head_center_z + 0.02),
        (0, 0, 25),
        mat=MAT_METAL
    )
    bevel(claw1, 0.006)
    smooth(claw1)
    
    claw2 = box(
        "claw_lower",
        (claw_len, claw_thick, claw_h),
        (claw_base_x, -0.02, head_center_z - 0.02),
        (0, 0, -25),
        mat=MAT_METAL
    )
    bevel(claw2, 0.006)
    smooth(claw2)
    
    root = box(
        "claw_root",
        (0.03, head_d * 0.8, head_h * 0.6),
        (-head_w / 2.0 - 0.015, 0, head_center_z),
        mat=MAT_METAL
    )
    bevel(root, 0.008)
    smooth(root)

    # --- 4. Handle (Tapered Cone along -Z) ---
    handle_loc_z = head_center_z - handle_len / 2.0
    handle = cone(
        "handle",
        handle_r_bot,
        handle_r_top,
        handle_len,
        (0, 0, handle_loc_z),
        (0, 0, 0),
        vertices=16,
        mat=MAT_WOOD
    )
    smooth(handle)

    # --- 5. Grip Ring (Torus) ---
    grip_major = handle_r_top + 0.010
    grip_minor = 0.006
    grip = torus(
        "grip_ring",
        grip_major,
        grip_minor,
        (0, 0, grip_z),
        (0, 0, 0),
        major_seg=24,
        minor_seg=10,
        mat=MAT_RUBBER
    )
    smooth(grip)

    for i in range(3):
        gz = grip_z - 0.008 + i * 0.008
        gr = torus(
            f"grip_groove_{i}",
            grip_major + 0.001,
            0.0012,
            (0, 0, gz),
            (0, 0, 0),
            major_seg=16,
            minor_seg=4,
            mat=MAT_RUBBER
        )
        smooth(gr)

    # --- 6. Metal Cap at Handle End ---
    cap_r = handle_r_bot + 0.002
    cap_h = 0.015
    cap = cylinder(
        "handle_cap",
        cap_r,
        cap_h,
        (0, 0, cap_z),
        (0, 0, 0),
        vertices=16,
        mat=MAT_METAL
    )
    bevel(cap, 0.003)
    smooth(cap)

    # --- 7. Cone Tip at Very End ---
    tip_h = 0.025
    tip_r1 = cap_r
    tip_r2 = 0.004
    tip = cone(
        "handle_tip",
        tip_r1,
        tip_r2,
        tip_h,
        (0, 0, tip_z),
        (0, 0, 0),
        vertices=12,
        mat=MAT_METAL
    )
    smooth(tip)

    # --- 8. Rivets through Head ---
    rivet_r = 0.004
    rivet_d = head_d + 0.02
    rivet_z_positions = [
        head_center_z + 0.03,
        head_center_z,
        head_center_z - 0.03
    ]
    rivet_x_positions = [-0.025, 0.0, 0.025]
    
    for i, rx in enumerate(rivet_x_positions):
        for j, rz in enumerate(rivet_z_positions):
            riv = cylinder(
                f"rivet_{i}_{j}",
                rivet_r,
                rivet_d,
                (rx, 0, rz),
                (0, 90, 0),
                vertices=8,
                mat=MAT_METAL
            )
            smooth(riv)

    # --- 9. Decorative Rivets on Face Rim ---
    for k in range(3):
        ang = math.radians(k * 120)
        rx = face_loc_x + (face_r - 0.008) * math.cos(ang)
        ry = (face_r - 0.008) * math.sin(ang)
        rz = head_center_z
        friv = cylinder(
            f"face_rivet_{k}",
            0.0035,
            0.02,
            (rx, ry, rz),
            (0, 90, 0),
            vertices=6,
            mat=MAT_METAL
        )
        smooth(friv)

    # --- 10. Wood Grain Suggestion ---
    for z in (
        head_center_z - 0.08,
        head_center_z - 0.18,
        head_center_z - 0.28
    ):
        r_at_z = handle_r_top + (
            handle_r_bot - handle_r_top
        ) * (head_center_z - z) / handle_len
        ring = torus(
            f"grain_ring_{z:.2f}",
            r_at_z + 0.0005,
            0.0008,
            (0, 0, z),
            (0, 0, 0),
            major_seg=12,
            minor_seg=3,
            mat=MAT_WOOD
        )
        smooth(ring)