def build():
    import math
    import random
    rng = random.Random(1)

    # Materials
    MAT_WOOD = "oak_wood"
    MAT_IRON = "iron_fittings"

    # Dimensions (Spec: 1.2 x 0.7 x 0.75)
    W, D, H = 1.2, 0.7, 0.75
    TOP_THICK = 0.04
    OVERHANG = 0.03
    LEG_H = H - TOP_THICK           # 0.71
    LEG_R_TOP = 0.045
    LEG_R_BOT = 0.055
    APRON_THICK = 0.035
    APRON_H = 0.08
    DRAWER_W, DRAWER_D, DRAWER_H = 0.55, 0.035, 0.15
    CORBEL_S = 0.12
    SHELF_W, SHELF_D, SHELF_THICK = 0.9, 0.12, 0.03

    # Z-Höhen
    z_top_surf = H
    z_top_bot = z_top_surf - TOP_THICK
    z_leg_top = z_top_bot
    z_leg_bot = 0.0
    z_low_apron = APRON_H / 2
    z_high_apron = 0.50
    z_drawer_center = z_top_bot - 0.03 - DRAWER_H / 2
    z_corbel_center = z_top_bot - CORBEL_S / 2

    # Bein-Positionen
    leg_x = W / 2 - LEG_R_TOP
    leg_y = D / 2 - LEG_R_TOP
    V_LOW = 8  # Low poly segments for cylinders/cones

    # ---------- TISCHPLATTE ----------
    top = box("desktop", size=(W + 2*OVERHANG, D + 2*OVERHANG, TOP_THICK),
              loc=(0, 0, z_top_surf - TOP_THICK/2), mat=MAT_WOOD)
    bevel(top, 0.015)  # Subtle bevel
    smooth(top, False)

    # ---------- GEDRECHSELTE BEINE (Low Poly, 4 Teile pro Bein) ----------
    def make_leg(name, x, y):
        parts = []
        z = z_leg_bot

        # 1. Sockel
        h = 0.05
        b = cylinder(f"{name}_base", radius=LEG_R_BOT, depth=h,
                     loc=(x, y, z + h/2), vertices=V_LOW, mat=MAT_WOOD)
        smooth(b, True); parts.append(b)
        z += h

        # 2. Unterer Konus (Aufschwellung)
        h = 0.12
        c = cone(f"{name}_flare", radius1=LEG_R_BOT, radius2=LEG_R_BOT*0.7, depth=h,
                 loc=(x, y, z + h/2), vertices=V_LOW, mat=MAT_WOOD)
        smooth(c, True); parts.append(c)
        z += h

        # 3. Schaft (Hauptteil)
        shaft_h = z_high_apron - z - 0.05
        if shaft_h > 0:
            r_shaft = LEG_R_BOT * 0.7
            s = cylinder(f"{name}_shaft", radius=r_shaft, depth=shaft_h,
                         loc=(x, y, z + shaft_h/2), vertices=V_LOW, mat=MAT_WOOD)
            smooth(s, True); parts.append(s)
            z += shaft_h

        # 4. Oberer Konus zur Platte
        top_taper_h = z_leg_top - z
        if top_taper_h > 0:
            c2 = cone(f"{name}_top", radius1=LEG_R_BOT*0.7, radius2=LEG_R_TOP, depth=top_taper_h,
                      loc=(x, y, z + top_taper_h/2), vertices=V_LOW, mat=MAT_WOOD)
            smooth(c2, True); parts.append(c2)
        return parts

    for ix, x in enumerate((-leg_x, leg_x)):
        for iy, y in enumerate((-leg_y, leg_y)):
            for p in make_leg(f"leg_{ix}_{iy}", x, y):
                pass

    # ---------- UNTERRAHMEN (Low Aprons) ----------
    for iy, y in enumerate((-leg_y, leg_y)):
        a = box(f"apron_low_fb_{iy}", size=(2*leg_x, APRON_THICK, APRON_H),
                loc=(0, y, z_low_apron), mat=MAT_WOOD)
        smooth(a, False)
    for ix, x in enumerate((-leg_x, leg_x)):
        a = box(f"apron_low_lr_{ix}", size=(APRON_THICK, 2*leg_y - 2*APRON_THICK, APRON_H),
                loc=(x, 0, z_low_apron), mat=MAT_WOOD)
        smooth(a, False)

    # ---------- OBERER RAHMEN (High Aprons) ----------
    for iy, y in enumerate((-leg_y, leg_y)):
        a = box(f"apron_high_fb_{iy}", size=(2*leg_x, APRON_THICK, APRON_H),
                loc=(0, y, z_high_apron), mat=MAT_WOOD)
        smooth(a, False)
    for ix, x in enumerate((-leg_x, leg_x)):
        a = box(f"apron_high_lr_{ix}", size=(APRON_THICK, 2*leg_y - 2*APRON_THICK, APRON_H),
                loc=(x, 0, z_high_apron), mat=MAT_WOOD)
        smooth(a, False)

    # ---------- SEITENBLENDEN ----------
    panel_h = z_top_bot - (z_high_apron + APRON_H/2)
    panel_z = (z_high_apron + APRON_H/2) + panel_h/2
    panel_thick = APRON_THICK

    bp = box("panel_back", size=(2*leg_x, panel_thick, panel_h),
             loc=(0, leg_y + panel_thick/2, panel_z), mat=MAT_WOOD)
    smooth(bp, False)
    lp = box("panel_left", size=(panel_thick, 2*leg_y, panel_h),
             loc=(-leg_x - panel_thick/2, 0, panel_z), mat=MAT_WOOD)
    smooth(lp, False)
    rp = box("panel_right", size=(panel_thick, 2*leg_y, panel_h),
             loc=(leg_x + panel_thick/2, 0, panel_z), mat=MAT_WOOD)
    smooth(rp, False)

    # Vordere Füller
    drawer_half_w = DRAWER_W / 2
    gap_w = leg_x - drawer_half_w
    for side, x_pos in enumerate((-drawer_half_w - gap_w/2, drawer_half_w + gap_w/2)):
        fp = box(f"panel_front_{side}", size=(gap_w, panel_thick, panel_h),
                 loc=(x_pos, -leg_y - panel_thick/2, panel_z), mat=MAT_WOOD)
        smooth(fp, False)

    # ---------- ECKKONSOLEN (Low Poly Pyramiden) ----------
    for ix, x in enumerate((-leg_x, leg_x)):
        for iy, y in enumerate((-leg_y, leg_y)):
            # Cone with 4 vertices = Pyramid
            cb = cone(f"corbel_{ix}_{iy}", radius1=CORBEL_S/2, radius2=0.0, depth=CORBEL_S,
                      loc=(x, y, z_corbel_center + CORBEL_S/2), vertices=4, mat=MAT_WOOD)
            smooth(cb, False)

    # ---------- SCHUBLADENFRONT ----------
    drawer_y = -D/2 - DRAWER_D/2
    df = box("drawer_front", size=(DRAWER_W, DRAWER_D, DRAWER_H),
             loc=(0, drawer_y, z_drawer_center), mat=MAT_WOOD)
    bevel(df, 0.008)
    smooth(df, False)

    # Schlüsselloch
    kh = cylinder("keyhole", radius=0.006, depth=0.015,
                  loc=(0, drawer_y - DRAWER_D/2 - 0.001, z_drawer_center),
                  rot=(0, 90, 0), vertices=6, mat=MAT_IRON)
    smooth(kh, True)

    # Griff (Low Poly Torus)
    pull_z = z_drawer_center - DRAWER_H/2 + 0.04
    pl = torus("drawer_pull", major=0.025, minor=0.006,
               loc=(0, drawer_y - DRAWER_D/2 - 0.005, pull_z), rot=(90, 0, 0),
               major_seg=8, minor_seg=4, mat=MAT_IRON)
    smooth(pl, True)

    # ---------- BODENBRETT ----------
    sh = box("shelf", size=(SHELF_W, SHELF_D, SHELF_THICK),
             loc=(0, leg_y - SHELF_D/2, 0.4), mat=MAT_WOOD)
    smooth(sh, False)

    # ---------- REQUISITEN (Sehr Low Poly) ----------
    # Tintenfass
    ink = cylinder("inkwell", radius=0.025, depth=0.05,
                   loc=(0.35, 0.15, z_top_surf + 0.025), vertices=8, mat=MAT_IRON)
    smooth(ink, True)
    # Federhalter
    quill = cone("quill_holder", radius1=0.02, radius2=0.0, depth=0.1,
                 loc=(0.35, -0.15, z_top_surf + 0.05), vertices=8, mat=MAT_WOOD)
    smooth(quill, True)
    # Kerzenhalter
    candle = cylinder("candle_holder", radius=0.02, depth=0.12,
                      loc=(leg_x - 0.08, leg_y - 0.08, z_top_surf + 0.06), vertices=8, mat=MAT_IRON)
    smooth(candle, True)