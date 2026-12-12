"""Laeuft IN Blender (blender -b --python blender_build.py -- ...) oder mit dem bpy-Modul.

Fuehrt das vom Modell geschriebene Skript aus, fuegt alles zu einem Mesh zusammen,
normalisiert Groesse/Ursprung, erzeugt UVs, rendert eine Vorschau und exportiert GLB + FBX.
Schreibt result.json mit Statistiken oder dem Fehler.
"""
import argparse
import json
import math
import os
import random
import sys
import traceback

import bpy  # muss vor bmesh importiert werden (bpy-Modul)
import bmesh
from mathutils import Matrix, Vector

class ScriptProblem(Exception):
    """Fehler, den das Modell durch Aendern seines Skripts beheben kann."""


# ------------------------------------------------------------------ Args ---

def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default=None)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--texdir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview-size", type=int, default=512)
    ap.add_argument("--import-glb", default=None, help="TRELLIS-Modell importieren statt Skript auszufuehren")
    ap.add_argument("--target-tris", type=int, default=10000)
    ap.add_argument("--texture-max", type=int, default=1024)
    return ap.parse_args(argv)


# ------------------------------------------------------------- Materialien --

def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def make_materials(spec, texdir):
    mats = {}
    for m in spec["materials"]:
        mat = bpy.data.materials.new(m["name"])
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(m["color"])
        bsdf.inputs["Roughness"].default_value = m["roughness"]
        bsdf.inputs["Metallic"].default_value = m["metallic"]
        tex = os.path.join(texdir, f"tex_{m['name']}.png")
        if os.path.exists(tex):
            img = bpy.data.images.load(tex)
            img.pack()
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = img
            mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        mats[m["name"]] = mat
    return mats


# ------------------------------------------------------ Hilfsfunktionen ----

class Ctx:
    mats = {}
    first_mat = None


def _rad(rot):
    return tuple(math.radians(a) for a in rot)


def _place(obj, name, loc, rot, mat):
    obj.name = name
    obj.location = loc
    obj.rotation_euler = _rad(rot)
    if mat:
        assign(obj, mat)
    return obj


def assign(obj, mat, **_ignored):
    m = Ctx.mats.get(mat) or Ctx.mats.get(str(mat).lower().replace(" ", "_")) or Ctx.first_mat
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


def box(name, size=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), mat=None, **_ignored):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.data.transform(Matrix.Diagonal((*size, 1.0)))
    return _place(o, name, loc, rot, mat)


def cone(name, radius1, radius2, depth, loc=(0, 0, 0), rot=(0, 0, 0), vertices=12, mat=None, **_ignored):
    bpy.ops.mesh.primitive_cone_add(vertices=max(3, int(vertices)), radius1=radius1, radius2=radius2, depth=depth)
    return _place(bpy.context.active_object, name, loc, rot, mat)


def cylinder(name, radius, depth, loc=(0, 0, 0), rot=(0, 0, 0), vertices=12, mat=None, **_ignored):
    return cone(name, radius, radius, depth, loc, rot, vertices, mat)


def sphere(name, radius, loc=(0, 0, 0), rot=(0, 0, 0), segments=12, rings=8, scale=(1, 1, 1), mat=None, **_ignored):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=max(3, int(segments)), ring_count=max(2, int(rings)), radius=radius)
    o = bpy.context.active_object
    o.data.transform(Matrix.Diagonal((*scale, 1.0)))
    return _place(o, name, loc, rot, mat)


def torus(name, major, minor, loc=(0, 0, 0), rot=(0, 0, 0), major_seg=20, minor_seg=6, mat=None, **_ignored):
    bpy.ops.mesh.primitive_torus_add(major_segments=max(3, int(major_seg)), minor_segments=max(3, int(minor_seg)),
                                     major_radius=major, minor_radius=minor)
    return _place(bpy.context.active_object, name, loc, rot, mat)


def mesh(name, verts, faces, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, **_ignored):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return _place(o, name, loc, rot, mat)


def prism(name, points_xy, depth, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, **_ignored):
    n = len(points_xy)
    h = depth / 2
    verts = [(x, y, -h) for x, y in points_xy] + [(x, y, h) for x, y in points_xy]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    o = mesh(name, verts, faces, loc, rot, mat)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def bevel(obj, width=0.02, segments=2, **_ignored):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = width
    m.segments = max(1, int(segments))
    m.limit_method = "ANGLE"
    return obj


def smooth(obj, on=True, **_ignored):
    for p in obj.data.polygons:
        p.use_smooth = bool(on)
    return obj


HELPERS = dict(box=box, cone=cone, cylinder=cylinder, sphere=sphere, torus=torus, mesh=mesh, prism=prism,
               bevel=bevel, smooth=smooth, assign=assign)


# ------------------------------------------------------------ Nachbearbeitung

def collect_and_join():
    """Wendet Modifier an, backt Transformationen ein und fuegt alles zu einem Objekt zusammen."""
    dg = bpy.context.evaluated_depsgraph_get()
    new_objs = []
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        eo = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(eo)
        me.transform(o.matrix_world)
        mats = list(o.data.materials)
        me.materials.clear()
        for m in mats:
            me.materials.append(m)
        no = bpy.data.objects.new(o.name, me)
        new_objs.append(no)
        bpy.data.objects.remove(o, do_unlink=True)
    if not new_objs:
        raise ScriptProblem("build() hat keine Mesh-Objekte erzeugt")
    for no in new_objs:
        bpy.context.scene.collection.objects.link(no)
    for no in new_objs:  # Objekte ohne Material bekommen das erste
        if not no.data.materials:
            no.data.materials.append(Ctx.first_mat)
    bpy.ops.object.select_all(action="DESELECT")
    for no in new_objs:
        no.select_set(True)
    bpy.context.view_layer.objects.active = new_objs[0]
    if len(new_objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = "asset"
    return obj


def normalize(obj, target_size, force=False):
    me = obj.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    dims = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]
    if min(dims) <= 1e-5:
        raise ScriptProblem(f"Degeneriertes Objekt, Abmessungen {dims}")
    # Hoehe an Zielhoehe angleichen, wenn sie um mehr als 15 % abweicht (max. Faktor 0.2..5)
    s = 1.0
    if force:
        s = max(0.01, min(100.0, target_size[2] / dims[2]))
    elif abs(dims[2] - target_size[2]) / target_size[2] > 0.15:
        s = max(0.2, min(5.0, target_size[2] / dims[2]))
    cx, cy, cz = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation((-cx, -cy, -cz)))
    me.update()
    dims = [d * s for d in dims]
    return dims


def box_uv(obj, dims):
    """Triplanares Box-Mapping, 1 Kachel ueber die groesste Abmessung."""
    scale = 1.0 / max(dims)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for loop in f.loops:
            c = loop.vert.co
            u, v = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][ax]
            loop[layer].uv = (u * scale, v * scale)
    bm.to_mesh(obj.data)
    bm.free()


def shrink_textures(max_px):
    for img in bpy.data.images:
        if img.size[0] > max_px or img.size[1] > max_px:
            k = max_px / max(img.size)
            img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def render_preview(obj, dims, path, size, extra_dir=None, extra_size=384):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.8, 0.82, 0.9, 1)
    bg.inputs["Strength"].default_value = 0.9
    scene.world = world

    center = Vector((0, 0, dims[2] / 2))
    radius = max(0.5 * math.sqrt(sum(d * d for d in dims)), 0.05)

    def add_light(kind, loc, energy, **kw):
        ld = bpy.data.lights.new(kind, kind)
        ld.energy = energy
        for k, v in kw.items():
            setattr(ld, k, v)
        lo = bpy.data.objects.new(kind, ld)
        lo.location = loc
        bpy.context.scene.collection.objects.link(lo)
        direction = center - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    add_light("SUN", center + Vector((3, -4, 6)) * radius, 3.5, angle=math.radians(10))
    add_light("AREA", center + Vector((-4, -3, 2)) * radius, 250 * radius ** 2, size=radius * 3)

    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    fov = 2 * math.atan(36 / (2 * 50))
    dist = radius / math.sin(fov / 2) * 1.08
    cam.location = center + Vector((0.75, -0.9, 0.55)).normalized() * dist
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

    # Zusatzansichten fuer die Pruefer-KI (vorne, seitlich, hinten)
    if extra_dir:
        scene.render.resolution_x = scene.render.resolution_y = extra_size
        for name, vec in (("front", (0.0, -1.0, 0.3)), ("side", (1.0, 0.0, 0.3)), ("back", (0.0, 1.0, 0.3))):
            cam.location = center + Vector(vec).normalized() * dist
            cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(extra_dir, f"view_{name}.png")
            bpy.ops.render.render(write_still=True)


def export_all(obj, outdir):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    glb = os.path.join(outdir, "model.glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                              export_image_format="JPEG", export_jpeg_quality=88, export_cameras=False,
                              export_lights=False)
    fbx_ok = True
    try:
        bpy.ops.export_scene.fbx(filepath=os.path.join(outdir, "model.fbx"), use_selection=True,
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                                 axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True,
                                 mesh_smooth_type="FACE")
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        fbx_ok = False
    return fbx_ok


# ------------------------------------------------------------------- Main --

def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    result_path = os.path.join(args.out, "result.json")
    try:
        spec = json.load(open(args.spec, encoding="utf-8"))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        random.seed(spec["id"])
        if args.import_glb:
            # --- Weg A: TRELLIS-Modell importieren, vereinfachen, normalisieren
            default = bpy.data.materials.new("default")
            default.use_nodes = True
            Ctx.mats, Ctx.first_mat = {}, default
            try:
                bpy.ops.import_scene.gltf(filepath=args.import_glb)
            except Exception as e:  # noqa: BLE001
                raise ScriptProblem(f"GLB-Import fehlgeschlagen: {e}") from e
            obj = collect_and_join()
            raw_tris = tri_count(obj)
            if raw_tris > args.target_tris:
                m = obj.modifiers.new("Decimate", "DECIMATE")
                m.ratio = max(0.01, args.target_tris / raw_tris)
                obj = collect_and_join()
            dims = normalize(obj, spec["size_m"], force=True)
            shrink_textures(args.texture_max)
            tris = tri_count(obj)
        else:
            # --- Weg B: vom Modell geschriebenes Blender-Skript ausfuehren
            code = open(args.script, encoding="utf-8").read()
            Ctx.mats = make_materials(spec, args.texdir)
            Ctx.first_mat = next(iter(Ctx.mats.values()))
            ns = dict(HELPERS)
            ns.update(bpy=bpy, bmesh=bmesh, math=math, random=random, Vector=Vector, SPEC=spec, __name__="asset_script")
            try:
                exec(compile(code, "asset_script.py", "exec"), ns)
                if "build" not in ns:
                    raise ScriptProblem("Skript definiert keine Funktion build()")
                ns["build"]()
            except ScriptProblem:
                raise
            except Exception as e:  # noqa: BLE001  Fehler im Modell-Code
                raise ScriptProblem(f"{type(e).__name__}: {e}") from e
            obj = collect_and_join()
            dims = normalize(obj, spec["size_m"])
            box_uv(obj, dims)
            tris = tri_count(obj)
        render_preview(obj, dims, os.path.join(args.out, "preview.png"), args.preview_size, extra_dir=args.out)
        fbx_ok = export_all(obj, args.out)
        json.dump({"ok": True, "tris": tris, "verts": len(obj.data.vertices), "dims": [round(d, 3) for d in dims],
                   "fbx": fbx_ok}, open(result_path, "w"))
    except Exception as e:  # noqa: BLE001
        tb = traceback.format_exc()
        print(tb, file=sys.stderr)
        # nur die relevanten Zeilen (Skript-Frames) an das Modell zurueckgeben
        lines = [l for l in tb.splitlines() if "asset_script" in l or l.startswith(("RuntimeError", "TypeError", "NameError",
                 "ValueError", "AttributeError", "SyntaxError", "KeyError", "IndexError", type(e).__name__))]
        fixable = isinstance(e, ScriptProblem)
        json.dump({"ok": False, "infra": not fixable, "error": f"{type(e).__name__}: {e}", "trace": "\n".join(lines[-12:])},
                  open(result_path, "w"))


main()
