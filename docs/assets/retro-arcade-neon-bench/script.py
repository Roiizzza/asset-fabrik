def build():
    # Dimensions matching size_m [1.2, 0.45, 0.45]
    W, D, H = 1.2, 0.45, 0.45
    SEAT_W = 1.10
    SEAT_D = 0.38
    SEAT_H = 0.04
    SEAT_Z = H - SEAT_H * 0.5          # 0.43 (seat center)

    LEG_H = SEAT_Z - SEAT_H * 0.5      # 0.41 (floor to seat bottom)
    LEG_W = 0.04
    LEG_Z = LEG_H * 0.5                # 0.205
    LEG_X = SEAT_W * 0.5 - LEG_W * 0.5 # 0.53
    LEG_Y = SEAT_D * 0.5 - LEG_W * 0.5 # 0.17

    NEON_R = 0.012
    NEON_Z = SEAT_Z - SEAT_H * 0.5 - NEON_R  # 0.398

    # --- Seat ---
    seat = box("seat", (SEAT_W, SEAT_D, SEAT_H), (0, 0, SEAT_Z), mat="seat")
    bevel(seat, 0.02, segments=2)
    smooth(seat, True)

    # --- Legs (4, angled outward) + bolt plates ---
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        lx = sx * LEG_X
        ly = sy * LEG_Y
        ang = 14.0
        leg = box(f"leg_{i}", (LEG_W, LEG_W, LEG_H),
                  (lx, ly, LEG_Z), (sy * ang, sx * ang, 0), mat="seat")
        bevel(leg, 0.01, segments=2)
        smooth(leg, True)
        bolt = box(f"bolt_{i}", (0.022, 0.022, 0.006),
                   (lx, ly, SEAT_Z - SEAT_H * 0.5 - 0.003), mat="seat")
        bevel(bolt, 0.003)
        smooth(bolt, True)

    # --- Crossbrace under seat (connects legs midway) ---
    brace = box("crossbrace", (SEAT_W - 0.25, 0.02, 0.02),
                (0, 0, LEG_Z), mat="seat")
    bevel(brace, 0.005)
    smooth(brace, True)

    # --- Neon tubes around seat perimeter ---
    neon_front = cylinder("neon_front", NEON_R, SEAT_W + 0.02,
                          (0, -SEAT_D * 0.5, NEON_Z), (0, 90, 0),
                          vertices=10, mat="neon_tubes")
    neon_back = cylinder("neon_back", NEON_R, SEAT_W + 0.02,
                         (0, SEAT_D * 0.5, NEON_Z), (0, 90, 0),
                         vertices=10, mat="neon_tubes")
    neon_left = cylinder("neon_left", NEON_R, SEAT_D + 0.02,
                         (-SEAT_W * 0.5, 0, NEON_Z), (90, 0, 0),
                         vertices=10, mat="neon_tubes")
    neon_right = cylinder("neon_right", NEON_R, SEAT_D + 0.02,
                          (SEAT_W * 0.5, 0, NEON_Z), (90, 0, 0),
                          vertices=10, mat="neon_tubes")

    for o in (neon_front, neon_back, neon_left, neon_right):
        smooth(o, True)