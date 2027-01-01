# Инвентарь: тарелка с пирожками на камбузе, пирожок в руке и картинки вещей для окна инвентаря. Всё своё.
# blender -b --factory-startup blender/personazh/geroy/geroy_bez_litsa.blend -P blender/inventar/inventar.py -- ПАПКА
# Файл героя нужен только для картинки куртки. Пишет SM_*.fbx, T_Pirozhok_D.png и картинки T_Znak_*.png.
# Сантиметры, оси Unreal: X вдоль пирожка, Y поперёк, Z вверх. Начало координат пирожка внизу по центру.
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, noise
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
random.seed(7)
D, SH, VY = 5.2, 3.0, 3.1                            # половина длины, половина ширины, высота пирожка


def setka(imya, bm, mats):
    me = bpy.data.meshes.new(imya); bm.normal_update(); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(imya, me); sc.collection.objects.link(o); return o


def vybrat(*a):
    bpy.ops.object.select_all(action="DESELECT")
    for o in a: o.select_set(True)
    bpy.context.view_layer.objects.active = a[0]


def pirozhok(imya, kusok=0):
    """Печёный пирожок: пухлая лодочка с плетёным швом сверху. kusok: сколько сантиметров уже откушено."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    for v in bm.verts:
        x, y, z = v.co
        ost = (1 - abs(x) ** 2.6) ** .12 if abs(x) < 1 else 0       # кончики чуть острее
        X, Y, Z = x * D, y * SH * ost, z * VY * .62
        if Z < 0: Z *= .55                                          # низ плоский: лежал на противне
        shov = math.exp(-(Y / .55) ** 2) * max(0, z) ** .5 * (1 - abs(x) ** 4)
        Z += shov * (.34 + .20 * math.sin(X * 4.2 + 1.3 * math.copysign(1, Y) * min(1, abs(Y) * 3)))
        q = noise.noise(Vector((X, Y, Z)) * .45)
        v.co = Vector((X, Y, Z)) * (1 + .035 * q)
    niz = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= niz
    o = setka(imya, bm, ["Testo", "Nachinka"])
    if kusok:                                                       # следы зубов: три дуги
        for y in (-1.9, 0, 1.9, None):
            bm = bmesh.new()
            if y is None: bmesh.ops.create_cube(bm, size=12)
            else: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.75)
            for v in bm.verts: v.co = Vector((v.co.x + D - kusok + .9 + (6 if y is None else 0), v.co.y + (y or 0), v.co.z * (1 if y is None else 3) + 1.5))
            r = setka("Zuby", bm, ["Nachinka"]); m = o.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = r; m.solver = "EXACT"; m.material_mode = "TRANSFER"
            vybrat(o); bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(r)
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = .12 if not kusok else .10; vybrat(o); bpy.ops.object.modifier_apply(modifier="d")
    vybrat(o); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.02); bpy.ops.object.mode_set(mode="OBJECT")
    return o


def tarelka():
    pr = [(5.2, 0), (5.6, .25), (6.2, .8), (10.4, 1.9), (10.9, 2.25), (10.7, 2.4), (9.8, 2.1), (6.4, 1.25), (5.2, 1.0), (.2, 1.0)]
    bm = bmesh.new(); n = 40
    kol = [[bm.verts.new((r * math.cos(math.tau * j / n), r * math.sin(math.tau * j / n), z)) for j in range(n)] for r, z in pr]
    for a, b in zip(kol, kol[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    bm.faces.new(kol[0][::-1]); bm.faces.new(kol[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return setka("SM_Tarelka", bm, ["Belyy"])


# --- материалы ---
def cvet(imya, c, sher=.6):
    m = bpy.data.materials.get(imya) or bpy.data.materials.new(imya); m.use_nodes = True
    q = m.node_tree.nodes["Principled BSDF"].inputs; q["Base Color"].default_value = (*c, 1); q["Roughness"].default_value = sher; return m


PIR, KUS, TAR = pirozhok("SM_Pirozhok"), pirozhok("SM_Pirozhok_nadkushen", 3.4), tarelka()
cvet("Belyy", (.8, .8, .77), .3); cvet("Nachinka", (.42, .20, .07), .8)
m = cvet("Testo", (.6, .3, .1), .42); nt = m.node_tree; N, L = nt.nodes, nt.links
tc = N.new("ShaderNodeTexCoord"); se = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], se.inputs[0])
no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .55; no.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], no.inputs["Vector"])
ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .26; L.new(se.outputs["Z"], ad.inputs[0])
mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; mu.inputs[1].default_value = .9; mu.inputs[2].default_value = -.45; L.new(no.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], ad.inputs[2])
cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position, e[0].color = .0, (.50, .25, .085, 1); e[1].position, e[1].color = 1, (.20, .055, .012, 1)
for p, c in ((.25, (.66, .40, .17, 1)), (.55, (.52, .23, .055, 1)), (.8, (.36, .12, .024, 1))): e.new(p).color = c
L.new(ad.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], N["Principled BSDF"].inputs["Base Color"])

# --- запекаем цвет теста в текстуру, одну на целый и надкушенный пирожок нельзя: развёртки разные ---
sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.device = "CPU"
for o in (PIR, KUS):
    im = bpy.data.images.new("T_" + o.name[3:] + "_D", 512, 512); im.filepath_raw = os.path.join(OUT, im.name + ".png"); im.file_format = "PNG"
    for mm in o.data.materials:
        u = mm.node_tree.nodes.new("ShaderNodeTexImage"); u.image = im; mm.node_tree.nodes.active = u
    vybrat(o); bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=8); im.save()
    for mm in o.data.materials: mm.node_tree.nodes.remove(mm.node_tree.nodes.active)


def fbx(o, imya):
    """Копия в метрах и с осями Unreal"""
    k = o.copy(); k.data = o.data.copy(); k.name = imya; sc.collection.objects.link(k)
    for v in k.data.vertices: v.co = Vector((v.co.x, -v.co.y, v.co.z)) / 100
    k.data.flip_normals(); vybrat(k)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, imya + ".fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE"); bpy.data.objects.remove(k)


imena = {PIR: "SM_Pirozhok", KUS: "SM_Pirozhok_nadkushen", TAR: "SM_Tarelka"}
for o in imena: o.name += "_"
for o, i in imena.items(): fbx(o, i)

# --- картинки для инвентаря: прозрачный фон, один свет на всех ---
for o in bpy.data.objects: o.hide_render = True
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 256; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Standard"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
mir = bpy.data.worlds.new("m"); mir.use_nodes = True; mir.node_tree.nodes["Background"].inputs[0].default_value = (.55, .65, .8, 1); mir.node_tree.nodes["Background"].inputs[1].default_value = .55; sc.world = mir
kam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(kam); sc.camera = kam; kam.data.type = "ORTHO"; kam.data.clip_end = 1000
lam = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); sc.collection.objects.link(lam); lam.data.energy = 3.2; lam.data.angle = .3


def znak(imya, obs, ugol, naklon):
    """Снимает вещи так, чтобы они заняли весь кадр"""
    for o in obs: o.hide_render = False; o.hide_set(False)
    bpy.context.view_layer.update()
    n = Vector((math.sin(ugol) * math.cos(naklon), -math.cos(ugol) * math.cos(naklon), math.sin(naklon)))
    q = (-n).to_track_quat("-Z", "Y"); kam.rotation_euler = q.to_euler(); iq = q.inverted()
    dg = bpy.context.evaluated_depsgraph_get(); P = [iq @ (o.matrix_world @ v.co) for o in obs for v in o.evaluated_get(dg).data.vertices]
    a = [min(p[i] for p in P) for i in range(3)]; b = [max(p[i] for p in P) for i in range(3)]
    R = max(b[0] - a[0], b[1] - a[1]); kam.data.ortho_scale = R * 1.10
    kam.location = q @ Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[2] + R)); lam.rotation_euler = (q @ Vector((-.5, .75, .9))).to_track_quat("Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, imya + ".png"); bpy.ops.render.render(write_still=True)
    for o in obs: o.hide_render = True


znak("T_Znak_Pirozhok", [PIR], .6, .75)
znak("T_Znak_Kurtka", [bpy.data.objects["Kurtka_1_" + n] for n in ("telo", "rukav_L", "rukav_R", "kap_snyat")], .0, .12)
TAR.hide_render = False
print("GOTOVO", {o.name: [len(o.data.polygons), [round(x, 1) for x in o.dimensions]] for o in (PIR, KUS, TAR)})
