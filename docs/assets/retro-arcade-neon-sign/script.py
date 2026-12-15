import math
import random

def build():
    rng = random.Random(1)
    
    # --- Dimensions ---
    W, D, H = 2.0, 0.1, 1.0          # Target size_m (Width, Depth, Height)
    BRICK_D = D                      # Brick backing depth = asset depth (0.1m)
    FRAME_PROF = 0.05                # Frame profile thickness (square tube size)
    NEON_R = 0.025                   # Neon tube radius (diameter 0.05m)
    LETTER_H = 0.6                   # Letter height
    LETTER_W = 0.38                  # Letter width
    GAP = 0.04                       # Gap between letters
    BRACKET_R = 0.025                # Mounting bracket radius
    BRACKET_D = 0.06                 # Mounting bracket depth
    RIVET_R = 0.008                  # Rivet radius
    RIVET_LEN = 0.03                 # Rivet length
    MORTAR = 0.005                   # Mortar joint width
    
    # Materials
    MAT_FRAME = "metal_frame"
    MAT_BRICK = "brick_backing"
    MAT_NEON = "neon_tube"
    
    # --- Z Layout (Centered at 0) ---
    z_top = H / 2.0
    z_bot = -H / 2.0
    z_mid = 0.0
    
    # --- X Layout for Letters (Centered, Total ~1.6m) ---
    total_text_w = 4 * LETTER_W + 3 * GAP
    start_x = -total_text_w / 2.0 + LETTER_W / 2.0
    letter_cx = [start_x + i * (LETTER_W + GAP) for i in range(4)]  # P, L, A, Y
    
    # Neon Y position: Front face of backing (Y=D/2=0.05) + Neon Radius
    NEON_Y = D / 2.0 + NEON_R
    
    # Frame Y positions (Front/Back face centers)
    FRAME_Y_F = D / 2.0   # +0.05
    FRAME_Y_B = -D / 2.0  # -0.05
    
    # Frame Outer Dimensions
    FW = W + 2 * FRAME_PROF  # 2.1
    FH = H + 2 * FRAME_PROF  # 1.1
    FD = D                   # 0.1
    
    # --- Helper: Create tube between two points ---
    def make_tube(name, p1, p2, radius, mat, verts=8):
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        if length < 1e-4:
            return None
        mx, my, mz = (x1 + x2) / 2.0, (y1 + y2) / 2.0, (z1 + z2) / 2.0
        theta = math.acos(max(-1.0, min(1.0, dz / length)))
        phi = math.atan2(dy, dx)
        rot = (0.0, math.degrees(theta), math.degrees(phi))
        obj = cylinder(name, radius, length, (mx, my, mz), rot, vertices=verts, mat=mat)
        smooth(obj)
        return obj
    
    # ==========================================
    # 1. Brick Backing (Grid of Boxes)
    # ==========================================
    # Brick sizing: ~20 cols x 10 rows
    n_cols = 20
    n_rows = 10
    brick_w = (W - (n_cols + 1) * MORTAR) / n_cols
    brick_h = (H - (n_rows + 1) * MORTAR) / n_rows
    
    start_x_brick = -W/2.0 + MORTAR + brick_w/2.0
    start_z_brick = -H/2.0 + MORTAR + brick_h/2.0
    
    for r in range(n_rows):
        z = start_z_brick + r * (brick_h + MORTAR)
        # Stagger bricks every row (half offset)
        x_off = (brick_w + MORTAR) / 2.0 if r % 2 == 1 else 0.0
        for c in range(n_cols):
            x = start_x_brick + c * (brick_w + MORTAR) + x_off
            # Clip to backing bounds
            if x - brick_w/2.0 < -W/2.0 or x + brick_w/2.0 > W/2.0:
                continue
            box(f"brick_{r}_{c}", (brick_w, BRICK_D, brick_h), (x, 0.0, z), mat=MAT_BRICK)
    
    # ==========================================
    # 2. Metal Frame (Rectangular Tube Profile)
    # ==========================================
    # Front Face Bars (Y = +0.05)
    box("frame_ft", (FW, FRAME_PROF, FRAME_PROF), (0.0, FRAME_Y_F, FH/2.0 - FRAME_PROF/2.0), mat=MAT_FRAME)  # Top
    box("frame_fb", (FW, FRAME_PROF, FRAME_PROF), (0.0, FRAME_Y_F, -FH/2.0 + FRAME_PROF/2.0), mat=MAT_FRAME) # Bottom
    box("frame_fl", (FRAME_PROF, FRAME_PROF, FH), (-FW/2.0 + FRAME_PROF/2.0, FRAME_Y_F, 0.0), mat=MAT_FRAME)  # Left
    box("frame_fr", (FRAME_PROF, FRAME_PROF, FH), (FW/2.0 - FRAME_PROF/2.0, FRAME_Y_F, 0.0), mat=MAT_FRAME)   # Right
    
    # Back Face Bars (Y = -0.05)
    box("frame_bt", (FW, FRAME_PROF, FRAME_PROF), (0.0, FRAME_Y_B, FH/2.0 - FRAME_PROF/2.0), mat=MAT_FRAME)
    box("frame_bb", (FW, FRAME_PROF, FRAME_PROF), (0.0, FRAME_Y_B, -FH/2.0 + FRAME_PROF/2.0), mat=MAT_FRAME)
    box("frame_bl", (FRAME_PROF, FRAME_PROF, FH), (-FW/2.0 + FRAME_PROF/2.0, FRAME_Y_B, 0.0), mat=MAT_FRAME)
    box("frame_br", (FRAME_PROF, FRAME_PROF, FH), (FW/2.0 - FRAME_PROF/2.0, FRAME_Y_B, 0.0), mat=MAT_FRAME)
    
    # Corner Posts (Connecting Front/Back along Y, at 4 corners)
    # Size: (FRAME_PROF, FD, FRAME_PROF) centered at Y=0
    corner_x = [-FW/2.0 + FRAME_PROF/2.0, FW/2.0 - FRAME_PROF/2.0]
    corner_z = [FH/2.0 - FRAME_PROF/2.0, -FH/2.0 + FRAME_PROF/2.0]
    for i, cx in enumerate(corner_x):
        for j, cz in enumerate(corner_z):
            name = f"frame_cp_{i}_{j}"
            box(name, (FRAME_PROF, FD, FRAME_PROF), (cx, 0.0, cz), mat=MAT_FRAME)
    
    # Bevel frame parts
    for obj in bpy.data.objects:
        if obj.name.startswith("frame_"):
            bevel(obj, 0.005, segments=2)
    
    # ==========================================
    # 3. Mounting Brackets (4 Corners, Back Side)
    # ==========================================
    # At frame back corners, sticking out back (-Y)
    bracket_z = [z_top - FRAME_PROF, z_bot + FRAME_PROF]
    bracket_x = [-W/2.0, W/2.0] # Aligned with backing width
    for i, bx in enumerate(bracket_x):
        for j, bz in enumerate(bracket_z):
            by = FRAME_Y_B - BRACKET_D/2.0 # Behind back frame face
            obj = cylinder(f"bracket_{i}_{j}", BRACKET_R, BRACKET_D, (bx, by, bz), 
                           rot=(90.0, 0.0, 0.0), vertices=8, mat=MAT_FRAME)
            bevel(obj, 0.003, segments=1)
            smooth(obj)
    
    # ==========================================
    # 4. Fasteners (Rivets) - Front Face Perimeter ~0.2m spacing
    # ==========================================
    rivet_positions = []
    # Top Bar (X from -FW/2 to FW/2, Z = FH/2 - FRAME_PROF/2)
    z_t = FH/2.0 - FRAME_PROF/2.0
    n_top = int(FW / 0.2)
    for k in range(n_top + 1):
        x = -FW/2.0 + k * FW / n_top
        rivet_positions.append((x, FRAME_Y_F, z_t))
    # Bottom Bar
    z_b = -FH/2.0 + FRAME_PROF/2.0
    n_bot = int(FW / 0.2)
    for k in range(n_bot + 1):
        x = -FW/2.0 + k * FW / n_bot
        rivet_positions.append((x, FRAME_Y_F, z_b))
    # Left Bar (Z from -FH/2 to FH/2, X = -FW/2 + FRAME_PROF/2)
    x_l = -FW/2.0 + FRAME_PROF/2.0
    n_left = int(FH / 0.2)
    for k in range(1, n_left): # Skip corners (already done)
        z = -FH/2.0 + k * FH / n_left
        rivet_positions.append((x_l, FRAME_Y_F, z))
    # Right Bar
    x_r = FW/2.0 - FRAME_PROF/2.0
    n_right = int(FH / 0.2)
    for k in range(1, n_right):
        z = -FH/2.0 + k * FH / n_right
        rivet_positions.append((x_r, FRAME_Y_F, z))
        
    for idx, (rx, ry, rz) in enumerate(rivet_positions):
        # Cylinder along Y (normal to front face). Rot X 90 -> +Y direction.
        # Center at frame face center (ry). Length RIVET_LEN.
        obj = cylinder(f"rivet_{idx}", RIVET_R, RIVET_LEN, (rx, ry, rz), 
                       rot=(90.0, 0.0, 0.0), vertices=6, mat=MAT_FRAME)
        smooth(obj)
    
    # ==========================================
    # 5. Neon Letters (P, L, A, Y)
    # ==========================================
    hh = LETTER_H / 2.0
    hw = LETTER_W / 2.0
    
    def build_letter(name_prefix, cx, segments_rel):
        for idx, (p1_rel, p2_rel) in enumerate(segments_rel):
            x1, z1 = p1_rel
            x2, z2 = p2_rel
            p1 = (cx + x1, NEON_Y, z1)
            p2 = (cx + x2, NEON_Y, z2)
            make_tube(f"{name_prefix}_{idx}", p1, p2, NEON_R, MAT_NEON, verts=8)
    
    # P: Stem, Top, Right Upper, Middle
    seg_P = [
        ((-hw, -hh), (-hw, +hh)),          # Stem
        ((-hw, +hh), (+hw, +hh)),          # Top
        ((+hw, +hh), (+hw, 0.0)),          # Right Upper
        ((-hw, 0.0), (+hw, 0.0)),          # Middle
    ]
    build_letter("P", letter_cx[0], seg_P)
    
    # L: Stem, Bottom
    seg_L = [
        ((-hw, -hh), (-hw, +hh)),          # Stem
        ((-hw, -hh), (+hw, -hh)),          # Bottom
    ]
    build_letter("L", letter_cx[1], seg_L)
    
    # A: Left Vert, Top, Right Vert, Middle (Block Style)
    seg_A = [
        ((-hw, -hh), (-hw, +hh)),          # Left Vertical
        ((-hw, +hh), (+hw, +hh)),          # Top
        ((+hw, +hh), (+hw, -hh)),          # Right Vertical
        ((-hw * 0.3, 0.0), (+hw * 0.3, 0.0)), # Middle Bar
    ]
    build_letter("A", letter_cx[2], seg_A)
    
    # Y: Left Upper Diag, Right Upper Diag, Stem Lower
    seg_Y = [
        ((-hw, +hh), (0.0, 0.0)),          # Left V
        ((+hw, +hh), (0.0, 0.0)),          # Right V
        ((0.0, 0.0), (0.0, -hh)),          # Stem
    ]
    build_letter("Y", letter_cx[3], seg_Y)