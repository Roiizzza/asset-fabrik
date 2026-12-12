def build():
    import math
    
    # Target dimensions
    W, D, H = 0.4, 0.2, 0.35
    plate_t = 0.03
    bag_h = H - 2 * plate_t
    bag_bot_z = plate_t
    bag_top_z = H - plate_t
    
    MAT_WOOD = "wood_plates"
    MAT_LEATHER = "leather_bag"
    MAT_METAL = "metal_nozzle"
    
    # Bottom Plate (Pivot center at 0,0,0 -> box center at plate_t/2)
    bottom = box("bottom_plate", (W, D, plate_t), (0, 0, plate_t/2), mat=MAT_WOOD)
    bevel(bottom, width=0.015, segments=3)
    smooth(bottom)
    
    # Top Plate
    top = box("top_plate", (W, D, plate_t), (0, 0, H - plate_t/2), mat=MAT_WOOD)
    bevel(top, width=0.015, segments=3)
    smooth(top)
    
    # Nozzle: Cone frustum at center of bottom plate front face (-Y)
    # Base at y=-D/2, tip at y=-D/2-0.08. Center y = -D/2 - 0.04 = -0.14
    nz_loc = (0, -0.14, plate_t/2)
    nz_rot = (90, 0, 0)  # Point along -Y
    nozzle = cone("nozzle", 0.03, 0.01, 0.08, nz_loc, nz_rot, vertices=10, mat=MAT_METAL)
    smooth(nozzle)
    
    # Rivets: 8 per plate (4 corners + 4 edge mids)
    rivet_r = 0.007
    rivet_h = 0.012
    positions = [
        ( W/2,  D/2), (-W/2,  D/2), ( W/2, -D/2), (-W/2, -D/2),  # Corners
        ( 0,    D/2), ( 0,   -D/2), ( W/2,   0), (-W/2,    0)    # Mid edges
    ]
    for i, (x, y) in enumerate(positions):
        # Bottom plate rivets (heads on top surface)
        cylinder(f"rivet_b_{i}", rivet_r, rivet_h, (x, y, plate_t + rivet_h/2), (0, 0, 0), vertices=6, mat=MAT_METAL)
        # Top plate rivets (heads on bottom surface)
        cylinder(f"rivet_t_{i}", rivet_r, rivet_h, (x, y, H - plate_t - rivet_h/2), (0, 0, 0), vertices=6, mat=MAT_METAL)
    
    # Leather Bag (Accordion Bellows) - Custom Mesh
    segs = 8
    rings = 8
    bx, by = W * 0.45, D * 0.45  # Inset from plates
    
    verts = []
    faces = []
    
    for r in range(rings):
        z = bag_bot_z + (bag_h * r / (rings - 1))
        # Accordion scaling: 1.0 at ends, alternating 0.6 / 1.0 inside
        if r == 0 or r == rings - 1:
            scale = 1.0
        else:
            scale = 0.6 if r % 2 == 1 else 1.0
        
        for s in range(segs):
            ang = (s / segs) * 2 * math.pi
            vx = bx * scale * math.cos(ang)
            vy = by * scale * math.sin(ang)
            verts.append((vx, vy, z))
    
    for r in range(rings - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            a = r * segs + s
            b = r * segs + sn
            c = (r + 1) * segs + sn
            d = (r + 1) * segs + s
            faces.append((a, b, c))
            faces.append((a, c, d))
    
    bag = mesh("leather_bag", verts, faces, (0, 0, 0), (0, 0, 0), mat=MAT_LEATHER)
    smooth(bag, True)