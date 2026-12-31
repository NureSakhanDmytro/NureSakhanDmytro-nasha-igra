# Груз на палубе: ящики, рымы и верёвки в двух видах, свободная и затянутая. Всё своё.
# blender -b --factory-startup -P blender/gruz/gruz.py -- ПАПКА
# Пишет FBX, звуки WAV и картинку gruz.png для проверки. Имя материала здесь = MI_Korabl_<имя> в Unreal.
# Сантиметры, оси Unreal: X вдоль груза, Y поперёк, Z вверх. Начало координат каждой модели на палубе.
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)      # убрать куб, лампу и камеру из новой сцены

YA = 62                     # сторона ящика
W, H = YA, 2 * YA + 2       # половина ширины груза (два ящика) и его высота (два яруса)
RYM = W + 34                # где на палубе рым


class M:
    def __init__(s): s.bm, s.mats = bmesh.new(), []
    def dob(s, t, mat, smooth):
        if mat not in s.mats: s.mats.append(mat)
        for f in t.faces: f.material_index, f.smooth = s.mats.index(mat), smooth
        me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); s.bm.from_mesh(me)
    def box(s, a, b, mat, fas=.8):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        bmesh.ops.scale(t, vec=[q - p for p, q in zip(a, b)], verts=t.verts)
        bmesh.ops.bevel(t, geom=t.edges[:], offset=fas, segments=1, affect="EDGES")
        bmesh.ops.translate(t, vec=[(p + q) / 2 for p, q in zip(a, b)], verts=t.verts)
        s.dob(t, mat, False)
    def truba(s, pts, r, mat, n=8, zamknut=False, vitok=0):
        "Труба по точкам; vitok делает поверхность витой, как у верёвки"
        pts = [Vector(p) for p in pts]; k = len(pts); t = bmesh.new(); kol = []
        up = None
        for i, p in enumerate(pts):
            d = (pts[(i + 1) % k] - pts[i - 1]) if zamknut else (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)])
            d.normalize()
            if up is None: up = d.orthogonal().normalized()
            up = (up - d * up.dot(d)).normalized(); bok = d.cross(up)
            kol.append([t.verts.new(p + (up * math.cos(a) + bok * math.sin(a)) * r * (1 + (.16 * math.cos(3 * a + i * vitok) if vitok else 0)))
                        for a in (math.tau * j / n for j in range(n))])
        for i in range(k if zamknut else k - 1):
            a, b = kol[i], kol[(i + 1) % k]
            for j in range(n): t.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
        if not zamknut: t.faces.new(kol[0][::-1]); t.faces.new(kol[-1])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        s.dob(t, mat, True)
    def sohranit(s, imya):
        for v in s.bm.verts: v.co = Vector((v.co.x, -v.co.y, v.co.z)) / 100
        bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(imya); s.bm.to_mesh(me)
        for m in s.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.uv_layers.new(name="UVMap")
        o = bpy.data.objects.new(imya, me); bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.01); bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, imya + ".fbx"), use_selection=True, object_types={"MESH"},
                                 axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
        return o


def gladko(pts, shag=3.0):
    "Кривая Катмулла-Рома через точки, шаг в сантиметрах"
    p = [Vector(q) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        n = max(2, int((p[i + 1] - p[i]).length / shag))
        for j in range(n):
            t = j / n
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t
                             + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return out + [p[-2]]


def lomano(pts, shag=3.0):
    out = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length / shag)); out += [a.lerp(b, j / n) for j in range(n)]
    return out + [Vector(pts[-1])]


# ящик: доски со щелями, рамка и косая планка
def yashchik(imya, metka):
    m = M(); h = YA / 2 - .5
    m.box((-h + 2, -h + 2, 1), (h - 2, h - 2, YA - 2), "Derevo", .3)
    for i in range(5):
        z1 = 1 + i * 12; z2 = z1 + 11.2
        for sg in (1, -1):
            m.box((-h, min(sg * (h - 2), sg * h), z1), (h, max(sg * (h - 2), sg * h), z2), "Derevo", .4)
            m.box((min(sg * (h - 2), sg * h), -h + 2, z1), (max(sg * (h - 2), sg * h), h - 2, z2), "Derevo", .4)
        m.box((-h, -h + i * 12.2, YA - 2.5), (h, -h + i * 12.2 + 11.6, YA - .5), "Derevo", .4)
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * (h - 4), sy * (h + .6)
            m.box((x - 4, y - .8, 0), (x + 4, y + .8, YA), "Derevo_svet", .3)
            x, y = sx * (h + .6), sy * (h - 4)
            m.box((x - .8, y - 4, 0), (x + .8, y + 4, YA), "Derevo_svet", .3)
    if metka:               # белая наклейка, чтобы ящик с кофе отличался
        for sg in (1, -1): m.box((-13, sg * h - .9, 20), (13, sg * h + .9, 40), "Belyy", .2); m.box((-9, sg * h - 1.2, 27), (9, sg * h + 1.2, 33), "Korpus_krasnyy", .2)
    return m.sohranit(imya)


yashchik("SM_Gruz_yashchik", False)
yashchik("SM_Gruz_yashchik_kofe", True)

# рым: пластина и кольцо, к нему привязана верёвка
m = M(); m.box((-9, -9, 0), (9, 9, 1.6), "Metall", .4)
for x in (-6, 6):
    for y in (-6, 6): m.box((x - 1.2, y - 1.2, 1.4), (x + 1.2, y + 1.2, 2.6), "Metall", .3)
m.truba([(0, 5.5 * math.cos(a), 6.5 + 5.5 * math.sin(a)) for a in (math.tau * i / 24 for i in range(24))], 1.2, "Metall", 8, True)
m.sohranit("SM_Gruz_rym")


def uzel(m, y, z):          # пара витков у кольца
    for k in range(3): m.truba([(4 * math.cos(a), y + 2.2 * math.sin(a), z + 2 + k * 3.1) for a in (math.tau * i / 14 for i in range(14))], 1.5, "Kanat", 7, True)


R, Z0 = 1.9, 11
# затянутая: прямо от рыма к верхнему ребру, через верх и вниз
m = M(); e = 2.4
m.truba(lomano([(0, -RYM, Z0), (0, -W - e, H - 2), (0, -W + 2, H + e), (0, W - 2, H + e), (0, W + e, H - 2), (0, RYM, Z0)], 2.2), R, "Kanat", 9, vitok=.9)
for s in (1, -1): uzel(m, s * RYM, Z0 - 2)
m.sohranit("SM_Gruz_verevka_tugaya")
# свободная: сползла, провисла, у ближнего рыма лежит петля
m = M()
m.truba(gladko([(0, -RYM, Z0), (5, -RYM - 9, 4), (15, -RYM - 2, 3), (13, -W - 13, 17), (7, -W - 9, 60), (3, -W - 7, H - 14), (0, -W + 7, H + 3.2), (-5, -W * .4, H + 3),
                (4, W * .3, H + 3), (-3, W - 6, H + 3.4), (-6, W + 8, H - 16), (-12, W + 14, 55), (-20, W + 15, 14), (-17, RYM + 8, 3), (3, RYM + 22, 2.5),
                (21, RYM + 11, 2.5), (15, RYM - 7, 3), (-1, RYM - 3, 6), (0, RYM, Z0)], 2.2), R, "Kanat", 9, vitok=.9)
for s in (1, -1): uzel(m, s * RYM, Z0 - 2)
m.sohranit("SM_Gruz_verevka_svobodnaya")

# --- картинка для проверки: слева всё свободно, справа затянуто ---
C = {"Derevo": (.23, .12, .05), "Derevo_svet": (.42, .26, .12), "Belyy": (.8, .8, .78), "Korpus_krasnyy": (.5, .04, .03), "Metall": (.3, .31, .33), "Kanat": (.62, .5, .3)}
for n, c in C.items():
    b = bpy.data.materials[n]; b.use_nodes = True; b.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
obr = {o.name: o for o in list(bpy.context.scene.collection.objects) if o.name.startswith("SM_")}
for o in obr.values(): o.hide_render = True


def stavit(imya, x, y, z, yaw=0):
    o = bpy.data.objects.new("k", obr[imya].data); o.location = (x / 100, -y / 100, z / 100); o.rotation_euler[2] = -math.radians(yaw); bpy.context.scene.collection.objects.link(o)


for x0, sv in ((-170, 1), (170, 0)):
    for i in (-1, 0, 1):
        for j in (0, 1):
            for k in (0, 1):
                d = sv * (1 if (i + j + k) % 2 else -1)
                stavit("SM_Gruz_yashchik_kofe" if (i, j, k) == (0, 1, 1) else "SM_Gruz_yashchik", x0 + i * (YA + 1.5), (j - .5) * (YA + 1), k * (YA + 1), d * 4)
        stavit("SM_Gruz_verevka_svobodnaya" if sv else "SM_Gruz_verevka_tugaya", x0 + i * (YA + 1.5), 0, 0)
        for s in (1, -1): stavit("SM_Gruz_rym", x0 + i * (YA + 1.5), s * RYM, 0)
bpy.ops.mesh.primitive_plane_add(size=20)
sc = bpy.context.scene

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (2.4, -7.2, 4.2); cam.rotation_euler = (Vector((0, 0, .5)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 40
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.7, .3, .5); sc.collection.objects.link(sun)
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
if bg: bg.inputs[0].default_value = (.5, .6, .7, 1); bg.inputs[1].default_value = .6
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.render.resolution_x, sc.render.resolution_y = 1400, 760
sc.render.filepath = os.path.join(OUT, "gruz.png"); bpy.ops.render.render(write_still=True)

# --- звуки: ящики скребут и скрипят по палубе, верёвка затягивается ---
import wave
import numpy as np
SR = 44100
rnd = np.random.default_rng(5)


def shum(n, f1, f2):
    s = np.fft.rfft(rnd.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    s *= np.exp(-((np.log(np.maximum(f, 1)) - math.log(math.sqrt(f1 * f2))) / math.log(f2 / f1)) ** 2 * 2)
    x = np.fft.irfft(s, n); return x / np.abs(x).max()


def skrip(n, f0, f1, chast):    # дерево трётся рывками: частые щелчки возбуждают доску
    t = np.arange(n) / SR; k = np.zeros(n); p = 0.0
    while p < n / SR:
        k[int(p * SR)] = rnd.uniform(.5, 1); p += rnd.uniform(.75, 1.25) / np.interp(p, [0, n / SR], chast)
    m = int(.05 * SR); u = np.arange(m) / SR; f = (f0 + f1) / 2
    otklik = np.exp(-u * 70) * (np.sin(math.tau * f0 * u) + .6 * np.sin(math.tau * f1 * u) + .3 * np.sin(math.tau * f * 2.7 * u))
    x = np.convolve(k, otklik)[:n]; return x / np.abs(x).max()


def stuk(n, gde, sila):
    t = np.arange(n) / SR - gde; d = np.maximum(t, 0)
    return (t > 0) * sila * (np.exp(-d * 28) * np.sin(math.tau * 92 * d) + .5 * np.exp(-d * 60) * np.sin(math.tau * 215 * d))


def zapis(imya, x, gromko):
    kr = int(.01 * SR); x[:kr] *= np.linspace(0, 1, kr); x[-kr * 4:] *= np.linspace(1, 0, kr * 4)
    x = np.tanh(x * 1.1); x = x / np.abs(x).max() * gromko
    with wave.open(os.path.join(OUT, imya + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())


n = int(1.5 * SR); t = np.arange(n) / SR
ogib = np.interp(t, [0, .25, .8, 1.2, 1.5], [0, .8, 1, .4, 0])
zapis("S_Gruz_skrip", (shum(n, 150, 900) * .55 + skrip(n, 310, 540, [45, 26]) * .6) * ogib + stuk(n, 1.12, .8), .55)
n = int(.9 * SR); t = np.arange(n) / SR
zapis("S_Gruz_zatyanut", skrip(n, 620, 980, [35, 120]) * np.interp(t, [0, .1, .5, .56, .9], [0, .7, .9, 0, 0]) + shum(n, 700, 3000) * .25 * np.interp(t, [0, .4, .55, .9], [.2, 1, 0, 0]) + stuk(n, .55, 1.1), .7)
print("GOTOVO")
