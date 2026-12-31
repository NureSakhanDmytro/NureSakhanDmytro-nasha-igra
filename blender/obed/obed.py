# Обед в столовой: миска, борщ со сметаной, хлеб, ложка, звон ложки и корабельный колокол, которым повар зовёт есть. Всё своё.
# blender -b --factory-startup -P blender/obed/obed.py -- ПАПКА
# Пишет FBX, звуки WAV и картинку obed.png для проверки. Имя материала здесь: Belyy и Nerzhaveyka это MI_Korabl_<имя>, остальные MI_<имя> в Vyzhivanie/Golod.
# Сантиметры, оси Unreal: X вдоль стола, Y поперёк, Z вверх. Начало координат миски на столе, ложки в точке, где её держат пальцы.
import bpy, bmesh, sys, os, math, wave, random
import numpy as np
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
random.seed(4)
C = {"Belyy": (.8, .8, .77), "Nerzhaveyka": (.55, .56, .58), "Borshch": (.30, .012, .010), "Smetana": (.85, .82, .74), "Ukrop": (.05, .20, .02), "Khleb": (.42, .24, .10), "Khleb_korka": (.13, .055, .018)}


class M:
    def __init__(s): s.bm, s.mats = bmesh.new(), []
    def mat(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def grani(s, kol, mat, n, zamknut=False):
        "Стенки между кольцами точек"
        i = s.mat(mat)
        for a, b in zip(kol, kol[1:]):
            for j in range(n if not zamknut else n):
                f = s.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])); f.material_index, f.smooth = i, True
    def tokar(s, prof, mat, n=40, c=(0, 0, 0)):
        "Тело вращения по профилю (радиус, высота)"
        kol = [[s.bm.verts.new((c[0] + r * math.cos(math.tau * j / n), c[1] + r * math.sin(math.tau * j / n), c[2] + z)) for j in range(n)] for r, z in prof]
        s.grani(kol, mat, n)
        for k in (kol[0], kol[-1]): f = s.bm.faces.new(k); f.material_index, f.smooth = s.mat(mat), True
    def sech(s, spisok, mat, n=12):
        "Труба из овальных сечений (центр, полуширина, полутолщина, наклон вдоль X)"
        kol = []
        for (x, y, z), w, h in spisok: kol.append([s.bm.verts.new((x, y + w * math.cos(math.tau * j / n), z + h * math.sin(math.tau * j / n))) for j in range(n)])
        s.grani(kol, mat, n)
        for k in (kol[0], kol[-1]): f = s.bm.faces.new(k); f.material_index = s.mat(mat)
    def sohranit(s, imya):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        for v in s.bm.verts: v.co = Vector((v.co.x, -v.co.y, v.co.z)) / 100
        bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(imya); s.bm.to_mesh(me)
        for m in s.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.uv_layers.new(name="UVMap"); o = bpy.data.objects.new(imya, me); bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.01); bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, imya + ".fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        return o


# миска: стенка с толщиной, снаружи и внутри
m = M(); m.tokar([(4.6, 0), (5, .3), (5.2, .9), (8, 2.6), (10, 5), (10.6, 7), (10.3, 7.3), (9.9, 7), (9.3, 5.1), (7.4, 3.1), (4.6, 1.8), (.3, 1.5)], "Belyy"); m.sohranit("SM_Miska")
# борщ: чуть выпуклая гладь у краёв, сметана, укроп. Высота 0 это его поверхность, Blueprint опускает его, пока герой ест
m = M(); m.tokar([(9.35, 0), (9.0, .10), (6, .05), (.2, .05)], "Borshch")
m.tokar([(2.9, 0), (2.7, .5), (1.9, .85), (1.2, 1.1), (.5, 1.5), (.1, 1.6)], "Smetana", 18, (1.6, .9, 0))
for i in range(46):
    a, r = random.uniform(0, math.tau), 8.3 * math.sqrt(random.random()); x, y = r * math.cos(a), r * math.sin(a)
    z = .9 if math.hypot(x - 1.6, y - .9) < 2 else .16
    b, d = random.uniform(0, math.tau), random.uniform(.35, .75); u, v = Vector((math.cos(b), math.sin(b), 0)) * d, Vector((-math.sin(b), math.cos(b), 0)) * .16
    p = Vector((x, y, z)); f = m.bm.faces.new([m.bm.verts.new(p + q) for q in (u + v, v - u, -u - v, u - v)]); f.material_index = m.mat("Ukrop")
m.sohranit("SM_Borshch")
# два ломтя чёрного хлеба
m = M()
for k, (x, y, z, pov) in enumerate(((0, 0, 0, .15), (1.2, .8, 1.75, -.35))):
    ob = [(-5, -4), (5, -4), (5.3, 0), (4.6, 3.2), (2.5, 4.6), (0, 5), (-2.5, 4.6), (-4.6, 3.2), (-5.3, 0)]
    def t(q, zz, s): c, sn = math.cos(pov), math.sin(pov); return m.bm.verts.new((x + (q[0] * c - q[1] * sn) * s, y + (q[0] * sn + q[1] * c) * s, z + zz))
    kol = [[t(q, 0, .93) for q in ob], [t(q, .15, 1) for q in ob], [t(q, 1.45, 1) for q in ob], [t(q, 1.6, .93) for q in ob]]
    m.grani(kol, "Khleb_korka", len(ob))
    for c_ in (kol[0], kol[-1]): f = m.bm.faces.new(c_); f.material_index = m.mat("Khleb")
m.sohranit("SM_Khleb")
# ложка: черпак в сторону +X, пальцы держат её в нуле
m = M(); m.sech([((-6, 0, .2), .75, .12), ((-5.2, 0, .2), .9, .14), ((0, 0, 0), .42, .16), ((6, 0, -.2), .32, .2), ((8.2, 0, -.5), .5, .16), ((9.2, 0, -.9), 1.35, .14), ((10.8, 0, -1.15), 1.95, .14), ((12.4, 0, -1.0), 1.7, .13), ((13.4, 0, -.6), .7, .1)], "Nerzhaveyka"); m.sohranit("SM_Lozhka")

# --- звуки ---
SR = 44100


def zvuk(imya, a, gromko):
    a = np.asarray(a); a = a / np.abs(a).max() * gromko
    with wave.open(os.path.join(OUT, imya + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype("<i2").tobytes())


def zvon(dl, f0, chast, gasnet):
    t = np.arange(int(dl * SR)) / SR
    return sum(g * np.sin(math.tau * f0 * k * t) * np.exp(-t * gasnet * (.5 + .5 * k)) for k, g in chast) * np.minimum(1, t / .002)


zvuk("S_Lozhka", zvon(.5, 2350, ((1, 1), (1.52, .5), (2.61, .35), (3.9, .15)), 16), .35)
KOL = ((.5, .55), (1, 1), (1.19, .55), (1.5, .35), (2, .6), (2.74, .3), (3.76, .16), (5.1, .07))
u = zvon(3.2, 830, KOL, 1.9); s = np.zeros(int(3.9 * SR)); s[:len(u)] += u; i = int(.38 * SR); s[i:i + len(u)] += .9 * u
zvuk("S_Kolokol", s * np.minimum(1, (len(s) - np.arange(len(s))) / (.4 * SR)), .6)

# --- картинка для проверки ---
for n, c in C.items():
    b = bpy.data.materials[n]; b.use_nodes = True; q = b.node_tree.nodes["Principled BSDF"].inputs; q["Base Color"].default_value = (*c, 1); q["Roughness"].default_value = .3 if n in ("Borshch", "Belyy") else .6; q["Metallic"].default_value = float(n == "Nerzhaveyka")
O = bpy.data.objects; O["SM_Borshch"].location.z = .058; O["SM_Khleb"].location = (-.17, .02, 0); O["SM_Lozhka"].location = (.17, 0, .015); O["SM_Lozhka"].rotation_euler[2] = 1.4
bpy.ops.mesh.primitive_plane_add(size=3); sc = bpy.context.scene
c = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(c); c.location = (.25, -.55, .5); c.rotation_euler = (Vector((0, 0, .02)) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = 50; sc.camera = c
l = bpy.data.objects.new("s", bpy.data.lights.new("s", "AREA")); sc.collection.objects.link(l); l.location = (-.6, .5, 1.2); l.data.energy = 18; l.data.size = .6; l.rotation_euler = (-l.location).to_track_quat("-Z", "Y").to_euler()
sc.render.resolution_x, sc.render.resolution_y = 900, 600; sc.render.filepath = os.path.join(OUT, "obed.png"); sc.view_settings.view_transform = "Standard"; bpy.ops.render.render(write_still=True)
print("GOTOVO")
