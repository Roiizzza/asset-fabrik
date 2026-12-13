def build():
    # Central pivot cylinder (along Y axis)
    pivot = cylinder("pivot", 0.02, 0.1, (0, 0, 0), (90, 0, 0), vertices=8, mat="iron")
    smooth(pivot)
    bevel(pivot, 0.002)

    # Jaw dimensions
    jaw_w, jaw_d, jaw_h = 0.25, 0.05, 0.3
    jaw_z = -0.15  # Center of jaw box (extends from -0.3 to 0.0)
    
    # Left Jaw (tips inward: Rot Y -15)
    left_jaw = box("jaw_left", (jaw_w, jaw_d, jaw_h), (-jaw_w/2, 0, jaw_z), (0, -15, 0), mat="iron")
    smooth(left_jaw)
    bevel(left_jaw, 0.003)

    # Right Jaw (tips inward: Rot Y +15)
    right_jaw = box("jaw_right", (jaw_w, jaw_d, jaw_h), (jaw_w/2, 0, jaw_z), (0, 15, 0), mat="iron")
    smooth(right_jaw)
    bevel(right_jaw, 0.003)

    # Handle dimensions
    h_w, h_d, h_h = 0.05, 0.05, 0.2
    handle_z = 0.1  # Center of handle box (extends from 0.0 to 0.2)

    # Left Handle (flares outward: Rot Y +15)
    left_handle = box("handle_left", (h_w, h_d, h_h), (-h_w/2, 0, handle_z), (0, 15, 0), mat="iron")
    smooth(left_handle)
    bevel(left_handle, 0.003)

    # Right Handle (flares outward: Rot Y -15)
    right_handle = box("handle_right", (h_w, h_d, h_h), (h_w/2, 0, handle_z), (0, -15, 0), mat="iron")
    smooth(right_handle)
    bevel(right_handle, 0.003)

    # Leather wraps (0.03m thick -> +0.06 on width/depth)
    wrap_w, wrap_d = h_w + 0.06, h_d + 0.06
    left_wrap = box("wrap_left", (wrap_w, wrap_d, h_h), (-h_w/2, 0, handle_z), (0, 15, 0), mat="leather")
    smooth(left_wrap)
    right_wrap = box("wrap_right", (wrap_w, wrap_d, h_h), (h_w/2, 0, handle_z), (0, -15, 0), mat="leather")
    smooth(right_wrap)

    # Rivets at joint corners (4 total, along Y axis)
    rivet_r, rivet_len = 0.01, 0.06
    rivet_positions = [
        (-0.025, -jaw_d/2, 0), (-0.025, jaw_d/2, 0),  # Left side top/bottom
        (0.025, -jaw_d/2, 0),  (0.025, jaw_d/2, 0),   # Right side top/bottom
    ]
    for i, loc in enumerate(rivet_positions):
        rivet = cylinder(f"rivet_{i}", rivet_r, rivet_len, loc, (90, 0, 0), vertices=8, mat="iron")
        smooth(rivet)