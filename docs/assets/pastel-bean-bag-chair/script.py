def build():
    # Base cylinder for flat bottom (height 0.15m, radius 0.4m)
    # Bottom at Z=0, Top at Z=0.15
    base = cylinder(
        "beanbag_base",
        radius=0.4,
        depth=0.15,
        loc=(0.0, 0.0, 0.075),
        rot=(0, 0, 0),
        segments=24,
        cap_ends=True,
        mat="fabric"
    )
    smooth(base, True)

    # Top sphere for rounded upper body (radius 0.4m, scaled Z ~0.56)
    # Half-height = 0.4 * 0.5625 = 0.225m. Center at Z=0.375.
    # Top at 0.6, Bottom at 0.15 (matches cylinder top).
    body = sphere(
        "beanbag_body",
        radius=0.4,
        loc=(0.0, 0.0, 0.375),
        rot=(0, 0, 0),
        segments=24,
        rings=16,
        scale=(1.0, 1.0, 0.5625),
        mat="fabric"
    )
    smooth(body, True)

    # Subtle rim at base: thin torus (major 0.38m, minor 0.02m)
    # Center at Z=0.02 so bottom sits at 0.0.
    rim = torus(
        "beanbag_rim",
        major=0.38,
        minor=0.02,
        loc=(0.0, 0.0, 0.02),
        rot=(0, 0, 0),
        major_seg=32,
        minor_seg=12,
        mat="base_plastic"
    )
    smooth(rim, True)