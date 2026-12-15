import math
import random

def build():
    rng = random.Random(1)
    
    mat_stalk = "bamboo_green"
    mat_node = "bamboo_node_brown"
    mat_leaf = "bamboo_green"
    
    # --- Stalk Parameters ---
    num_stalks = 14
    base_radius = 0.10
    top_radius = 0.04
    base_height = 2.5
    height_variation = 0.2  # ca. 0.4 m Differenz zwischen kurzestem und langstem Stiel
    node_spacing = 0.3
    node_thickness = 0.015
    node_bulge_factor = 1.25
    
    # Generate positions in an oval footprint (dens, ohne Grundplatte)
    positions = []
    for _ in range(num_stalks):
        angle = rng.uniform(0, 2 * math.pi)
        r_x = rng.uniform(0.08, 0.5)
        r_y = rng.uniform(0.08, 0.5)
        x = r_x * math.cos(angle)
        y = r_y * math.sin(angle)
        positions.append((x, y))
    
    for i, (x, y) in enumerate(positions):
        height = base_height + rng.uniform(-height_variation, height_variation)
        stalk_center_z = height / 2.0
        
        # --- Stalk (Tapered Cone) ---
        stalk = cone(f"stalk_{i}", base_radius, top_radius, height,
                     (x, y, stalk_center_z), (0, 0, 0), vertices=8, mat=mat_stalk)
        smooth(stalk, True)
        
        # --- Nodes (Ringe) ---
        num_nodes = int(height / node_spacing)
        for n in range(1, num_nodes + 1):
            node_z = n * node_spacing
            # Nur bis unter den Blattbuschbereich
            if node_z > height - 0.35:
                continue
            
            t = node_z / height
            current_radius = base_radius + (top_radius - base_radius) * t
            node_radius = current_radius * node_bulge_factor
            
            node = cylinder(f"stalk_{i}_node_{n}", node_radius, node_thickness,
                            (x, y, node_z), (0, 0, 0), vertices=6, mat=mat_node)
            smooth(node, True)
        
        # --- Leaf Bundle at Top ---
        tip_z = height
        num_leaves = rng.randint(6, 8)
        for l in range(num_leaves):
            leaf_len = rng.uniform(0.4, 0.7)
            leaf_base_r = rng.uniform(0.02, 0.04)
            
            theta = math.radians(rng.uniform(20, 60))
            phi = math.radians(rng.uniform(0, 360))
            
            dx = math.sin(theta) * math.cos(phi)
            dy = math.sin(theta) * math.sin(phi)
            dz = math.cos(theta)
            
            leaf_cx = x + dx * (leaf_len / 2.0)
            leaf_cy = y + dy * (leaf_len / 2.0)
            leaf_cz = tip_z + dz * (leaf_len / 2.0)
            
            rot_y = -math.degrees(theta)
            rot_z = math.degrees(phi)
            
            leaf = cone(f"stalk_{i}_leaf_{l}", leaf_base_r, 0.0, leaf_len,
                        (leaf_cx, leaf_cy, leaf_cz), (0, rot_y, rot_z), vertices=6, mat=mat_leaf)
            smooth(leaf, True)