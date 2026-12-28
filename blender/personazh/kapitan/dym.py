# Дым из трубки капитана для игры: сетка из трёх скрещённых лент и бесшовная картинка шума.
# Из папки blender/personazh: blender -b --factory-startup -P kapitan/dym.py -- kapitan/fbx
# Ноль сетки в чаше трубки, дым идёт вверх по Z. Цвет вершин: R плотность, G высота от 0 до 1 (чем выше, тем сильнее качает).
import bpy, math, os, sys
import numpy as np
OUT = os.path.abspath(sys.argv[-1])      # иначе Блендер сохраняет картинку в корень диска
os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system, sc.unit_settings.scale_length = "METRIC", .01
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
VYS, NZ, NX = 60., 32, 7                                       # высота дыма в сантиметрах
z, x = np.linspace(0, 1, NZ), np.linspace(-1, 1, NX)
V, F, U, C = [], [], [], []
for i in range(3):
    a = i * math.pi / 3 + z * .8
    sh = .9 + 9 * z ** .9
    P = np.stack([sh[:, None] * x * np.cos(a)[:, None], sh[:, None] * x * np.sin(a)[:, None], np.repeat(VYS * z[:, None], NX, 1)], -1)
    b = i * NZ * NX
    V.append(P.reshape(-1, 3))
    F += [(b + r * NX + c, b + r * NX + c + 1, b + (r + 1) * NX + c + 1, b + (r + 1) * NX + c) for r in range(NZ - 1) for c in range(NX - 1)]
    U.append(np.stack(np.broadcast_arrays(x[None] * .5 + .5 + i * .37, z[:, None]), -1).reshape(-1, 2))
    pl = (1 - x ** 2)[None] ** 1.3 * (st(z, 0, .04) * (1 - st(z, .25, 1)))[:, None]
    C.append(np.stack(np.broadcast_arrays(pl, z[:, None], 0., 1.), -1).reshape(-1, 4))
V, U, C = map(np.concatenate, (V, U, C))
me = bpy.data.meshes.new("SM_Kapitan_dym")
me.from_pydata(V.tolist(), [], F)
o = bpy.data.objects.new(me.name, me)
sc.collection.objects.link(o)
lv = np.empty(len(me.loops), int)
me.loops.foreach_get("vertex_index", lv)
me.uv_layers.new(name="UVMap").data.foreach_set("uv", U[lv].astype(np.float32).ravel())
me.color_attributes.new("Cvet", "FLOAT_COLOR", "POINT").data.foreach_set("color", C.astype(np.float32).ravel())
me.materials.append(bpy.data.materials.new("M_Dym_trubki"))
o.select_set(True)
bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SM_Kapitan_dym.fbx"), use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", colors_type="LINEAR")

# бесшовные клубы: сумма случайных волн, вытянутых вверх, координаты слегка закручены
n = 256
yy, xx = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing="ij")


def volny(xx, yy, sila, lo, hi):
    s = np.zeros_like(xx)
    for kx in range(-hi, hi + 1):
        for ky in range(0, hi // 2 + 1):
            k = math.hypot(kx, 2 * ky)
            if lo <= k <= hi:
                s += R.normal() * k ** -sila * np.cos(2 * math.pi * (kx * xx + ky * yy) + R.uniform(0, 6.28))
    return s / s.std()


wx, wy = volny(xx, yy, 1.5, 1, 4) * .05, volny(xx, yy, 1.5, 1, 4) * .05
s = volny(xx + wx, yy + wy, 1.4, 2, 14)
s = st(1 - abs(s) * .75, -.1, 1)                              # тонкие завитки
im = bpy.data.images.new("T_Dym_trubki", n, n)
im.colorspace_settings.name = "Non-Color"
im.pixels.foreach_set(np.stack([s, s, s, np.ones_like(s)], -1).astype(np.float32).ravel())
im.filepath_raw, im.file_format = os.path.join(OUT, "T_Dym_trubki.png"), "PNG"
im.save()
print("DYM", len(F) * 2, "treugolnikov")
