import math

def build():
    # 1. Rollenkern (Reiskörper, Radius 0.02m, Länge 0.12m) - Hauptvolumen
    core_obj = cylinder(
        "roll_core",
        radius=0.02,
        depth=0.12,
        loc=(0.0, 0.0, 0.0),
        rot=(0, 90, 0),
        vertices=16,
        mat="rice"
    )

    # 2. Innerer Reiskern (Radius 0.015m, leicht kürzer gegen Z-Fighting an den Enden)
    inner_rice_obj = cylinder(
        "inner_rice",
        radius=0.015,
        depth=0.11,
        loc=(0.0, 0.0, 0.0),
        rot=(0, 90, 0),
        vertices=12,
        mat="rice"
    )

    # 3. Nori-Blatt als dünner Torus (Major 0.02m, Tube 0.003m) um den Kern
    nori_obj = torus(
        "nori_sheet",
        0.02,
        0.003,
        major_segments=24,
        minor_segments=8,
        loc=(0.0, 0.0, 0.0),
        rot=(0, 90, 0),
        mat="nori"
    )

    # 4. Fisch-Scheibe: Gebogene Box (0.12x0.03x0.01m) per Mesh manuell gebogen
    # Liegt auf dem Nori (Radius 0.023m) auf, folgt der Zylinderkrümmung in Y-Richtung
    L, W, H = 0.12, 0.03, 0.01
    R_nori = 0.023
    seg_x, seg_y, seg_z = 4, 8, 1

    verts = []
    faces = []

    # Generate vertices: x along roll, y across width, z height
    for ix in range(seg_x + 1):
        x = -L / 2 + ix * L / seg_x
        for iy in range(seg_y + 1):
            y = -W / 2 + iy * W / seg_y
            z_surface = math.sqrt(max(0.0, R_nori * R_nori - y * y)) - R_nori
            for iz in range(seg_z + 1):
                z = iz * H / seg_z
                verts.append((x, y, z_surface + z))

    def v_idx(ix, iy, iz):
        return (ix * (seg_y + 1) + iy) * (seg_z + 1) + iz

    # Generate faces (quads split into 2 tris)
    for ix in range(seg_x):
        for iy in range(seg_y):
            for iz in range(seg_z):
                v000 = v_idx(ix, iy, iz)
                v100 = v_idx(ix + 1, iy, iz)
                v110 = v_idx(ix + 1, iy + 1, iz)
                v010 = v_idx(ix, iy + 1, iz)
                v001 = v_idx(ix, iy, iz + 1)
                v101 = v_idx(ix + 1, iy, iz + 1)
                v111 = v_idx(ix + 1, iy + 1, iz + 1)
                v011 = v_idx(ix, iy + 1, iz + 1)

                # Bottom face
                if iz == 0:
                    faces.append((v000, v010, v110))
                    faces.append((v110, v100, v000))
                # Top face
                if iz == seg_z - 1:
                    faces.append((v001, v101, v111))
                    faces.append((v111, v011, v001))
                # -X side
                if ix == 0:
                    faces.append((v000, v001, v011))
                    faces.append((v011, v010, v000))
                # +X side
                if ix == seg_x - 1:
                    faces.append((v100, v110, v111))
                    faces.append((v111, v101, v100))
                # -Y side
                if iy == 0:
                    faces.append((v000, v100, v101))
                    faces.append((v101, v001, v000))
                # +Y side
                if iy == seg_y - 1:
                    faces.append((v010, v011, v111))
                    faces.append((v111, v110, v010))

    fish_obj = mesh(
        "fish_slice",
        verts,
        faces,
        mat="fish",
        loc=(0.0, 0.0, 0.023),
        rot=(0, 0, 0)
    )

    # Smooth shading for cartoon look
    smooth(core_obj)
    smooth(inner_rice_obj)
    smooth(nori_obj)
    smooth(fish_obj)

    # Subtle bevel on fish for chunky feel
    bevel(fish_obj, width=0.001, segments=2)