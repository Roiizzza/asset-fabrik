import math
import random

def build():
    rng = random.Random(1)

    # --- Dimensions ---
    plate_radius = 0.125
    plate_h = 0.01
    plate_z = plate_h / 2

    # Donut 1 (Bottom): OD 0.20 m, height 0.06 m
    d1_major = 0.10
    d1_minor = 0.03
    d1_z = plate_h + d1_minor

    # Donut 2 (Middle): OD 0.16 m, height 0.05 m
    d2_major = 0.08
    d2_minor = 0.025
    d2_z = d1_z + d1_minor + d2_minor

    # Donut 3 (Top): OD 0.12 m, height 0.04 m
    d3_major = 0.06
    d3_minor = 0.02
    d3_z = d2_z + d2_minor + d3_minor

    # Toothpick
    pick_h = 0.14
    pick_w = 0.003
    pick_z = d3_z + d3_minor + pick_h / 2

    # Flag
    flag_w = 0.025
    flag_h = 0.04
    flag_d = 0.001
    flag_z = d3_z + d3_minor + pick_h + flag_h / 2

    all_objs = []

    # --- 1. Base Plate ---
    plate = cylinder("plate", plate_radius, plate_h, (0, 0, plate_z), (0, 0, 0), vertices=24, mat="sprinkles")
    bevel(plate, 0.003)
    smooth(plate)
    all_objs.append(plate)

    # --- Helper: Donut with glaze, drips, sprinkles ---
    def make_donut(name, major, minor, cz, dough_seg, glaze_seg, drip_count, sprinkle_count):
        objs = []

        # Dough torus
        dough = torus(f"{name}_dough", major, minor, (0, 0, cz), (0, 0, 0),
                      major_seg=dough_seg, minor_seg=max(6, dough_seg // 2), mat="dough")
        smooth(dough)
        objs.append(dough)

        # Glaze torus on top half
        g_minor = minor * 0.5
        g_z = cz + minor * 0.5
        glaze = torus(f"{name}_glaze", major, g_minor, (0, 0, g_z), (0, 0, 0),
                      major_seg=glaze_seg, minor_seg=max(4, glaze_seg // 2), mat="glaze_variants")
        smooth(glaze)
        objs.append(glaze)

        # Outer dripping glaze cones
        for i in range(drip_count):
            ang = rng.uniform(0, 2 * math.pi)
            ox = (major + minor) * math.cos(ang)
            oy = (major + minor) * math.sin(ang)
            drip = cone(f"{name}_drip_o_{i}", 0.008, 0.0, minor * 0.7, (ox, oy, cz), (-90, 0, 0), vertices=8, mat="glaze_variants")
            smooth(drip)
            objs.append(drip)

        # Inner dripping glaze cones
        for i in range(drip_count // 2):
            ang = rng.uniform(0, 2 * math.pi)
            ix = (major - minor) * math.cos(ang)
            iy = (major - minor) * math.sin(ang)
            drip = cone(f"{name}_drip_i_{i}", 0.005, 0.0, minor * 0.5, (ix, iy, cz), (-90, 0, 0), vertices=6, mat="glaze_variants")
            smooth(drip)
            objs.append(drip)

        # Sprinkles on top glaze surface
        for i in range(sprinkle_count):
            u = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(major * 0.45, major * 0.92)
            sx = r * math.cos(u)
            sy = r * math.sin(u)
            sz = g_z + g_minor + 0.002
            h = 0.004
            rad = 0.0015
            sp = cylinder(f"{name}_spr_{i}", rad, h, (sx, sy, sz + h / 2), (0, 0, 0), vertices=6, mat="sprinkles")
            smooth(sp)
            objs.append(sp)

        return objs

    # --- Build Donuts ---
    all_objs.extend(make_donut("donut1", d1_major, d1_minor, d1_z, 16, 16, 8, 20))
    all_objs.extend(make_donut("donut2", d2_major, d2_minor, d2_z, 14, 14, 6, 15))
    all_objs.extend(make_donut("donut3", d3_major, d3_minor, d3_z, 12, 12, 4, 10))

    # --- Toothpick ---
    pick = box("toothpick", (pick_w, pick_w, pick_h), (0, 0, pick_z), (0, 0, 0), mat="dough")
    bevel(pick, 0.0005)
    smooth(pick)
    all_objs.append(pick)

    # --- Flag (triangle prism) ---
    flag_pts = [(0, 0), (flag_w, 0), (0, flag_h)]
    flag = prism("flag", flag_pts, flag_d, (0, -flag_d / 2, flag_z), (90, 0, 0), mat="glaze_variants")
    smooth(flag)
    bevel(flag, 0.001)
    all_objs.append(flag)

    return all_objs