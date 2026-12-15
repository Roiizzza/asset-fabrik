def build():
    import math
    import random

    rng = random.Random(12345)

    # --- Dimensions (Spec: 0.7 x 0.4 x 0.35 total) ---
    W, D, H_total = 0.7, 0.4, 0.35
    plank_t = 0.025
    post_w = 0.04
    lid_t = 0.03
    H_body = H_total - lid_t  # 0.32

    band_h = 0.02
    band_t = 0.006
    band_w = 0.03  # Width of vertical corner bands

    hinge_r = 0.012
    hinge_d = 0.04

    arrow_len = 0.60
    arrow_r = 0.005
    tip_len = 0.04
    tip_base_r = 0.008
    fletch_l, fletch_w, fletch_t = 0.04, 0.015, 0.003  # Length along shaft, width, thickness
    strap_major = 0.035
    strap_minor = 0.003
    handle_major = 0.045
    handle_minor = 0.008

    # ============================================================
    # CRATE BODY: 5 planks (bottom + 4 sides) + 4 corner posts
    # Outer dims: W x D x H_body
    # ============================================================
    # Bottom
    box("crate_bottom", size=(W, D, plank_t), loc=(0, 0, plank_t*0.5), mat="oak_wood")
    # Sides
    box("crate_front", size=(W, plank_t, H_body), loc=(0, -D*0.5 + plank_t*0.5, H_body*0.5), mat="oak_wood")
    box("crate_back",  size=(W, plank_t, H_body), loc=(0,  D*0.5 - plank_t*0.5, H_body*0.5), mat="oak_wood")
    box("crate_left",  size=(plank_t, D, H_body), loc=(-W*0.5 + plank_t*0.5, 0, H_body*0.5), mat="oak_wood")
    box("crate_right", size=(plank_t, D, H_body), loc=( W*0.5 - plank_t*0.5, 0, H_body*0.5), mat="oak_wood")

    # Corner posts (vertical, at outer corners)
    corners = [
        (-W*0.5 + post_w*0.5, -D*0.5 + post_w*0.5),
        ( W*0.5 - post_w*0.5, -D*0.5 + post_w*0.5),
        (-W*0.5 + post_w*0.5,  D*0.5 - post_w*0.5),
        ( W*0.5 - post_w*0.5,  D*0.5 - post_w*0.5),
    ]
    for i, (cx, cy) in enumerate(corners):
        obj = box(f"corner_post_{i}", size=(post_w, post_w, H_body), loc=(cx, cy, H_body*0.5), mat="oak_wood")
        bevel(obj, 0.003)

    for name in ["crate_bottom", "crate_front", "crate_back", "crate_left", "crate_right"]:
        bevel(bpy.data.objects[name], 0.004)

    # ============================================================
    # IRON BANDS: 3 Horizontal bands (flat boxes)
    # ============================================================
    band_zs = [0.05, H_body*0.5, H_body - 0.05]
    inner_w = W - 2*post_w
    inner_d = D - 2*post_w
    for bi, bz in enumerate(band_zs):
        # Front/Back strips (along X)
        box(f"band_h_{bi}_front", size=(inner_w, band_t, band_h), loc=(0, -D*0.5 + post_w + band_t*0.5, bz), mat="wrought_iron")
        box(f"band_h_{bi}_back",  size=(inner_w, band_t, band_h), loc=(0,  D*0.5 - post_w - band_t*0.5, bz), mat="wrought_iron")
        # Left/Right strips (along Y)
        box(f"band_h_{bi}_left",  size=(band_t, inner_d, band_h), loc=(-W*0.5 + post_w + band_t*0.5, 0, bz), mat="wrought_iron")
        box(f"band_h_{bi}_right", size=(band_t, inner_d, band_h), loc=( W*0.5 - post_w - band_t*0.5, 0, bz), mat="wrought_iron")

    # ============================================================
    # VERTICAL CORNER BANDS: Continuous iron strips at 4 vertical edges
    # ============================================================
    for i, (cx, cy) in enumerate(corners):
        # Signs for offset direction
        sx = 1 if cx > 0 else -1
        sy = 1 if cy > 0 else -1
        # Band on X-face (covers front/back edge of post)
        box(f"band_v_{i}_x", size=(band_w, band_t, H_body), 
            loc=(cx + sx*(band_w - post_w)*0.5, cy, H_body*0.5), mat="wrought_iron")
        # Band on Y-face (covers left/right edge of post)
        box(f"band_v_{i}_y", size=(band_t, band_w, H_body), 
            loc=(cx, cy + sy*(band_w - post_w)*0.5, H_body*0.5), mat="wrought_iron")

    # ============================================================
    # LID: Single plank with overhang
    # ============================================================
    lid_z = H_body + lid_t * 0.5
    lid = box("lid", size=(W + 0.04, D + 0.04, lid_t), loc=(0, 0, lid_z), mat="oak_wood")
    bevel(lid, 0.004)

    # ============================================================
    # HINGE: Single cylinder at back center
    # ============================================================
    hinge_y = D*0.5 + 0.02  # Centered on back edge (lid overhang 0.02)
    h = cylinder("hinge_main", radius=hinge_r, depth=hinge_d, loc=(0, hinge_y, H_body), rot=(0, 90, 0), vertices=10, mat="wrought_iron")
    smooth(h)

    # ============================================================
    # CARRY HANDLES: Torus on short sides (Left/Right) at mid height
    # ============================================================
    handle_z = H_body * 0.5
    for hx, label in [(-W*0.5 - 0.02, "left"), (W*0.5 + 0.02, "right")]:
        h = torus(f"handle_{label}", major=handle_major, minor=handle_minor, loc=(hx, 0, handle_z), rot=(0, 90, 0), major_seg=16, minor_seg=4, mat="wrought_iron")
        smooth(h)

    # ============================================================
    # ARROWS: 20 arrows in 4 bundles of 5, standing on LID
    # ============================================================
    bundles = 4
    per_bundle = 5
    arrow_id = 0
    # Bundle centers on lid top surface (Z = H_total)
    # Lid top is at H_body + lid_t = 0.35. Arrange in 2x2 grid.
    spacing_x, spacing_y = 0.25, 0.15
    bundle_centers = [
        (-spacing_x, -spacing_y),
        ( spacing_x, -spacing_y),
        (-spacing_x,  spacing_y),
        ( spacing_x,  spacing_y),
    ]
    base_z = H_total  # Arrows stand on lid

    for bi, (bx, by) in enumerate(bundle_centers):
        arrow_positions = []
        for _ in range(per_bundle):
            ox = rng.uniform(-0.015, 0.015)
            oy = rng.uniform(-0.015, 0.015)
            arrow_positions.append((bx + ox, by + oy))

        # Straps around bundle (horizontal torus)
        strap_z1 = base_z + arrow_len * 0.5
        strap_z2 = base_z + 0.06
        for si, sz in enumerate([strap_z1, strap_z2]):
            strap = torus(f"strap_{bi}_{si}", major=strap_major, minor=strap_minor, loc=(bx, by, sz), rot=(90, 0, 0), major_seg=12, minor_seg=4, mat="wrought_iron")
            smooth(strap)

        for ai, (ax, ay) in enumerate(arrow_positions):
            # Shaft (upright along Z)
            shaft_z = base_z + arrow_len * 0.5
            shaft = cylinder(f"arrow_{arrow_id}_shaft", radius=arrow_r, depth=arrow_len, loc=(ax, ay, shaft_z), rot=(0, 0, 0), vertices=8, mat="oak_wood")
            smooth(shaft)

            # Tip at top
            tip_z = base_z + arrow_len + tip_len * 0.5
            tip = cone(f"arrow_{arrow_id}_tip", radius1=tip_base_r, radius2=0.0, depth=tip_len, loc=(ax, ay, tip_z), rot=(0, 0, 0), vertices=8, mat="wrought_iron")
            smooth(tip)

            # Fletchings at bottom (rear): 3 boxes splayed 120 deg
            # Box size: (width, thickness, length) -> (fletch_w, fletch_t, fletch_l)
            # Orientation: Length along radial, Thickness along Z (shaft), Width along tangential.
            # Rotation: X=90 (Y->Z), Z=angle (Z->Radial)
            fletch_center_z = base_z + fletch_l * 0.5
            for fi in range(3):
                ang = math.radians(fi * 120)
                # Offset center slightly outward so inner edge touches shaft
                offset = fletch_l * 0.5 + arrow_r
                fx = ax + math.cos(ang) * offset
                fy = ay + math.sin(ang) * offset
                
                f = box(f"arrow_{arrow_id}_fletch_{fi}", size=(fletch_w, fletch_t, fletch_l), loc=(fx, fy, fletch_center_z), rot=(90, 0, math.degrees(ang)), mat="feather_fletch")
                smooth(f)

            arrow_id += 1

    # ============================================================
    # FINAL TOUCHES
    # ============================================================
    for obj in bpy.data.objects:
        # Ensure wood parts have bevel (arrows/fletchings excluded)
        if obj.active_material and obj.active_material.name == "oak_wood":
            if "arrow" not in obj.name and "fletch" not in obj.name:
                if not any(m.type == 'BEVEL' for m in obj.modifiers):
                    bevel(obj, 0.003)
        # Smooth metal/feathers
        if obj.active_material and obj.active_material.name in ("wrought_iron", "feather_fletch"):
            smooth(obj)

    return