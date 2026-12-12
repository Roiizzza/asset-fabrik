def build():
    # Dimensions
    W, D, H = 2.5, 0.4, 3.0
    FT = 0.15          # Frame thickness
    FD = D             # Frame depth
    IW = W - 2 * FT    # Inner width
    IH = H - 2 * FT    # Inner height
    
    MAT_METAL = "painted_metal_panel"
    MAT_RUBBER = "rubber_seal"
    MAT_EMISSIVE = "emissive_strip"
    
    # Helpers
    def mbox(name, size, loc, rot=(0,0,0), mat=MAT_METAL):
        o = box(name, size, loc, rot, mat)
        smooth(o)
        bevel(o, 0.005, 2)
        return o
    
    def mcyl(name, r, d, loc, rot, mat=MAT_METAL, verts=12):
        o = cylinder(name, r, d, loc, rot, vertices=verts, mat=mat)
        smooth(o)
        return o
    
    # 1. Outer Frame (4 mitered boxes)
    v_size = (FT, FD, IH)
    h_size = (IW, FD, FT)
    vx = W/2 - FT/2
    vz = H/2 - FT/2
    
    mbox("frame_vert_l", v_size, (-vx, 0, 0))
    mbox("frame_vert_r", v_size, (vx, 0, 0))
    mbox("frame_horiz_t", h_size, (0, 0, vz))
    mbox("frame_horiz_b", h_size, (0, 0, -vz))
    
    # 2. Panel Subdivisions
    # 2 Horizontal dividers
    for i, z in enumerate([IH/3, -IH/3]):
        mbox(f"frame_div_h_{i}", h_size, (0, 0, z))
    # 1 Vertical divider
    mbox("frame_div_v", v_size, (0, 0, 0))
    
    # 3. Hydraulic Cylinders (4 corners, diagonal)
    hyd_r, hyd_d = 0.035, 0.6
    rod_r, rod_d = 0.015, 0.25
    corners = [(-vx, vz, "tl"), (vx, vz, "tr"), (-vx, -vz, "bl"), (vx, -vz, "br")]
    
    for x, z, tag in corners:
        dx, dz = -x, -z
        ang = math.degrees(math.atan2(dx, dz))
        ln = math.hypot(dx, dz)
        nx, nz = dx/ln, dz/ln
        cloc = (x + nx * hyd_d/2, 0, z + nz * hyd_d/2)
        rot = (0, ang, 0)
        mcyl(f"hyd_cyl_{tag}", hyd_r, hyd_d, cloc, rot, verts=10)
        rloc = (x + nx * (hyd_d/2 + rod_d/2), 0, z + nz * (hyd_d/2 + rod_d/2))
        mcyl(f"hyd_rod_{tag}", rod_r, rod_d, rloc, rot, verts=8)
    
    # 4. Rubber Seals (Inner perimeter)
    sr = 0.012
    # Straights
    mcyl("seal_top", sr, IW, (0, 0, IH/2), (0, 90, 0), MAT_RUBBER, verts=8)
    mcyl("seal_bot", sr, IW, (0, 0, -IH/2), (0, 90, 0), MAT_RUBBER, verts=8)
    mcyl("seal_left", sr, IH, (-IW/2, 0, 0), (0, 0, 0), MAT_RUBBER, verts=8)
    mcyl("seal_right", sr, IH, (IW/2, 0, 0), (0, 0, 0), MAT_RUBBER, verts=8)
    # Corner Toruses
    for i, (x, z) in enumerate([(-IW/2, IH/2), (IW/2, IH/2), (-IW/2, -IH/2), (IW/2, -IH/2)]):
        o = torus(f"seal_cnr_{i}", 0.1, sr, (x, 0, z), (90, 0, 0), major_seg=12, minor_seg=6, mat=MAT_RUBBER)
        smooth(o)
    
    # 5. Details: Bolts & Lights
    br, bd = 0.01, 0.02
    fy = FD/2 + 0.001  # Front face offset
    
    # Bolts on verticals
    for side, x in [("l", -vx), ("r", vx)]:
        for j, z in enumerate([IH/2 - 0.2, 0, -IH/2 + 0.2]):
            mcyl(f"bolt_v_{side}_{j}", br, bd, (x, fy, z), (0, 90, 0), verts=8)
    # Bolts on horizontals
    for side, z in [("t", vz), ("b", -vz)]:
        for j, x in enumerate([-IW/2 + 0.3, 0, IW/2 - 0.3]):
            mcyl(f"bolt_h_{side}_{j}", br, bd, (x, fy, z), (0, 90, 0), verts=8)
    # Bolts on dividers
    for i, z in enumerate([IH/3, -IH/3]):
        for j, x in enumerate([-IW/2 + 0.3, IW/2 - 0.3]):
            mcyl(f"bolt_dh_{i}_{j}", br, bd, (x, fy, z), (0, 90, 0), verts=8)
    for j, z in enumerate([IH/2 - 0.2, 0, -IH/2 + 0.2]):
        mcyl(f"bolt_dv_{j}", br, bd, (0, fy, z), (0, 90, 0), verts=8)
    
    # Status Lights (Emissive)
    ls = (0.06, 0.02, 0.04)
    for side, x in [("l", -vx), ("r", vx)]:
        for z, tag in [(vz - 0.2, "t"), (-vz + 0.2, "b")]:
            o = box(f"light_v_{side}_{tag}", ls, (x, fy, z), mat=MAT_EMISSIVE)
            smooth(o)
    for i, z in enumerate([IH/3, -IH/3]):
        for x, tag in [(-IW/2 + 0.2, "l"), (IW/2 - 0.2, "r")]:
            o = box(f"light_dh_{i}_{tag}", ls, (x, fy, z), mat=MAT_EMISSIVE)
            smooth(o)
    o = box("light_dv_mid", ls, (0, fy, 0), mat=MAT_EMISSIVE)
    smooth(o)