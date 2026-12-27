"""Половник кока твёрдый и висит поверх фартука.
blender -b --factory-startup -P skripty/polovnik.py -- ПАПКА  (там SK_Povar_do.fbx из игры)"""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import sys, os
IE = os.path.abspath(sys.argv[sys.argv.index("--") + 1]) + "/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01
bpy.ops.import_scene.fbx(filepath=IE + "SK_Povar_do.fbx"); O = next(o for o in bpy.data.objects if o.type == "MESH"); SK = next(o for o in bpy.data.objects if o.type == "ARMATURE")
M = np.array(O.matrix_world); P = np.array([v.co[:] for v in O.data.vertices]) @ M[:3, :3].T + M[:3, 3]; MAS = 100 if abs(P).max() < 5 else 1; P *= MAS; GN = [g.name for g in O.vertex_groups]
sek = lambda n: np.unique([v for p in O.data.polygons if n in O.data.materials[p.material_index].name for v in p.vertices])
lo, fa = sek("cherpak"), sek("Fartuk"); fs = set(fa.tolist())
def dolya(q, k=40):
    kd = KDTree(len(fa)); [kd.insert(P[i], a) for a, i in enumerate(fa)]; kd.balance(); w = {}
    for _, a, _ in kd.find_n(q, k):
        for e in O.data.vertices[fa[a]].groups: w[GN[e.group]] = w.get(GN[e.group], 0) + e.weight / k
    return w
Q = P[lo]; top = Q[np.argmax(Q[:, 2])].copy(); top[2] = 106.; c = Q.mean(0); c[2] = 0
for z in (100, 94, 88, 82, 76): print("DOLYA", z, {a: round(b, 2) for a, b in dolya((c[0], c[1], z)).items() if b > .02})
nz = np.array([top[0], top[1] - 2., 0]); nz /= np.linalg.norm(nz); osn = np.cross([0, 0, 1], nz)     # наружу от тела и ось наклона
R = (Q - Q[np.argmax(Q[:, 2])]) * .78
t = BVHTree.FromPolygons([Vector(p) for p in P], [p.vertices[:] for p in O.data.polygons if all(v in fs for v in p.vertices)])
def zazor(N):          # расстояние от фартука наружу, см
    m = []
    for q in N[N[:, 2] < 103]:
        h = t.ray_cast(Vector(q + nz * 25), Vector(-nz), 60); m.append(np.dot(q - np.array(h[0]), nz) if h[0] else 9)
    return min(m)
best = None
for g in np.arange(0, 35, 1.):
    for vid in np.arange(0, 3.1, .5):
        N = R @ np.array(Matrix.Rotation(math.radians(-g), 3, Vector(osn))).T + top + nz * vid; z = zazor(N)
        if z >= .8 and (best is None or g + vid * 6 < best[0]): best = (g + vid * 6, g, vid, z, N)
print("NAHYL", best[:4], best[4].min(0).round(1), best[4].max(0).round(1)); N = best[4]
w = dolya(N[np.argmin(N[:, 2])] * [1, 1, 0] + [0, 0, 90.]); w = {a: b for a, b in w.items() if b > .03}; s = sum(w.values()); print("VAHY", w)
L = (N / MAS - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
for a, i in enumerate(lo):
    O.data.vertices[i].co = L[a]
    for g in list(O.data.vertices[i].groups): O.vertex_groups[g.group].remove([int(i)])
    for k, x in w.items(): O.vertex_groups[k].add([int(i)], x / s, "REPLACE")
bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in (O, SK)]; bpy.context.view_layer.objects.active = O; mw = SK.matrix_world.copy(); SK.parent = None; SK.matrix_world = mw
bpy.ops.export_scene.fbx(filepath=IE + "SK_Povar.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", use_tspace=True, use_mesh_modifiers=False, armature_nodetype="NULL")
