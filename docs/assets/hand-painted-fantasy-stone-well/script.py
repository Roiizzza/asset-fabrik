def build():
    rnd = random.Random(1)

    MAT_STONE = "stone"
    MAT_WATER = "water"
    MAT_BUCKET = "metal_bucket"

    # ---- Main well dimensions ----
    outer_r = 0.60
    inner_r = 0.45
    wall_thick = outer_r - inner_r
    row_h = 0.30
    n_blocks = 12
    well_top = row_h * 3  # 0.90 m

    # ---- Foundation ----
    foundation = box("foundation", (1.32, 1.32, 0.04), (0.0, 0.0, 0.02), mat=MAT_STONE)
    bevel(foundation, 0.02, 2)
    smooth(foundation)

    # ---- Stone rows (3 stacked rows) ----
    for row in range(3):
        z_center = row * row_h + row_h * 0.5
        if row == 2:  # top rim row, overhanging and wulstig/rounded
            r_out = 0.65  # 0.05 m overhang over side walls (0.60)
            r_in = 0.50
            rad_mid = (r_out + r_in) * 0.5
            thick = r_out - r_in
            h = row_h * 1.15  # etwas dicker/wulstiger
            tan_w = (2.0 * math.pi * r_out / n_blocks) * 0.85
            bv = 0.06  # stark abgerundet für wulstigen Rand
        elif row == 1:  # middle row, smoother blocks
            r_out = outer_r
            r_in = inner_r
            rad_mid = (r_out + r_in) * 0.5
            thick = wall_thick
            h = row_h
            tan_w = (2.0 * math.pi * r_out / n_blocks) * 0.90
            bv = 0.02
        else:  # bottom row, rougher blocks
            r_out = outer_r
            r_in = inner_r
            rad_mid = (r_out + r_in) * 0.5
            thick = wall_thick
            h = row_h
            tan_w = (2.0 * math.pi * r_out / n_blocks) * 0.80
            bv = 0.04

        for i in range(n_blocks):
            angle = math.radians(i * (360.0 / n_blocks) + rnd.uniform(-5.0, 5.0))
            x = rad_mid * math.cos(angle)
            y = rad_mid * math.sin(angle)
            z = z_center + rnd.uniform(-0.005, 0.005)
            hh = h + rnd.uniform(-0.015, 0.015)
            blk = box(f"stone_r{row}_b{i}", (thick, tan_w, hh), (x, y, z),
                      rot=(0.0, 0.0, math.degrees(angle)), mat=MAT_STONE)
            bevel(blk, bv, 2)
            smooth(blk)

    # ---- Moss / rubble at bottom left of lower row ----
    for i in range(12):
        angle = math.radians(rnd.uniform(170.0, 260.0))
        r = rnd.uniform(0.52, 0.70)
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        z = rnd.uniform(0.02, 0.14)
        sx = rnd.uniform(0.07, 0.14)
        sy = rnd.uniform(0.07, 0.14)
        sz = rnd.uniform(0.03, 0.09)
        m = box(f"moss_{i}", (sx, sy, sz), (x, y, z),
                rot=(0.0, 0.0, rnd.uniform(0.0, 360.0)), mat=MAT_STONE)
        bevel(m, 0.01, 1)
        smooth(m)

    # ---- Inner water volume ----
    water_depth = well_top - 0.06
    water_vol = cylinder("water_vol", inner_r + 0.02, water_depth,
                         (0.0, 0.0, 0.03 + water_depth * 0.5),
                         mat=MAT_WATER, vertices=16)
    smooth(water_vol)

    # ---- Water surface ----
    surf_size = (inner_r * 2.0 + 0.04, inner_r * 2.0 + 0.04, 0.02)
    water_surf = box("water_surf", surf_size, (0.0, 0.0, well_top - 0.02), mat=MAT_WATER)
    bevel(water_surf, 0.01, 1)
    smooth(water_surf)

    # ---- Bucket (set 0.02 m deeper into the rim) ----
    bucket_bottom = well_top - 0.02
    bucket_h = 0.30
    bucket_center = bucket_bottom + bucket_h * 0.5
    bucket_r = 0.14

    bucket_body = cylinder("bucket_body", bucket_r, bucket_h,
                           (0.0, 0.0, bucket_center), mat=MAT_BUCKET, vertices=12)
    bevel(bucket_body, 0.015, 2)
    smooth(bucket_body)

    # vertical staves
    for i in range(8):
        angle = math.radians(i * 45.0)
        x = bucket_r * math.cos(angle)
        y = bucket_r * math.sin(angle)
        st = box(f"bucket_stave_{i}", (0.015, 0.015, bucket_h),
                 (x, y, bucket_center), rot=(0.0, 0.0, math.degrees(angle)), mat=MAT_BUCKET)
        bevel(st, 0.005, 1)
        smooth(st)

    # horizontal bands + rivets
    band_zs = [bucket_bottom + 0.07, bucket_bottom + bucket_h - 0.07]
    for bz in band_zs:
        ba = torus(f"bucket_band_{bz}", bucket_r + 0.010, 0.008,
                   (0.0, 0.0, bz), (0.0, 0.0, 0.0), major_seg=12, minor_seg=4, mat=MAT_BUCKET)
        smooth(ba)
        for j in range(8):
            aj = math.radians(j * 45.0 + rnd.uniform(-8.0, 8.0))
            rx = (bucket_r + 0.010) * math.cos(aj)
            ry = (bucket_r + 0.010) * math.sin(aj)
            rv = sphere(f"bucket_rivet_{bz}_{j}", 0.006, (rx, ry, bz),
                        segments=6, rings=4, mat=MAT_BUCKET)
            smooth(rv)

    # ---- Rope handle: twisted rope ring, knot, and bail over bucket ----
    handle_z = bucket_bottom + bucket_h + 0.03
    handle_r = 0.22  # bail over the bucket
    # twisted rope look: higher segment count torus
    handle = torus("bucket_handle", handle_r, 0.012, (0.0, 0.0, handle_z),
                   (90.0, 0.0, 0.0), major_seg=32, minor_seg=6, mat=MAT_BUCKET)
    smooth(handle)

    # knot on top of handle
    knot = sphere("handle_knot", 0.022, (0.0, 0.0, handle_z + 0.05),
                  segments=10, rings=8, mat=MAT_BUCKET)
    smooth(knot)

    # rope down into the well
    rope_bottom_z = bucket_center - bucket_h * 0.5 - 0.02
    rope_len = handle_z + 0.05 - rope_bottom_z
    rope = cylinder("rope", 0.010, rope_len,
                    (0.0, 0.0, rope_bottom_z + rope_len * 0.5),
                    mat=MAT_BUCKET, vertices=10)
    smooth(rope)