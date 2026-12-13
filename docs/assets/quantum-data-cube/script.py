def build():
    # Parameters
    frame_thickness = 0.02
    frame_width = 0.02
    half_size = 0.15
    inner_half = half_size - frame_width
    bar_long = 2 * half_size
    bar_short = 2 * inner_half
    center_offset = half_size - frame_thickness / 2

    frame_mat = "metal_frame"
    core_mat = "core_glass"
    frame_objects = []

    # +X Face
    x = center_offset
    frame_objects.append(box("frame_px_top", (frame_thickness, bar_long, frame_width), (x, 0, inner_half), mat=frame_mat))
    frame_objects.append(box("frame_px_bot", (frame_thickness, bar_long, frame_width), (x, 0, -inner_half), mat=frame_mat))
    frame_objects.append(box("frame_px_left", (frame_thickness, frame_width, bar_short), (x, -inner_half, 0), mat=frame_mat))
    frame_objects.append(box("frame_px_right", (frame_thickness, frame_width, bar_short), (x, inner_half, 0), mat=frame_mat))

    # -X Face
    x = -center_offset
    frame_objects.append(box("frame_nx_top", (frame_thickness, bar_long, frame_width), (x, 0, inner_half), mat=frame_mat))
    frame_objects.append(box("frame_nx_bot", (frame_thickness, bar_long, frame_width), (x, 0, -inner_half), mat=frame_mat))
    frame_objects.append(box("frame_nx_left", (frame_thickness, frame_width, bar_short), (x, -inner_half, 0), mat=frame_mat))
    frame_objects.append(box("frame_nx_right", (frame_thickness, frame_width, bar_short), (x, inner_half, 0), mat=frame_mat))

    # +Y Face
    y = center_offset
    frame_objects.append(box("frame_py_top", (bar_long, frame_thickness, frame_width), (0, y, inner_half), mat=frame_mat))
    frame_objects.append(box("frame_py_bot", (bar_long, frame_thickness, frame_width), (0, y, -inner_half), mat=frame_mat))
    frame_objects.append(box("frame_py_left", (frame_width, frame_thickness, bar_short), (-inner_half, y, 0), mat=frame_mat))
    frame_objects.append(box("frame_py_right", (frame_width, frame_thickness, bar_short), (inner_half, y, 0), mat=frame_mat))

    # -Y Face
    y = -center_offset
    frame_objects.append(box("frame_ny_top", (bar_long, frame_thickness, frame_width), (0, y, inner_half), mat=frame_mat))
    frame_objects.append(box("frame_ny_bot", (bar_long, frame_thickness, frame_width), (0, y, -inner_half), mat=frame_mat))
    frame_objects.append(box("frame_ny_left", (frame_width, frame_thickness, bar_short), (-inner_half, y, 0), mat=frame_mat))
    frame_objects.append(box("frame_ny_right", (frame_width, frame_thickness, bar_short), (inner_half, y, 0), mat=frame_mat))

    # +Z Face
    z = center_offset
    frame_objects.append(box("frame_pz_left", (bar_short, frame_width, frame_thickness), (0, -inner_half, z), mat=frame_mat))
    frame_objects.append(box("frame_pz_right", (bar_short, frame_width, frame_thickness), (0, inner_half, z), mat=frame_mat))
    frame_objects.append(box("frame_pz_front", (frame_width, bar_long, frame_thickness), (-inner_half, 0, z), mat=frame_mat))
    frame_objects.append(box("frame_pz_back", (frame_width, bar_long, frame_thickness), (inner_half, 0, z), mat=frame_mat))

    # -Z Face
    z = -center_offset
    frame_objects.append(box("frame_nz_left", (bar_short, frame_width, frame_thickness), (0, -inner_half, z), mat=frame_mat))
    frame_objects.append(box("frame_nz_right", (bar_short, frame_width, frame_thickness), (0, inner_half, z), mat=frame_mat))
    frame_objects.append(box("frame_nz_front", (frame_width, bar_long, frame_thickness), (-inner_half, 0, z), mat=frame_mat))
    frame_objects.append(box("frame_nz_back", (frame_width, bar_long, frame_thickness), (inner_half, 0, z), mat=frame_mat))

    # Core
    core = box("core", (0.15, 0.15, 0.15), (0, 0, 0), mat=core_mat)

    # Single-segment bevels keep the frame at about 1068 triangles total.
    for obj in frame_objects:
        bevel(obj, width=0.005, segments=1)
        smooth(obj, True)

    smooth(core, True)