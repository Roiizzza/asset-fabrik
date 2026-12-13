def build():
    # Flanges (steel)
    cylinder("flange_bottom", radius=0.25, depth=0.04, loc=(0, 0, 0.02), rot=(0, 0, 0), vertices=12, mat="steel_frame")
    cylinder("flange_top", radius=0.25, depth=0.04, loc=(0, 0, 0.28), rot=(0, 0, 0), vertices=12, mat="steel_frame")

    # Central hub (steel)
    cylinder("hub", radius=0.05, depth=0.22, loc=(0, 0, 0.15), rot=(0, 0, 0), vertices=12, mat="steel_frame")

    # Wound cable (rubber) - 12 windings, staggered by 15° each
    major_r = 0.058   # hub radius + cable radius
    minor_r = 0.008
    start_z = 0.048
    end_z = 0.252
    windings = 12

    for i in range(windings):
        z = start_z + (end_z - start_z) * i / (windings - 1)
        rot_z = i * 15
        torus(f"cable_{i}", major=major_r, minor=minor_r, loc=(0, 0, z), rot=(0, 0, rot_z),
              major_seg=12, minor_seg=4, mat="cable_rubber")