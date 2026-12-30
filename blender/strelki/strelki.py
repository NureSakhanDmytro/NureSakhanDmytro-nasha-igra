# Стрелка на полу, которая ведёт героя к цели. Своя модель: светлый уголок на тёмной подложке, чтобы его было видно и на снегу, и на тёмном полу.
# Запуск: blender -b --factory-startup --python strelki.py -- ПАПКА
# Пишет SM_Strelka_puti.fbx. Остриё смотрит вдоль +X. Размеры в метрах.
import bpy, os, sys
OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)


def ugolok(s, d, t, niz, verh, sdvig):
    """Уголок «>»: половина ширины, вынос острия, ширина полосы, высота низа и верха, сдвиг вперёд."""
    kontur = [(d / 2 + sdvig, 0), (-d / 2 + sdvig, s), (-d / 2 - t + sdvig, s), (d / 2 - t + sdvig, 0), (-d / 2 - t + sdvig, -s), (-d / 2 + sdvig, -s)]
    n = len(kontur)
    v = [(x, y, niz) for x, y in kontur] + [(x, y, verh) for x, y in kontur]
    # Уголок невыпуклый, поэтому низ и верх из двух четырёхугольников
    f = [(6, 7, 8, 9), (6, 9, 10, 11), (3, 2, 1, 0), (5, 4, 3, 0)] + [((i + 1) % n, (i + 1) % n + n, i + n, i) for i in range(n)]
    return v, f


v1, f1 = ugolok(.25, .26, .17, .0, .012, .025)
v2, f2 = ugolok(.21, .218, .105, .012, .03, .0)
mesh = bpy.data.meshes.new("SM_Strelka_puti")
mesh.from_pydata(v1 + v2, [], f1 + [tuple(i + len(v1) for i in f) for f in f2])
for imya in ("Podlozhka", "Strelka"):
    mesh.materials.append(bpy.data.materials.new(imya))
for i, p in enumerate(mesh.polygons):
    p.material_index = 0 if i < len(f1) else 1
mesh.uv_layers.new()
o = bpy.data.objects.new("SM_Strelka_puti", mesh)
bpy.context.collection.objects.link(o)
bpy.context.view_layer.objects.active = o
o.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "SM_Strelka_puti.fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
