def build():
    # Parameters
    base_h = 0.02
    cloud_base_z = base_h
    cloud_center_z = cloud_base_z + 0.09  # ~0.11
    cloud_top_z = cloud_base_z + 0.17     # ~0.19
    
    # Materials
    MAT_SHELL = "matte_plastic_shell"
    MAT_CORE = "emissive_core"
    
    # Low poly sphere settings
    SEG = 6
    RINGS = 5
    
    # --- Base (Puck) ---
    base = cylinder(
        "base_puck",
        radius=0.065,
        depth=base_h,
        loc=(0.0, 0.0, base_h / 2),
        rot=(0, 0, 0),
        vertices=12,
        mat=MAT_SHELL
    )
    smooth(base, True)
    
    # --- Cloud Shell Spheres (Overlapping) ---
    # Main central sphere
    s1 = sphere("cloud_main", 0.075, (0.0, 0.0, cloud_center_z), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    # Left / Right
    s2 = sphere("cloud_left", 0.055, (-0.11, 0.0, cloud_center_z - 0.01), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    s3 = sphere("cloud_right", 0.055, (0.11, 0.0, cloud_center_z - 0.01), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    # Front / Back (Y-axis)
    s4 = sphere("cloud_front", 0.04, (0.0, 0.04, cloud_center_z - 0.01), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    s5 = sphere("cloud_back", 0.04, (0.0, -0.04, cloud_center_z - 0.01), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    # Top puff
    s6 = sphere("cloud_top", 0.04, (0.0, 0.0, cloud_top_z - 0.04), (0, 0, 0), SEG, RINGS, mat=MAT_SHELL)
    
    cloud_parts = [s1, s2, s3, s4, s5, s6]
    for obj in cloud_parts:
        smooth(obj, True)
    
    # --- Emissive Core (Inside) ---
    core = sphere(
        "emissive_core",
        radius=0.045,
        loc=(0.0, 0.0, cloud_center_z),
        rot=(0, 0, 0),
        segments=SEG,
        rings=RINGS,
        mat=MAT_CORE
    )
    smooth(core, True)
    
    # --- Power Cord Exit (Back of base) ---
    cord_r = 0.006
    cord_depth = 0.025
    # Position at back of base (y = -radius - cord_r), centered vertically in base
    cord = cylinder(
        "cord_exit",
        radius=cord_r,
        depth=cord_depth,
        loc=(0.0, -0.065 - cord_r, base_h / 2),
        rot=(-90, 0, 0),  # Point along -Y
        vertices=8,
        mat=MAT_SHELL
    )
    smooth(cord, True)