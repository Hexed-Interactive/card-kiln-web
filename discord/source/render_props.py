"""Renders the game's props on a clear background, for the emoji and stickers.

    blender -b --factory-startup -P render_props.py -- ASSETS OUT PART

ASSETS: the game's `frontend/assets`. OUT: where the pictures go. PART: 0, 1,
2 (still pictures), coin or d20 (the frames of the spinning ones).
"""

import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

ASSETS, OUT, PART = sys.argv[sys.argv.index("--") + 1:][:3]
FRAMES = 20

# name: model, the only object of it that is wanted, camera's pitch, turn (degrees)
STILLS = {
    "0": {
        "d20": ("models/dice_d20", None, 90, 0),
        "coin": ("models/coin", None, 90, 0),
        "monarch": ("models/marker_monarch", None, 22, 0),
        "initiative": ("models/marker_initiative", None, 12, 0),
    },
    "1": {
        "day": ("models/token_day_night", None, 90, 0),
        "night": ("models/token_day_night", None, -90, 0),
        "turn": ("models/turn_marker", None, 90, 0),
        "booster": ("models/booster", None, 78, -14),
    },
    "2": {
        "skull": ("effects/debris", "skull", 6, 14),
        "poison": ("models/counter_poison", None, 14, 0),
        "energy": ("models/counter_energy", None, 14, 0),
    },
}


def scene(size, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = size
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    back = w.node_tree.nodes["Background"].inputs
    back[0].default_value = (0.7, 0.75, 0.85, 1)
    back[1].default_value = 0.7
    return s


def paint(name, colour, rough=0.3, metal=0.0):
    for m in bpy.data.materials:
        if m.name.startswith(name):
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    for key, value in (("Base Color", (*colour, 1)), ("Roughness", rough), ("Metallic", metal)):
                        for link in list(n.inputs[key].links):
                            m.node_tree.links.remove(link)
                        n.inputs[key].default_value = value


def hollows(material):
    """Darkens the hollows of a thing, so that they are seen when it is small."""
    tree = material.node_tree
    for n in list(tree.nodes):
        if n.type == "BSDF_PRINCIPLED":
            ao = tree.nodes.new("ShaderNodeAmbientOcclusion")
            ao.inputs["Distance"].default_value = 0.45
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.32
            ramp.color_ramp.elements[0].color = (0.02, 0.012, 0.01, 1)
            ramp.color_ramp.elements[1].position = 0.72
            ramp.color_ramp.elements[1].color = (0.80, 0.70, 0.52, 1)
            tree.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
            tree.links.new(ramp.outputs["Color"], n.inputs["Base Color"])


def load(model, only):
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/{model}.glb")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if only:
        for o in meshes:
            o.hide_render = o.name != only
        meshes = [o for o in meshes if o.name == only]
    if "dice" in model:
        paint("die_body", (0.21, 0.03, 0.42), 0.22)
        paint("die_numerals", (0.95, 0.68, 0.24), 0.35, 0.6)
    if only == "skull":
        paint("matt", (0.80, 0.72, 0.56), 0.6)
        for m in bpy.data.materials:
            hollows(m)
    bpy.context.view_layer.update()
    return meshes


def light_and_look(s, objects, pitch, power=1.0):
    points = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    low, high = (Vector(map(f, zip(*points))) for f in (min, max))
    middle = (low + high) / 2
    r = max((p - middle).length for p in points)
    p = math.radians(pitch)
    way = Vector((0, -math.cos(p), math.sin(p)))
    aside = Vector((1, 0, 0))
    above = way.cross(aside)
    face = Matrix((aside, above, way)).transposed()
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2 * r * 1.03
    cam.data.clip_start, cam.data.clip_end = r * 0.01, r * 50
    cam.location = middle + way * r * 8
    cam.rotation_euler = face.to_euler()
    # (Lights stand as the camera does: from the upper left, the right, behind.)
    for x, y, z, strength, size in ((-1, 1.1, 1.1, 1.0, 1.6), (1.4, 0.1, 0.8, 0.45, 1.6), (0.3, 1.2, -0.7, 1.1, 1.2)):
        q = (face @ Vector((x, y, z))).normalized()
        lamp = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
        lamp.data.size = r * size
        lamp.data.energy = 190 * strength * r * r * power
        lamp.location = middle + q * r * 4
        lamp.rotation_euler = q.to_track_quat("Z", "Y").to_euler()
        s.collection.objects.link(lamp)
    return middle


def turned(objects, by):
    for o in objects:
        if o.parent is None or o.parent not in objects:
            o.matrix_world = by @ o.matrix_world
    bpy.context.view_layer.update()


def twenty_up(objects):
    """Turns the die so that its 20 faces up, and reads upright."""
    with open(f"{ASSETS}/models/dice.json", encoding="utf-8") as f:
        face = next(f for f in json.load(f)["d20"] if f["value"] == 20)
    # (The file has y up; Blender, z.)
    up, normal = (Vector((v[0], -v[2], v[1])) for v in (face["up"], face["normal"]))
    now = Matrix((up.cross(normal), up, normal))
    turned(objects, now.to_4x4())


if PART in STILLS:
    for name, (model, only, pitch, turn) in STILLS[PART].items():
        s = scene(640, 96)
        objects = load(model, only)
        if name == "d20":
            twenty_up(objects)
        if turn:
            turned(objects, Matrix.Rotation(math.radians(turn), 4, "Z"))
        light_and_look(s, objects, pitch)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)
else:
    s = scene(192, 24)
    objects = load(f"models/{'coin' if PART == 'coin' else 'dice_d20'}", None)
    if PART == "d20":
        twenty_up(objects)
    middle = light_and_look(s, objects, 90)
    axis = "X" if PART == "coin" else "Y"
    step = Matrix.Rotation(math.tau / FRAMES, 4, axis)
    step = Matrix.Translation(middle) @ step @ Matrix.Translation(-middle)
    for k in range(FRAMES):
        s.render.filepath = f"{OUT}/{PART}_{k:02}.png"
        bpy.ops.render.render(write_still=True)
        turned(objects, step)
