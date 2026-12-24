"""Собирает объекты и сцены игры в Блендере.

Запуск из папки репозитория:
    blender --background --python blender/build.py
Картинки-превью (дольше):
    blender --background --python blender/build.py -- --render

Результат: blender/nasha-igra.blend, models/*.glb, models/scenes/*.glb, unreal/sceny.json
"""
import json
import math
import random
import sys
from pathlib import Path

import bpy  # первым: он подключает bmesh и mathutils
import bmesh
from mathutils import Matrix, Vector, noise

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
random.seed(7)

# ---------- материалы ----------
PALETTE = {
    "grass1": "6FA04A", "grass2": "7DAE52", "grass3": "638F45",
    "sand1": "E3C78F", "sand2": "D8B97E", "dirt1": "A67C52", "dirt2": "98704A",
    "bark1": "6B4A35", "bark2": "5B3E2D", "wood1": "A9764A", "wood2": "966640", "wood3": "7F5535",
    "pine1": "2F6B4F", "pine2": "3A7A58", "pine3": "285C46",
    "leaf1": "D9893B", "leaf2": "C9742F", "leaf3": "E39E4C",
    "stone1": "8C919C", "stone2": "7C818D", "stone3": "9BA0AA",
    "cave1": "4B4A63", "cave2": "424159", "cave3": "56546F",
    "floor1": "5F5C78", "floor2": "57546F", "floor3": "68647F",
    "wall1": "EADBC2", "wall2": "E1D0B4", "roof1": "A8483A", "roof2": "9A3F33", "roof3": "B65545",
    "iron": "3C3F4A", "gold": "E2B23F", "white": "F4EFE6", "red": "C8402F",
    "coat": "2F5D8C", "coat2": "284F78", "scarf": "E0A52E", "skin": "EDBE94", "dark": "2B2530",
    "water": "3E8FA8", "petal": "F0D9F2",
}
GLOW = {"fire": ("FF9A3C", 6), "fire2": ("FFD166", 8), "window": ("FFC861", 3),
        "crystal1": ("58E0D8", 2.2), "crystal2": ("7FB2FF", 2.2), "portal": ("7C6BFF", 3)}


def linear(hex_color):
    def conv(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(conv(int(hex_color[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    color, power = GLOW.get(name, (PALETTE.get(name), 0))
    rgba = linear(color)
    mat.diffuse_color = rgba
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.25 if name == "water" else 0.9
    if power:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = power
    return mat


# ---------- построение сеток ----------
class Shape:
    """Собирает один объект из простых фигур. Начало координат стоит на земле."""

    def __init__(self):
        self.bm = bmesh.new()
        self.mats = []

    def _index(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def _finish_part(self, verts, mats, loc, rot, jitter):
        turn = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, "Z") \
            @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
        for v in verts:
            if jitter:
                v.co += Vector([random.uniform(-jitter, jitter) for _ in range(3)])
            v.co = turn @ v.co
        ids = [self._index(m) for m in mats.split()]
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = random.choice(ids)
        return self

    def box(self, size, loc, mats, rot=(0, 0, 0), jitter=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1)
        for v in r["verts"]:
            v.co = Vector(a * b for a, b in zip(v.co, size))
        return self._finish_part(r["verts"], mats, loc, rot, jitter)

    def cone(self, r1, r2, height, loc, mats, seg=7, rot=(0, 0, 0), jitter=0.0):
        """loc: центр нижнего основания."""
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=height)
        for v in r["verts"]:
            v.co.z += height / 2
        return self._finish_part(r["verts"], mats, loc, rot, jitter)

    def ball(self, radius, loc, mats, scale=(1, 1, 1), sub=1, jitter=0.0):
        r = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=radius)
        for v in r["verts"]:
            v.co = Vector(a * b for a, b in zip(v.co, scale))
        return self._finish_part(r["verts"], mats, loc, (0, 0, 0), jitter)

    def prism(self, pts, depth, loc, mats):
        """Плоский контур в XZ, вытянутый вдоль Y."""
        front = [self.bm.verts.new((x, -depth / 2, z)) for x, z in pts]
        back = [self.bm.verts.new((x, depth / 2, z)) for x, z in pts]
        n = len(pts)
        faces = [self.bm.faces.new(front), self.bm.faces.new(back[::-1])]
        for i in range(n):
            faces.append(self.bm.faces.new((front[(i + 1) % n], front[i], back[i], back[(i + 1) % n])))
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return self._finish_part(front + back, mats, loc, (0, 0, 0), 0)

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(material(m))
        return me


GRASS, BARK, WOOD = "grass1 grass2 grass3", "bark1 bark2", "wood1 wood2 wood3"
STONE, CAVE = "stone1 stone2 stone3", "cave1 cave2 cave3"


def pine():
    s = Shape().cone(.22, .14, 1.1, (0, 0, 0), BARK, 6)
    for i, (r, z) in enumerate([(1.35, .8), (1.08, 1.75), (.76, 2.65)]):
        s.cone(r, .06, 1.5, (0, 0, z), "pine1 pine2 pine3", 8, (0, 0, i * .4), .06)
    return s


def autumn_tree():
    s = Shape().cone(.26, .15, 1.9, (0, 0, 0), BARK, 6)
    s.cone(.09, .05, .9, (.05, 0, 1.2), BARK, 5, (0, .9, 0))
    for r, p in [(1.0, (0, 0, 2.6)), (.7, (.75, .1, 2.15)), (.62, (-.6, .35, 2.3)), (.6, (.1, -.6, 2.2))]:
        s.ball(r, p, "leaf1 leaf2 leaf3", (1, 1, .85), 2, .05)
    return s


def rock():
    return Shape().ball(.7, (0, 0, .28), STONE, (1.1, .85, .75), 2, .07)


def cliff():
    s = Shape().ball(1.3, (0, 0, .7), STONE, (1, .9, 1.2), 2, .13)
    return s.ball(.8, (1, .4, .3), STONE, (1, 1, .9), 2, .09)


def bush():
    s = Shape()
    for r, p in [(.5, (0, 0, .35)), (.38, (.45, .1, .28)), (.35, (-.35, .25, .26))]:
        s.ball(r, p, "pine2 grass3 grass1", (1, 1, .85), 2, .04)
    return s


def grass():
    s = Shape()
    for i in range(6):
        a = i * 1.05
        s.cone(.05, .005, random.uniform(.25, .45), (math.cos(a) * .12, math.sin(a) * .12, 0),
               GRASS, 3, (math.sin(a) * -.3, math.cos(a) * .3, 0))
    return s


def flower():
    s = Shape().cone(.02, .015, .34, (0, 0, 0), "grass3", 4)
    for i in range(5):
        a = i * math.tau / 5
        s.ball(.06, (math.cos(a) * .08, math.sin(a) * .08, .35), "petal", (1, 1, .5))
    return s.ball(.05, (0, 0, .37), "gold")


def mushroom():
    s = Shape().cone(.09, .06, .26, (0, 0, 0), "white", 7).cone(.24, .05, .2, (0, 0, .22), "red", 9)
    for a in (0, 2.1, 4.2):
        s.ball(.03, (math.cos(a) * .15, math.sin(a) * .15, .33), "white")
    return s


def house():
    s = Shape().box((4.4, 3.8, .4), (0, 0, .1), STONE)
    s.box((4, 3.4, 2.3), (0, 0, 1.4), "wall1 wall2")
    s.prism([(-1.98, 2.5), (1.98, 2.5), (0, 4.25)], 3.36, (0, 0, 0), "wall1")
    for side in (-1, 1):                                   # скаты крыши из рядов черепицы
        for k in range(5):
            t = (k + .5) / 5
            s.box((.62, 4.2, .13), (side * (2.4 - 2.4 * t), 0, 2.3 + 2.13 * t + .06), "roof1 roof2 roof3",
                  (0, side * .725, 0))
        for y in (-1.71, 1.71):
            s.box((.16, .1, 2.3), (side * 1.94, y, 1.4), WOOD)
    s.box((.2, 4.3, .16), (0, 0, 4.5), "wood3")
    for z in (.35, 2.5):
        s.box((4.05, .1, .16), (0, -1.71, z), WOOD)
    s.box((1.0, .1, 1.75), (0, -1.73, 1.17), "wood3").box((.84, .08, 1.62), (0, -1.78, 1.13), "wood1")
    s.ball(.05, (.3, -1.85, 1.1), "gold").box((1.3, .6, .2), (0, -2.1, .1), STONE)
    for x in (-1.32, 1.32):
        s.box((.8, .1, .8), (x, -1.72, 1.55), "wood3").box((.62, .08, .62), (x, -1.76, 1.55), "window")
        s.box((.05, .05, .62), (x, -1.81, 1.55), "wood3").box((.62, .05, .05), (x, -1.81, 1.55), "wood3")
    for x in (-2.01, 2.01):
        s.box((.08, .9, .8), (x, 0, 1.55), "wood3").box((.1, .72, .62), (x, 0, 1.55), "window")
    s.box((.6, .6, 2.0), (1.15, .8, 3.7), STONE, jitter=.02).box((.76, .76, .16), (1.15, .8, 4.75), "stone2")
    return s


def campfire():
    s = Shape()
    for i in range(9):
        a = i * math.tau / 9
        s.ball(.17, (math.cos(a) * .62, math.sin(a) * .62, .08), STONE, jitter=.03)
    for i in range(5):
        a = i * math.tau / 5
        s.cone(.08, .07, .85, (math.cos(a) * .42, math.sin(a) * .42, .04), BARK, 6, (0, -.75, a))
    return s


def flame():
    s = Shape().cone(.24, .01, .85, (0, 0, .05), "fire", 6, jitter=.02)
    s.cone(.13, .01, .55, (.14, .08, .05), "fire2", 5, jitter=.02)
    return s.cone(.12, .01, .5, (-.13, -.08, .05), "fire2", 5, jitter=.02)


def log():
    s = Shape().cone(.24, .22, 1.7, (-.85, 0, .22), BARK, 8, (0, math.pi / 2, 0))
    s.cone(.19, .19, .02, (.85, 0, .22), "wood1", 8, (0, math.pi / 2, 0))
    return s.cone(.2, .2, .02, (-.87, 0, .22), "wood1", 8, (0, math.pi / 2, 0))


def fence():
    s = Shape()
    for x in (-.9, 0, .9):
        s.box((.14, .14, .95), (x, 0, .45), WOOD, jitter=.015)
    for z in (.38, .7):
        s.box((2.05, .07, .13), (0, -.09, z), WOOD, (0, random.uniform(-.03, .03), 0))
    return s


def crate():
    s = Shape().box((.8, .8, .8), (0, 0, .42), "wood1 wood2")
    for x in (-.38, .38):
        for y in (-.38, .38):
            s.box((.13, .13, .88), (x, y, .44), "wood3")
    for z in (.07, .81):
        for q in (-.38, .38):
            s.box((.76, .13, .12), (0, q, z), "wood3").box((.13, .76, .12), (q, 0, z), "wood3")
    return s


def barrel():
    s = Shape().cone(.3, .39, .45, (0, 0, 0), WOOD, 10).cone(.39, .3, .45, (0, 0, .45), WOOD, 10)
    for z in (.16, .68):
        s.cone(.38, .38, .07, (0, 0, z), "iron", 10)
    return s


def lantern():
    s = Shape().cone(.09, .06, 2.1, (0, 0, 0), "wood3", 6).box((.6, .07, .07), (.22, 0, 2.05), "wood3")
    s.box((.2, .2, .28), (.45, 0, 1.72), "window").cone(.19, .03, .16, (.45, 0, 1.86), "iron", 4, (0, 0, .785))
    return s.box((.24, .24, .05), (.45, 0, 1.56), "iron")


def sign():
    s = Shape().box((.12, .12, 1.4), (0, 0, .7), "wood3")
    s.prism([(-.55, 1.0), (.5, 1.0), (.75, 1.2), (.5, 1.4), (-.55, 1.4)], .08, (0, -.1, 0), "wood1")
    return s


def bridge():
    """Мост вдоль X, середина выше краёв. Края стоят на z = 0."""
    s = Shape()
    half = bridge_spot()[3] / 2
    planks, spans = round(half * 4), 6

    def deck(x):
        return .55 * math.cos(x / half * math.pi / 2)

    for i in range(planks):
        x = -half + (i + .5) * 2 * half / planks
        s.box((2 * half / planks - .04, 2, .12), (x, 0, deck(x) - .06), WOOD, (0, math.atan2(deck(x - .1) - deck(x + .1), .2), 0), .012)
    xs = [-half + .25 + i * (2 * half - .5) / spans for i in range(spans + 1)]
    for x in xs:
        for y in (-.98, .98):
            s.box((.15, .15, 2.9), (x, y, deck(x) - .55), "wood3")
    for x1, x2 in zip(xs, xs[1:]):
        for y in (-.98, .98):
            s.box((x2 - x1 + .05, .08, .1), ((x1 + x2) / 2, y, (deck(x1) + deck(x2)) / 2 + .75), "wood2",
                  (0, -math.atan2(deck(x2) - deck(x1), x2 - x1), 0))
    return s


def chest():
    s = Shape().box((1.1, .7, .5), (0, 0, .28), "wood1 wood2")
    s.cone(.34, .34, 1.06, (-.53, 0, .53), "wood2 wood3", 10, (0, math.pi / 2, 0))
    for x in (-.42, .42):
        s.box((.1, .76, .56), (x, 0, .28), "gold").cone(.38, .38, .1, (x - .05, 0, .53), "gold", 10, (0, math.pi / 2, 0))
    return s.box((.2, .1, .24), (0, -.37, .52), "gold")


def crystal():
    s = Shape()
    for h, r, tx, ty, x, y in [(1.5, .22, 0, 0, 0, 0), (1.0, .17, .35, .2, .2, -.1), (.8, .14, -.4, .1, -.2, 0),
                               (.7, .13, .1, -.5, 0, .2)]:
        s.cone(r * .8, r, h * .7, (x, y, 0), "crystal1 crystal2", 6, (ty, tx, 0))
        tip = Matrix.Rotation(tx, 4, "Y") @ Matrix.Rotation(ty, 4, "X") @ Vector((0, 0, h * .7))
        s.cone(r, .01, h * .3, (x + tip.x, y + tip.y, tip.z), "crystal1 crystal2", 6, (ty, tx, 0))
    return s


def column():
    s = Shape().box((1.3, 1.3, .35), (0, 0, .17), CAVE).cone(.45, .4, 3.2, (0, 0, .35), "floor1 floor2 floor3", 8, jitter=.02)
    return s.box((1.2, 1.2, .35), (0, 0, 3.7), CAVE)


def torch():
    s = Shape().cone(.05, .08, .9, (0, 0, 1.3), "wood3", 6)
    s.cone(.14, .17, .18, (0, 0, 2.12), "iron", 7)
    return s.cone(.3, .08, .12, (0, 0, 0), "iron", 7).cone(.05, .05, 1.3, (0, 0, .05), "iron", 6)


def stalagmite():
    s = Shape().cone(.5, .03, 1.9, (0, 0, 0), CAVE, 7, jitter=.05)
    return s.cone(.3, .02, 1.0, (.5, .2, 0), CAVE, 6, jitter=.04)


def gate():
    """Каменная арка с порталом, проход вдоль Y."""
    s = Shape()
    for i in range(11):
        a = math.pi * i / 10
        s.box((1.0, 1.1, .8), (math.cos(a) * 1.75, 0, 1.3 + math.sin(a) * 1.75), STONE, (0, -a, 0), .08)
    for side in (-1, 1):
        for z in (.1, .85):
            s.box((1.05, 1.15, .85), (side * 1.78, 0, z), STONE, jitter=.07)
    pts = [(-1.3, 0), (1.3, 0), (1.3, 1.3)] + \
          [(math.cos(a) * 1.3, 1.3 + math.sin(a) * 1.3) for a in [math.pi * k / 8 for k in range(1, 8)]] + [(-1.3, 1.3)]
    return s.prism(pts, .12, (0, 0, 0), "portal")


def hero_parts():
    body = Shape().cone(.33, .2, .62, (0, 0, .38), "coat coat2", 8)
    body.cone(.22, .2, .14, (0, 0, .92), "scarf", 8).box((.12, .06, .4), (.1, .2, .78), "scarf", (.25, 0, 0))
    body.ball(.24, (0, 0, 1.22), "skin", sub=2)
    body.cone(.36, .33, .05, (0, 0, 1.33), "bark1", 9).cone(.25, .16, .24, (0, 0, 1.36), "bark1", 8)
    body.cone(.255, .245, .06, (0, 0, 1.38), "red", 8)
    for x in (-.09, .09):
        body.ball(.035, (x, -.225, 1.22), "dark")
    body.box((.34, .18, .4), (0, .28, .72), "wood3 wood2")
    leg = Shape().box((.15, .17, .36), (0, 0, -.18), "dark").box((.17, .27, .1), (0, -.04, -.38), "bark2")
    arm = Shape().cone(.055, .075, .4, (0, 0, -.4), "coat2", 6).ball(.075, (0, 0, -.43), "skin")
    return body, leg, arm


KINDS = {
    "pine": pine, "autumn_tree": autumn_tree, "rock": rock, "cliff": cliff, "bush": bush, "grass": grass,
    "flower": flower, "mushroom": mushroom, "house": house, "campfire": campfire, "flame": flame, "log": log,
    "fence": fence, "crate": crate, "barrel": barrel, "lantern": lantern, "sign": sign, "bridge": bridge,
    "chest": chest, "crystal": crystal, "column": column, "torch": torch, "stalagmite": stalagmite, "gate": gate,
}
# сквозь это можно пройти
SOFT = {"bush", "grass", "flower", "mushroom", "flame", "water"}
MESHES = {}


def place(scene, kind, x, y, z=0.0, rot=0.0, scale=1.0, **extra):
    ob = bpy.data.objects.new(kind, MESHES[kind])
    ob.location, ob.rotation_euler.z, ob.scale = (x, y, z), rot, (scale,) * 3
    ob["kind"] = kind
    for key, val in extra.items():
        ob[key] = val
    scene.collection.objects.link(ob)
    return ob


def add_mesh(scene, name, me, **extra):
    ob = bpy.data.objects.new(name, me)
    ob["kind"] = name
    for k, v in extra.items():
        ob[k] = v
    scene.collection.objects.link(ob)
    return ob


def make_hero(scene, x, y, z=0.0, rot=0.0):
    root = bpy.data.objects.new("hero", None)
    root.location, root.rotation_euler.z = (x, y, z), rot
    root["kind"] = "hero"
    scene.collection.objects.link(root)
    for name, mesh, pos in [("hero_body", "hero_body", (0, 0, 0)), ("leg_l", "hero_leg", (-.12, 0, .43)),
                            ("leg_r", "hero_leg", (.12, 0, .43)), ("arm_l", "hero_arm", (-.29, 0, .88)),
                            ("arm_r", "hero_arm", (.29, 0, .88))]:
        ob = bpy.data.objects.new(name, MESHES[mesh])
        ob.location, ob.parent = pos, root
        ob["kind"] = name
        scene.collection.objects.link(ob)
    return root


def light(scene, kind, name, loc, energy, color, **kw):
    data = bpy.data.lights.new(name, kind)
    data.energy, data.color = energy, color
    for k, v in kw.items():
        setattr(data, k, v)
    ob = bpy.data.objects.new(name, data)
    ob.location = loc
    scene.collection.objects.link(ob)
    return ob


def camera(scene, loc, target, lens=38):
    data = bpy.data.cameras.new("Камера " + scene.name)
    data.lens = lens
    ob = bpy.data.objects.new(data.name, data)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ob)
    scene.camera = ob


def sky(scene, color, strength):
    world = bpy.data.worlds.new("Небо " + scene.name)
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = linear(color), strength
    scene.world = world


# ---------- поляна ----------
ISLANDS = [((0, 0), 17.0), ((29.5, 6.5), 8.5)]
PATH = [(-5, 1.6), (-3.5, -1.5), (1, -2.2), (7, 0), (12.5, 2.6), (17, 3.7), (24, 5.3), (29.5, 7.5)]


def ground(x, y):
    s = 0
    for i, ((cx, cy), radius) in enumerate(ISLANDS):
        d, a = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx)
        edge = radius + 1.6 * noise.noise((math.cos(a) * 1.5 + i * 9, math.sin(a) * 1.5, 3))
        t = max(0, min(1, (edge - d) / 5))
        s = max(s, t * t * (3 - 2 * t))
    return -1.7 + 2.5 * s + .45 * s * noise.noise((x * .16, y * .16, 0))


def path_distance(x, y):
    p, best = Vector((x, y)), 99
    for a, b in zip(PATH, PATH[1:]):
        a, b = Vector(a), Vector(b)
        t = max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared))
        best = min(best, (p - a - (b - a) * t).length)
    return best


BRIDGE_TURN = .2


def bridge_spot():
    """Центр моста, высота краёв и длина: мост тянется от берега до берега."""
    def along(t):
        return 20.1 + t * math.cos(BRIDGE_TURN), 4.4 + t * math.sin(BRIDGE_TURN)
    left = right = 0
    while ground(*along(left)) < .5:
        left -= .05
    while ground(*along(right)) < .5:
        right += .05
    x, y = along((left + right) / 2)
    return x, y, .5, right - left


def barrier_mesh():
    """Невидимые стены вдоль воды, чтобы игрок не упал с острова."""
    s = Shape()
    bx, by, _, length = bridge_spot()
    ca, sa = math.cos(BRIDGE_TURN), math.sin(BRIDGE_TURN)

    def wall(p, q):
        vs = [s.bm.verts.new((x, y, z)) for (x, y), z in ((p, -2), (q, -2), (q, 8), (p, 8))]
        back = [s.bm.verts.new(v.co) for v in vs]
        s._index("stone1")
        s.bm.faces.new(vs)
        s.bm.faces.new(back[::-1])

    for (cx, cy), radius in ISLANDS:
        ring = []
        for i in range(180):
            a = i * math.tau / 180
            r = radius * .5
            while ground(cx + r * math.cos(a), cy + r * math.sin(a)) > -.35:
                r += .05
            ring.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        for p, q in zip(ring, ring[1:] + ring[:1]):
            if min(abs(-(x - bx) * sa + (y - by) * ca) for x, y in (p, q)) > 1.0 \
                    or min(abs((x - bx) * ca + (y - by) * sa) for x, y in (p, q)) > length:
                wall(p, q)
    for side in (-1.08, 1.08):
        wall(*[(bx + t * ca - side * sa, by + t * sa + side * ca) for t in (-length / 2, length / 2)])
    return s.mesh("barrier")


def island_mesh():
    s = Shape()
    step, nx, ny = .8, 78, 54
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -21 + i * step + random.uniform(-.2, .2)
            y = -21 + j * step + random.uniform(-.2, .2)
            row.append(s.bm.verts.new((x, y, ground(x, y))))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            for tri in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                if all(v.co.z < -1.65 for v in tri):
                    continue
                f = s.bm.faces.new(tri)
                m = f.calc_center_median()
                if m.z < .3:
                    name = random.choice(("sand1", "sand2"))
                elif path_distance(m.x, m.y) < .85:
                    name = random.choice(("dirt1", "dirt2"))
                else:
                    name = random.choice(("grass1", "grass2", "grass3"))
                f.material_index = s._index(name)
    bmesh.ops.delete(s.bm, geom=[v for v in s.bm.verts if not v.link_faces], context="VERTS")
    return s.mesh("island")


def scene_meadow():
    sc = bpy.data.scenes.new("Поляна")
    add_mesh(sc, "island", island_mesh())
    water = Shape()
    water.cone(130, 130, .02, (8, 0, -.02), "water", 48)
    add_mesh(sc, "water", water.mesh("water"))

    def put(kind, x, y, rot=0.0, scale=1.0, dz=0.0, **extra):
        return place(sc, kind, x, y, ground(x, y) + dz, rot, scale, **extra)

    put("house", -5, 4.2, .12, dz=.02)
    put("campfire", 1.2, 1.6)
    put("flame", 1.2, 1.6, dz=.05)
    put("log", 1.2, 3.5, .1)
    put("log", -.6, .9, 1.9)
    put("log", 3.1, .9, -1.1)
    put("crate", -1.9, 5.0, .3)
    put("crate", -1.8, 6.1, -.2, .85)
    put("barrel", -8.1, 3.2)
    put("barrel", -8.3, 4.2, 1)
    put("sign", 9.8, -.2, .25)
    for x, y, r in [(-2.2, .3, 2.6), (6, 1.4, -1.6), (13, 4.4, -1.6), (26.2, 4.4, 1.2)]:
        put("lantern", x, y, r)
    for i in range(4):
        put("fence", -10.6 + i * .12, .2 + i * 2.1, math.pi / 2 - .06)
    for i in range(3):
        put("fence", -9.3 + i * 2.1, -1.0, .02)

    bx, by, bz, _ = bridge_spot()
    place(sc, "bridge", bx, by, bz + .02, BRIDGE_TURN)
    wall = add_mesh(sc, "barrier", barrier_mesh())
    wall.hide_render, wall.display_type = True, "WIRE"
    put("gate", 30.5, 9.4, .15, 1.05, dz=-.05, portal="cave")
    put("cliff", 34.0, 9.3, .4, 1.3, dz=-.2)
    put("cliff", 27.0, 10.8, 2.4, 1.25, dz=-.2)
    put("cliff", 30.8, 12.2, 1.2, 1.7, dz=-.3)
    put("crystal", 27.8, 7.9, .5, .7)
    put("crystal", 33.2, 6.3, 2, .55)

    # лес по краям, середина свободна
    busy = [(-5, 4.2, 4.2), (1.2, 1.6, 3.6), (-8, 1, 3.4), (30.5, 8.5, 3.6), (9.8, -.2, 1), (-1.8, 5.5, 1.5)]
    taken = []

    def free(x, y, gap):
        return ground(x, y) > .45 and path_distance(x, y) > gap + .8 \
            and all(math.hypot(x - a, y - b) > r + gap * .5 for a, b, r in busy) \
            and all(math.hypot(x - a, y - b) > gap + g for a, b, g in taken)

    def scatter(kind, count, gap, smin, smax, dz=0.0):
        done = 0
        for _ in range(6000):
            if done == count:
                break
            x, y = random.uniform(-17, 38), random.uniform(-17, 17)
            if free(x, y, gap):
                put(kind, x, y, random.uniform(0, 6.28), random.uniform(smin, smax), dz)
                taken.append((x, y, gap))
                done += 1

    scatter("pine", 34, 1.0, .85, 1.45, -.05)
    scatter("autumn_tree", 13, 1.1, .85, 1.25, -.05)
    scatter("rock", 14, .7, .5, 1.1, -.05)
    scatter("bush", 18, .5, .7, 1.2)
    scatter("mushroom", 16, .2, .7, 1.4)
    scatter("flower", 45, .12, .8, 1.3)
    scatter("grass", 130, .1, .8, 1.5)

    make_hero(sc, 3.4, -2.4, ground(3.4, -2.4), .4)
    sun = light(sc, "SUN", "Солнце", (0, 0, 20), 3.6, (1, .80, .58), angle=.03)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
    light(sc, "POINT", "Свет костра", (1.2, 1.6, ground(1.2, 1.6) + 1), 180, (1, .5, .2), shadow_soft_size=.3)
    sky(sc, "B9CFE0", .75)
    camera(sc, (21, -33, 26), (13.5, 1.5, 0), 35)
    return sc


# ---------- пещера ----------
def cave_mesh():
    s = Shape()
    for i in range(12):                                    # плиты пола
        for j in range(15):
            s.box((1.7, 1.7, .4), (-9.9 + i * 1.8, -12.6 + j * 1.8, -.2 + random.uniform(-.035, .035)),
                  "floor1 floor2 floor3")
    s.box((23, 29, .2), (0, 0, -.32), "cave2")

    def wall(p, q, count):
        """Неровная стена, видимая только изнутри."""
        p, q = Vector(p), Vector(q)
        inward = Vector((-(q - p).y, (q - p).x, 0)).normalized()
        rows = []
        for k in range(5):
            row = []
            for i in range(count + 1):
                v = p.lerp(q, i / count) + Vector((0, 0, -.3 + k * 1.15))
                if 0 < i < count:
                    v += inward * random.uniform(-.1, .5) + Vector((0, 0, random.uniform(-.25, .25) if k else 0))
                row.append(s.bm.verts.new(v))
            rows.append(row)
        for k in range(4):
            for i in range(count):
                a, b, c, d = rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]
                for tri in ((a, b, c), (a, c, d)):
                    f = s.bm.faces.new(tri)
                    f.material_index = s._index(random.choice(CAVE.split()))
    w, h = 10.4, 13.2
    wall((-w, -h, 0), (w, -h, 0), 14)
    wall((w, -h, 0), (w, h, 0), 17)
    wall((w, h, 0), (-w, h, 0), 14)
    wall((-w, h, 0), (-w, -h, 0), 17)
    return s.mesh("cave")


def scene_cave():
    sc = bpy.data.scenes.new("Пещера")
    add_mesh(sc, "cave", cave_mesh())
    dais = Shape().cone(3.0, 2.9, .22, (0, 0, 0), "floor3 floor1", 12).cone(2.3, 2.2, .44, (0, 0, 0), "floor2 floor3", 12)
    add_mesh(sc, "dais", dais.mesh("dais")).location = (0, 8, 0)
    place(sc, "chest", 0, 8.2, .44, 0, 1.25)
    place(sc, "gate", 0, -11.6, 0, math.pi, 1, portal="meadow")
    for y in (-6, 0, 6):
        for x in (-4.6, 4.6):
            place(sc, "column", x, y, 0, random.uniform(0, 1.5))
    for x, y in [(-3.0, -9.5), (3.0, -9.5), (-8.3, 0), (8.3, 0), (-3.4, 9.6), (3.4, 9.6)]:
        place(sc, "torch", x, y)
        place(sc, "flame", x, y, 2.22, 0, .7)
        light(sc, "POINT", "Свет факела", (x, y, 2.9), 160, (1, .52, .22), shadow_soft_size=.25)
    for x, y, k in [(-7.6, 6.5, 1.3), (7.8, 5, 1.0), (7.4, -6.6, 1.35), (-8.2, -4.2, .9), (-7.0, 10.8, 1.1), (6.9, 10.9, 1.4)]:
        place(sc, "crystal", x, y, 0, random.uniform(0, 6), k)
        light(sc, "POINT", "Свет кристалла", (x, y, 1.6 * k), 70, (.35, .85, .95), shadow_soft_size=.4)
    for x, y, k in [(-8.6, 8.6, 1.3), (8.7, 8.3, 1.2), (8.8, -3.5, 1), (-8.8, 3.4, 1.2), (8.5, 2.6, .8), (-6, -11.4, 1), (-8.7, -7, 1.3)]:
        place(sc, "stalagmite", x, y, -.05, random.uniform(0, 6), k)
    for x, y, r in [(6.8, -10.6, .2), (7.9, -10.2, .6), (7.2, -9.3, 1.1)]:
        place(sc, "crate", x, y, 0, r)
    place(sc, "barrel", 8.6, -9.0)
    place(sc, "barrel", -7.6, -10.6)
    make_hero(sc, 0, -7.5, 0, math.pi)
    sky(sc, "4A4F86", .35)
    camera(sc, (12.5, -21, 17), (0, -.6, 0), 36)
    return sc


def scene_objects():
    """Витрина: каждый объект по одному."""
    sc = bpy.data.scenes.new("Объекты")
    x = y = 0
    for kind in KINDS:
        place(sc, kind, x, y)
        x += 12 if kind == "bridge" else 6
        if x > 34:
            x, y = 0, y - 7
    make_hero(sc, x, y)
    sun = light(sc, "SUN", "Солнце", (0, 0, 20), 3, (1, .95, .88))
    sun.rotation_euler = (math.radians(45), 0, math.radians(-30))
    sky(sc, "C9D3DC", .7)
    camera(sc, (17, -52, 34), (17, -12, 0), 35)
    return sc


def layout(sc, look):
    """Расстановка сцены для Unreal: метры и радианы в осях Блендера."""
    actors = [{"mesh": o["kind"], "pos": [round(v, 4) for v in o.location], "rot": round(o.rotation_euler.z, 4),
               "scale": round(o.scale.x, 4)} for o in sc.objects if o.type == "MESH" and o.parent is None]
    lights = [{"name": o.name.split(".")[0], "pos": [round(v, 4) for v in o.location],
               "watts": o.data.energy, "color": [round(c, 3) for c in o.data.color]}
              for o in sc.objects if o.type == "LIGHT" and o.data.type == "POINT"]
    hero = next(o for o in sc.objects if o.name.startswith("hero") and o.type == "EMPTY")
    return {"actors": actors, "lights": lights, "start": [round(v, 4) for v in hero.location], "look": look}


def export(path, objects, scene):
    bpy.context.window.scene = scene
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, use_active_scene=True, export_extras=True,
                              export_animations=False, export_apply=True, export_texcoords=False)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for kind, make in KINDS.items():
        MESHES[kind] = make().mesh(kind)
    for name, shape in zip(("hero_body", "hero_leg", "hero_arm"), hero_parts()):
        MESHES[name] = shape.mesh(name)

    first = bpy.context.scene
    objects, meadow, cave = scene_objects(), scene_meadow(), scene_cave()
    bpy.context.window.scene = meadow
    bpy.data.scenes.remove(first)

    (MODELS / "scenes").mkdir(parents=True, exist_ok=True)
    for ob in [o for o in objects.objects if o.parent is None and "kind" in o]:
        spot = ob.location.copy()
        ob.location = (0, 0, 0)
        bpy.context.view_layer.update()
        export(MODELS / f"{ob['kind']}.glb", [ob, *ob.children], objects)
        ob.location = spot
    for sc, names in ((meadow, ("island", "water", "barrier")), (cave, ("cave", "dais"))):
        for ob in [o for o in sc.objects if o.get("kind") in names]:
            spot = ob.location.copy()
            ob.location = (0, 0, 0)
            export(MODELS / f"{ob['kind']}.glb", [ob], sc)
            ob.location = spot
    for sc, name in ((meadow, "meadow"), (cave, "cave")):
        export(MODELS / "scenes" / f"{name}.glb",
               [o for o in sc.objects if o.type in {"MESH", "EMPTY"} and o.get("kind") != "barrier"], sc)

    meshes = {}
    for sc in (meadow, cave):
        for o in sc.objects:
            if o.type == "MESH" and o.parent is None:
                pts = [v.co for v in o.data.vertices]
                meshes[o["kind"]] = {"min": [round(min(p[i] for p in pts), 4) for i in range(3)],
                                     "max": [round(max(p[i] for p in pts), 4) for i in range(3)],
                                     "solid": o["kind"] not in SOFT}
    data = {"meshes": meshes, "levels": {"L_Polyana": layout(meadow, [1.2, 1.6]), "L_Peshchera": layout(cave, [0, 8])}}
    (ROOT / "unreal").mkdir(exist_ok=True)
    (ROOT / "unreal" / "sceny.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    for sc in bpy.data.scenes:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 48
        sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = 1280, 720
        sc.view_settings.view_transform = "AgX"
    bpy.context.window.scene = meadow
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "blender" / "nasha-igra.blend"), compress=True)

    if "--render" in sys.argv:
        for sc, name in ((meadow, "meadow"), (cave, "cave"), (objects, "objects")):
            sc.render.filepath = str(ROOT / "docs" / f"{name}.png")
            bpy.ops.render.render(write_still=True, scene=sc.name)


main()
