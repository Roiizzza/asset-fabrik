def build():
    import math

    # Barrel body
    barrel = cylinder("barrel_body", radius=0.4, depth=1.2, loc=(0, 0, 0), rot=(0, 0, 0), vertices=12, mat="wood")
    smooth(barrel)
    bevel(barrel, width=0.01, segments=2)

    # Iron bands (top and bottom) as thin torus rings
    band_major = 0.41
    band_minor = 0.025
    top_band = torus("band_top", major=band_major, minor=band_minor, loc=(0, 0, 0.6), rot=(90, 0, 0), major_seg=16, minor_seg=4, mat="iron")
    smooth(top_band)
    bevel(top_band, width=0.005, segments=2)

    bot_band = torus("band_bot", major=band_major, minor=band_minor, loc=(0, 0, -0.6), rot=(90, 0, 0), major_seg=16, minor_seg=4, mat="iron")
    smooth(bot_band)
    bevel(bot_band, width=0.005, segments=2)

    # Cork (small cylinder on top, 0.2m diameter, 0.1m height)
    cork = cylinder("cork", radius=0.1, depth=0.1, loc=(0, 0, 0.65), rot=(0, 0, 0), vertices=8, mat="wood")
    smooth(cork)
    bevel(cork, width=0.005, segments=2)

    # Shallow grooves for rune decals on barrel surface (thin boxes)
    groove_h = 1.0
    groove_w = 0.015
    groove_d = 0.015
    for i in range(4):
        ang = i * 90.0
        rad = math.radians(ang)
        x = band_major * math.cos(rad)
        y = band_major * math.sin(rad)
        gr = box(f"groove_{i}", size=(groove_w, groove_d, groove_h), loc=(x, y, 0), rot=(0, 0, ang), mat="wood")
        smooth(gr)

    # Glowing rune accents on each band (small spheres with glass material)
    rune_rad = 0.035
    rune_ang = 45.0
    r = math.radians(rune_ang)
    rx = band_major * math.cos(r)
    ry = band_major * math.sin(r)

    rune_top = sphere("rune_top", radius=rune_rad, loc=(rx, ry, 0.6), rot=(0, 0, 0), segments=8, rings=6, mat="glass")
    smooth(rune_top)

    rune_bot = sphere("rune_bot", radius=rune_rad, loc=(rx, ry, -0.6), rot=(0, 0, 0), segments=8, rings=6, mat="glass")
    smooth(rune_bot)