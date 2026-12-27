# Вещи, которые экипаж держит в руках за делом: лопатка, нож, ключ, молоток, ветромер, планшетка. Размеры в сантиметрах.
# blender -b --factory-startup -P skripty/veshchi_dela.py -- ПАПКА
# Начало координат в кулаке, вещь торчит вдоль +X, верх +Z. Имя материала здесь = MI_Korabl_<имя> в Unreal.
import bpy, bmesh, sys, os, math
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)


def brusok(x1, x2, y1, y2, z1, z2, mat, r=0, faska=0):
    return ("b", (x1, x2, y1, y2, z1, z2), mat, r, faska)


def cil(p, q, r, mat, r2=None):
    return ("c", (p, q, r, r2 or r), mat, 0, 0)


VESHCHI = {
    "SM_Lopatka": [cil((-6, 0, 0), (22, 0, 0), 1.0, "Derevo_svet"), brusok(20, 31, -3.4, 3.4, -.5, .5, "Derevo_svet", 0, .4)],
    "SM_Nozh": [brusok(-6, 6, -1.0, 1.0, -1.5, 1.5, "Chernyy", 0, .5), brusok(6, 27, -.2, .2, -3.2, 1.4, "Nerzhaveyka")],
    "SM_Klyuch": [brusok(-7, 24, -.7, .7, -1.5, 1.5, "Nerzhaveyka", 0, .5), brusok(23, 27, -1, 1, -4, 4, "Nerzhaveyka", 0, .5), brusok(26, 31, -1, 1, 1.8, 4, "Nerzhaveyka", 0, .4), brusok(26, 31, -1, 1, -4, -1.8, "Nerzhaveyka", 0, .4)],
    "SM_Molotok": [cil((-7, 0, 0), (24, 0, 0), 1.3, "Derevo"), cil((24, 0, -7), (24, 0, 6), 2.3, "Bort_temnyy")],
    "SM_Vetromer": [cil((-7, 0, 0), (8, 0, 0), 1.4, "Chernyy"), brusok(8, 17, -3, 3, -1.2, 1.2, "Belyy", 0, .5), cil((17, 0, 0), (24, 0, 0), .6, "Nerzhaveyka"),
                    cil((24, -8, 0), (24, 8, 0), .4, "Nerzhaveyka"), cil((24, 0, -8), (24, 0, 8), .4, "Nerzhaveyka")]
                   + [cil((22.2, y, z), (25.8, y, z), 2.4, "Chernyy") for y, z in ((-8, 0), (8, 0), (0, -8), (0, 8))],
    "SM_Planshet": [brusok(-15, 15, -11, 11, -.4, .4, "Derevo", 0, .3), brusok(-13.5, 11.5, -9.5, 9.5, .4, .7, "Belyy"), brusok(11, 14.5, -4, 4, .4, 1.6, "Nerzhaveyka", 0, .3)],
}
for imya, chasti in VESHCHI.items():
    bm, mats = bmesh.new(), []
    for vid, a, mat, _, fas in chasti:
        t = bmesh.new()
        if vid == "b":
            bmesh.ops.create_cube(t, size=1)
            bmesh.ops.transform(t, matrix=Matrix.Translation(((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, (a[4] + a[5]) / 2)) @ Matrix.Diagonal((a[1] - a[0], a[3] - a[2], a[5] - a[4], 1)), verts=t.verts)
            if fas:
                bmesh.ops.bevel(t, geom=t.edges[:], offset=fas, segments=2, affect="EDGES", profile=.6)
        else:
            p, q = Vector(a[0]), Vector(a[1])
            bmesh.ops.create_cone(t, cap_ends=True, segments=14, radius1=a[2], radius2=a[3], depth=(q - p).length)
            bmesh.ops.transform(t, matrix=Matrix.Translation((p + q) / 2) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4(), verts=t.verts)
        if mat not in mats:
            mats.append(mat)
        for f in t.faces:
            f.material_index = mats.index(mat)
        me = bpy.data.meshes.new("t")
        t.to_mesh(me)
        bm.from_mesh(me)
    for v in bm.verts:                      # оси Unreal: Y в другую сторону
        v.co = Vector((v.co.x, -v.co.y, v.co.z)) / 100
    me = bpy.data.meshes.new(imya)
    bm.to_mesh(me)
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    o = bpy.data.objects.new(imya, me)
    bpy.context.scene.collection.objects.link(o)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, imya + ".fbx"), use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
print("VESHCHI", list(VESHCHI))
