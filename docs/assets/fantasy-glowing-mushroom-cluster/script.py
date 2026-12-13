def build():
    import random
    import math

    random.seed(42)  # reproducible cluster

    num_mushrooms = random.randint(5, 7)
    cluster_radius = 0.6  # slightly larger to avoid intersection with bigger caps

    for i in range(num_mushrooms):
        # random position in circle
        angle = random.uniform(0, 2 * math.pi)
        r = random.uniform(0, cluster_radius)
        x = r * math.cos(angle)
        y = r * math.sin(angle)

        # stem dimensions (reviewer: radius 0.05, height 0.6-0.9)
        stem_h = random.uniform(0.6, 0.9)
        stem_r = 0.05
        stem_loc = (x, y, stem_h / 2)

        # cap dimensions (reviewer: base radius 0.3-0.5, height 0.2-0.4)
        cap_r = random.uniform(0.3, 0.5)
        cap_h = random.uniform(0.2, 0.4)
        cap_base_z = stem_h
        cap_loc = (x, y, cap_base_z)

        # gill dimensions (thin disk under cap)
        gill_r = cap_r * 0.95
        gill_depth = 0.01
        gill_loc = (x, y, cap_base_z - gill_depth / 2)

        # glow sphere at cap center (centroid of cone at h/4 from base)
        glow_r = 0.04
        glow_loc = (x, y, cap_base_z + cap_h * 0.25)

        # create primitives (12 segments for low-poly)
        stem_obj = cylinder(f"stem_{i}", stem_r, stem_h, stem_loc, (0, 0, 0), vertices=12, mat="stem")
        cap_obj = cone(f"cap_{i}", cap_r, 0.0, cap_h, cap_loc, (0, 0, 0), vertices=12, mat="cap")
        gill_obj = cylinder(f"gill_{i}", gill_r, gill_depth, gill_loc, (0, 0, 0), vertices=12, mat="cap")
        glow_obj = sphere(f"glow_{i}", glow_r, glow_loc, (0, 0, 0), segments=8, rings=6, mat="glow")

        # smooth shading for organic look
        smooth(stem_obj, True)
        smooth(cap_obj, True)
        smooth(gill_obj, True)
        smooth(glow_obj, True)