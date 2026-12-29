# Задание с генератором: фильтр, лампа и звуки. Всё своё.
# blender -b --factory-startup -P blender/generator/generator.py -- ПАПКА
# Пишет SM_Filtr.fbx, SM_Lampa_generatora.fbx, S_Generator_pusk.wav, S_Generator.wav. Имя материала здесь = MI_Korabl_<имя> в Unreal.
import bpy, bmesh, sys, os, math, wave
import numpy as np
from mathutils import Matrix
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)


def cil(r1, r2, z1, z2, mat, n=28):
    return r1, r2, z1, z2, mat, n


# сантиметры, начало координат внизу посередине
MODELI = {
    "SM_Filtr": [cil(4.6, 4.6, 0, 1.4, "Metall"), cil(4.1, 4.1, 1.4, 10.2, "Belyy")] + [cil(4.5, 4.5, 2.2 + i * 1.6, 2.9 + i * 1.6, "Oranzhevyy") for i in range(5)]
                + [cil(4.6, 4.3, 10.2, 11.4, "Metall"), cil(1.6, 1.6, 11.4, 13, "Nerzhaveyka", 6)],
    "SM_Lampa_generatora": [cil(4, 4, 0, 2, "Metall"), cil(3, 3, 2, 5, "Lampa"), cil(3, 1.2, 5, 7, "Lampa")],
}
for imya, chasti in MODELI.items():
    bm, mats = bmesh.new(), []
    for r1, r2, z1, z2, mat, n in chasti:
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=z2 - z1)
        bmesh.ops.translate(t, vec=(0, 0, (z1 + z2) / 2), verts=t.verts)
        if mat not in mats:
            mats.append(mat)
        for f in t.faces:
            f.material_index, f.smooth = mats.index(mat), len(f.verts) == 4 and n > 6
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        bm.from_mesh(me)
    bmesh.ops.scale(bm, vec=(.01, .01, .01), verts=bm.verts)
    me = bpy.data.meshes.new(imya)
    bm.to_mesh(me)
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.uv_layers.new(name="UVMap")
    o = bpy.data.objects.new(imya, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, imya + ".fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")

# --- звук: дизель это частые мягкие удары, гул и немного шума ---
SR = 44100
rnd = np.random.default_rng(7)


def shum(n, f1, f2):        # шум в полосе частот, начало и конец сходятся
    s = np.fft.rfft(rnd.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    s *= np.exp(-((np.log(np.maximum(f, 1)) - math.log(math.sqrt(f1 * f2))) / math.log(f2 / f1)) ** 2 * 2)
    x = np.fft.irfft(s, n)
    return x / np.abs(x).max()


def motor(faza, n):         # faza: сколько ударов прошло к этому мгновению
    u = faza % 1
    udar = np.exp(-u * 7) * np.sin(2 * math.pi * u * 2.2)
    cil4 = 1 + .22 * np.sin(2 * math.pi * faza / 4) + .10 * np.sin(2 * math.pi * faza / 2 + 1)
    gul = .45 * np.sin(2 * math.pi * faza) + .25 * np.sin(4 * math.pi * faza + .6) + .12 * np.sin(8 * math.pi * faza)
    return udar * cil4 * .9 + gul * .6 + shum(n, 300, 2500) * (.10 + .22 * np.exp(-u * 9)) + shum(n, 60, 180) * .2


def zapis(imya, x, gromko):
    x = np.tanh(x * 1.1)
    x = x / np.abs(x).max() * gromko
    with wave.open(os.path.join(OUT, imya + ".wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


CH = 27                     # ударов в секунду на ходу
n = SR * 4                  # 108 ударов, делится на 4: круг без щелчка
zapis("S_Generator", motor(np.arange(n) / SR * CH, n), .6)
n = int(SR * 4.2)           # стартер, первые вспышки, разгон, плавный уход под круг
t = np.arange(n) / SR
ch = np.interp(t, [0, .25, 1.3, 1.6, 2.3, 2.8, 4.2], [2, 7, 8, 13, 31, CH, CH])
faza = np.cumsum(ch) / SR
starter = np.sin(2 * math.pi * np.cumsum(ch * 23) / SR) * .22 * np.interp(t, [0, .1, 1.5, 1.75], [0, 1, 1, 0])
x = motor(faza, n) * np.interp(t, [0, .2, 1.3, 1.65, 2.3, 3.2, 4.2], [0, .3, .4, .8, 1.1, 1, 0]) + starter
zapis("S_Generator_pusk", x, .7)
print("GOTOVO")
