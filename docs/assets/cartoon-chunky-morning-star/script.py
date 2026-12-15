def build():
    import math
    import random
    rng = random.Random(1)

    # --- Helper Math ---
    def cross(a, b):
        return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])

    def dot(a, b):
        return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]

    def norm(v):
        return math.sqrt(dot(v, v))

    def normalize(v):
        l = norm(v)
        if l == 0: return (0.0, 0.0, 0.0)
        return (v[0]/l, v[1]/l, v[2]/l)

    def dir_to_euler_xyz(d):
        """Returns Euler angles (degrees) for 'XYZ' order to align local Z to vector d (normalized), local Y to world Y."""
        forward = d
        up_ref = (0.0, 1.0, 0.0)
        
        right = cross(up_ref, forward)
        r_len = norm(right)
        
        if r_len < 1e-6:
            if forward[1] > 0:
                return (-90.0, 0.0, 0.0)
            else:
                return (90.0, 0.0, 0.0)
        
        right = (right[0]/r_len, right[1]/r_len, right[2]/r_len)
        up = cross(forward, right)
        
        rx, ry, rz = right
        ux, uy, uz = up
        fx, fy, fz = forward
        
        sy = rz
        sy = max(-1.0, min(1.0, sy))
        y = math.asin(sy)
        cy = math.cos(y)
        
        if abs(cy) > 1e-6:
            x = math.atan2(-uz, fz)
            z = math.atan2(-ry, rx)
        else:
            x = 0.0
            z = math.atan2(ux, uy)
            
        return (math.degrees(x), math.degrees(y), math.degrees(z))

    # --- Dimensions (Total Height 0.8m) ---
    total_h = 0.8
    sphere_r = 0.12
    sphere_cz = total_h - sphere_r  # 0.68 (Center of sphere)
    sphere_bot_z = sphere_cz - sphere_r  # 0.56 (Bottom of sphere / Top of shaft)

    # Lower parts
    pommel_h = 0.02
    pommel_cz = pommel_h / 2.0  # 0.01
    pommel_r = 0.050

    grip_h = 0.15
    grip_bot_z = pommel_h  # 0.02
    grip_top_z = grip_bot_z + grip_h  # 0.17
    grip_cz = (grip_bot_z + grip_top_z) / 2.0  # 0.095
    grip_r = 0.045  # Thicker than shaft bottom

    seam_z = grip_top_z  # 0.17
    seam_torus_major = grip_r + 0.002
    seam_torus_minor = 0.003

    # Shaft (Conical: thick at bottom, thin at top)
    shaft_bot_z = seam_z  # 0.17
    shaft_top_z = sphere_bot_z  # 0.56
    shaft_len = shaft_top_z - shaft_bot_z  # 0.39
    shaft_cz = (shaft_top_z + shaft_bot_z) / 2.0  # 0.365
    shaft_r_top = 0.025  # At sphere junction
    shaft_r_bot = 0.035  # At seam junction (thinner than grip)

    # Top Leather Band (at sphere-shaft transition)
    band_h = 0.04
    band_cz = shaft_top_z  # 0.56 (Centered on junction)
    band_r = shaft_r_top + 0.006  # 0.031
    band_torus_major = band_r + 0.002
    band_torus_minor = 0.004
    rivet_r = 0.0035
    num_rivets = 8

    # Spikes
    spike_len = 0.08
    spike_base_r = 0.02

    # --- Materials ---
    MAT_WOOD = "wood_shaft"
    MAT_METAL = "metal_spikes"
    MAT_LEATHER = "leather_grip"

    # --- 1. Lower Wooden Grip (Dark Brown Wood) ---
    # Separate thicker cylindrical part at bottom
    lower_grip = cylinder("lower_grip", grip_r, grip_h, (0, 0, grip_cz), (0, 0, 0),
                          vertices=16, mat=MAT_WOOD)
    smooth(lower_grip, True)
    bevel(lower_grip, 0.003, 2)

    # --- 2. Seam / Binding between Grip and Shaft ---
    seam_tor = torus("seam_tor", seam_torus_major, seam_torus_minor,
                     (0, 0, seam_z), (0, 0, 0), major_seg=24, minor_seg=8, mat=MAT_LEATHER)
    smooth(seam_tor, True)

    # --- 3. Metal Cap (Pommel) at very bottom ---
    pommel = cylinder("pommel", pommel_r, pommel_h, (0, 0, pommel_cz), (0, 0, 0),
                      vertices=16, mat=MAT_METAL)
    smooth(pommel, True)
    bevel(pommel, 0.003, 2)

    # --- 4. Wooden Shaft (Conical) ---
    # cone(name, r_bottom, r_top, height, center, rotation, vertices, mat)
    # Bottom is at seam_z (radius shaft_r_bot), Top is at sphere_bot_z (radius shaft_r_top)
    shaft = cone("shaft", shaft_r_bot, shaft_r_top, shaft_len,
                 (0, 0, shaft_cz), (0, 0, 0), vertices=16, mat=MAT_WOOD)
    smooth(shaft, True)
    bevel(shaft, 0.005, 2)

    # --- 5. Head Sphere ---
    head = sphere("head", sphere_r, (0, 0, sphere_cz), (0, 0, 0),
                  segments=16, rings=10, mat=MAT_METAL)
    smooth(head, True)
    bevel(head, 0.005, 2)

    # --- 6. Spikes (12 cones on icosphere vertices) ---
    phi = (1 + math.sqrt(5)) / 2
    ico_verts = [
        (0, 1, phi), (0, -1, phi), (0, 1, -phi), (0, -1, -phi),
        (1, phi, 0), (-1, phi, 0), (1, -phi, 0), (-1, -phi, 0),
        (phi, 0, 1), (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1)
    ]
    dirs = []
    for v in ico_verts:
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        dirs.append((v[0]/l, v[1]/l, v[2]/l))

    for i, d in enumerate(dirs):
        cx = d[0] * (sphere_r + spike_len / 2.0)
        cy = d[1] * (sphere_r + spike_len / 2.0)
        cz = sphere_cz + d[2] * (sphere_r + spike_len / 2.0)
        
        rot_deg = dir_to_euler_xyz(d)
        
        spike = cone(f"spike_{i}", spike_base_r, 0.0, spike_len,
                     (cx, cy, cz), rot_deg, vertices=8, mat=MAT_METAL)
        smooth(spike, True)
        bevel(spike, 0.002, 1)

    # --- 7. Top Leather Band (at Sphere-Shaft Junction) ---
    band_cyl = cylinder("band_cyl", band_r, band_h, (0, 0, band_cz), (0, 0, 0),
                        vertices=16, mat=MAT_LEATHER)
    smooth(band_cyl, True)
    bevel(band_cyl, 0.003, 2)

    band_tor = torus("band_tor", band_torus_major, band_torus_minor,
                     (0, 0, band_cz), (0, 0, 0), major_seg=24, minor_seg=8, mat=MAT_LEATHER)
    smooth(band_tor, True)

    # Rivets on top band
    for i in range(num_rivets):
        a = math.radians(i * 360.0 / num_rivets)
        rx = band_torus_major * math.cos(a)
        ry = band_torus_major * math.sin(a)
        riv = sphere(f"rivet_top_{i}", rivet_r, (rx, ry, band_cz), (0, 0, 0),
                     segments=8, rings=5, mat=MAT_METAL)
        smooth(riv, True)