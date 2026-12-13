import math
import random

def build():
    # --- Constants & Dimensions ---
    TOTAL_H = 0.9
    HAFT_LEN = 0.62
    HAFT_R_BOT = 0.025
    HAFT_R_TOP = 0.022  # Taper towards head
    HEAD_CZ = HAFT_LEN  # Head center Z (top of haft)
    HEAD_THICK = 0.08   # Y depth (spec size_m[1])
    HEAD_W = 0.25       # X width (spec size_m[0])
    
    UPPER_BLADE_H = 0.20
    UPPER_BLADE_W = HEAD_W
    LOWER_BLADE_H = 0.20
    LOWER_BLADE_W = 0.28  # Wider lower blade
    
    MAT_STEEL = "axe_steel"
    MAT_WOOD = "haft_wood"
    MAT_LEATHER = "leather_wrap"
    
    rng = random.Random(12345)

    # ==========================================
    # 1. HAFT (Tapered Wood)
    # ==========================================
    haft = cone("haft", HAFT_R_BOT, HAFT_R_TOP, HAFT_LEN, (0, 0, HAFT_LEN/2), (0,0,0), vertices=10, mat=MAT_WOOD)
    bevel(haft, 0.003)
    smooth(haft)

    # ==========================================
    # 2. AXE HEAD (Double Blade Asymmetric)
    # ==========================================
    # Central Socket
    socket = box("head_socket", (0.06, HEAD_THICK, 0.06), (0, 0, HEAD_CZ), mat=MAT_STEEL)
    bevel(socket, 0.01)

    # Upper Blade: Long, pointy, pointing UP (+Z)
    u_h, u_w = UPPER_BLADE_H, UPPER_BLADE_W
    upper_blade = prism("blade_upper", 
                        [(-u_w/2, 0), (0, u_h), (u_w/2, 0)], 
                        HEAD_THICK, (0, HEAD_THICK/2, HEAD_CZ + u_h/3), (-90, 0, 0), mat=MAT_STEEL)
    bevel(upper_blade, 0.01)

    # Lower Blade: Wider, curved down (-Z)
    l_h, l_w = LOWER_BLADE_H, LOWER_BLADE_W
    lower_blade = prism("blade_lower", 
                        [(-l_w/2, 0), (0, -l_h), (l_w/2, 0)], 
                        HEAD_THICK, (0, HEAD_THICK/2, HEAD_CZ - l_h/3), (-90, 0, 0), mat=MAT_STEEL)
    bevel(lower_blade, 0.01)

    # Edge Reinforcements (Thin boxes along sharp edges)
    edge_thick = 0.008
    # Upper Edges
    u_len = math.hypot(u_w/2, u_h)
    u_ang = math.degrees(math.atan2(u_h, u_w/2))
    box("edge_ul", (u_len, edge_thick, HEAD_THICK), (-u_w/4, 0, HEAD_CZ + u_h/2), (0, 0, 180 - u_ang), mat=MAT_STEEL)
    box("edge_ur", (u_len, edge_thick, HEAD_THICK), (u_w/4, 0, HEAD_CZ + u_h/2), (0, 0, u_ang), mat=MAT_STEEL)
    # Lower Edges
    l_len = math.hypot(l_w/2, l_h)
    l_ang = math.degrees(math.atan2(l_h, l_w/2))
    box("edge_ll", (l_len, edge_thick, HEAD_THICK), (-l_w/4, 0, HEAD_CZ - l_h/2), (0, 0, -l_ang), mat=MAT_STEEL)
    box("edge_lr", (l_len, edge_thick, HEAD_THICK), (l_w/4, 0, HEAD_CZ - l_h/2), (0, 0, -180 + l_ang), mat=MAT_STEEL)

    # Spine (Center back)
    spine = box("head_spine", (0.03, 0.015, HEAD_THICK), (0, 0, HEAD_CZ), mat=MAT_STEEL)
    bevel(spine, 0.005)

    # ==========================================
    # 3. UPPER METAL BAND (Cuff)
    # ==========================================
    band_u_z = HEAD_CZ - 0.01
    band_u = cylinder("band_upper", HAFT_R_TOP + 0.01, 0.02, (0, 0, band_u_z), (0,0,0), vertices=12, mat=MAT_STEEL)
    bevel(band_u, 0.003)
    smooth(band_u)

    # ==========================================
    # 4. LEATHER WRAP + 2x2 RIVETS
    # ==========================================
    wrap_z = HAFT_LEN * 0.5
    wrap_h = 0.12
    wrap_r = HAFT_R_BOT + 0.008
    wrap = cylinder("leather_wrap", wrap_r, wrap_h, (0, 0, wrap_z), (0,0,0), vertices=12, mat=MAT_LEATHER)
    bevel(wrap, 0.003)
    smooth(wrap)

    # 4 Rivets: 2 Angles (45, 135), 2 Heights (+/- 0.025)
    rivet_r = 0.005
    rivet_d = 0.012
    angles = [45, 135]
    z_offs = [-0.025, 0.025]
    idx = 0
    for ang in angles:
        for zoff in z_offs:
            rad = math.radians(ang)
            rx = wrap_r * math.cos(rad)
            ry = wrap_r * math.sin(rad)
            rz = wrap_z + zoff
            riv = cylinder(f"wrap_rivet_{idx}", rivet_r, rivet_d, (rx, ry, rz), (0, 90, ang), vertices=6, mat=MAT_STEEL)
            smooth(riv)
            bevel(riv, 0.002)
            idx += 1

    # ==========================================
    # 5. LOWER METAL BAND (Triangular Cutouts)
    # ==========================================
    band_l_z = HAFT_LEN * 0.75
    band_l = cylinder("band_lower", HAFT_R_BOT * 1.2, 0.025, (0, 0, band_l_z), (0,0,0), vertices=12, mat=MAT_STEEL)
    bevel(band_l, 0.003)
    smooth(band_l)

    # Triangular Cutouts (simulated as 4 triangular prisms at bottom edge)
    tri_h = 0.03
    tri_w = 0.04
    band_r = HAFT_R_BOT * 1.2
    for i in range(4):
        ang = i * 90
        rad = math.radians(ang)
        x = band_r * math.cos(rad)
        y = band_r * math.sin(rad)
        z = band_l_z - 0.025/2 - tri_h/2
        # Prism profile in XY (triangle pointing -Y), Depth along Z? 
        # Helper prism extrudes along Z. We want triangle in XZ (vertical), depth in Y (radial).
        # Profile: (-w/2, 0), (0, -h), (w/2, 0) in XY. Rot X=-90 -> XZ. Depth=0.02 (Y).
        tri = prism(f"band_tri_{i}", [(-tri_w/2, 0), (0, -tri_h), (tri_w/2, 0)], 0.02, (x, y, z), (-90, 0, ang), mat=MAT_STEEL)
        smooth(tri)

    # ==========================================
    # 6. POMMEL (Bottom Cap)
    # ==========================================
    pommel = cone("pommel", HAFT_R_BOT * 1.5, HAFT_R_BOT * 0.8, 0.05, (0, 0, 0.025), (0,0,0), vertices=10, mat=MAT_STEEL)
    bevel(pommel, 0.003)
    smooth(pommel)