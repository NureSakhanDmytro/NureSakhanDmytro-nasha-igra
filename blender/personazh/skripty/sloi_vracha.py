"""Врач: свитер спрятан под халат, повязка сидит на рукаве.
blender -b --factory-startup -P skripty/sloi_vracha.py -- ПАПКА  (там SK_Vrach_1_do.fbx из игры и Vrach_1_klas_do.npz)"""
import bpy, numpy as np, os, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import sys, os
IE = os.path.abspath(sys.argv[sys.argv.index("--") + 1]) + "/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01
bpy.ops.import_scene.fbx(filepath=IE + "SK_Vrach_1_do.fbx"); O = next(o for o in bpy.data.objects if o.type == "MESH"); SK = next(o for o in bpy.data.objects if o.type == "ARMATURE")
M = np.array(O.matrix_world); n = len(O.data.vertices); Pl = np.array([v.co[:] for v in O.data.vertices]); P = Pl @ M[:3, :3].T + M[:3, 3]; MAS = 100 if abs(P).max() < 5 else 1; P *= MAS
z = np.load(IE + "Vrach_1_klas_do.npz"); K = z["K"]; NM = [str(x) for x in z["names"]]; assert len(K) == n and abs(z["P"] - P).max() < .01
# несколько точек приписано не той вещи: каждый цельный кусок сетки принадлежит вещи, которой в нём больше всего
key, par = {}, list(range(n))
def kor(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for i in range(n): par[kor(i)] = kor(key.setdefault(tuple((P[i] * 50).round()), i))
for p in O.data.polygons:
    for v in p.vertices[1:]: par[kor(v)] = kor(p.vertices[0])
Q_ = np.array([kor(i) for i in range(n)]); zm_ = 0
for q in np.unique(Q_):
    m = (Q_ == q) & (K >= 0); u, c = np.unique(K[m], return_counts=True)
    for a, b in zip(u, c):
        if b < 8 and b < c.max() * .2: K[m & (K == a)] = u[c.argmax()]; zm_ += b
print("VYPRAVLENO", zm_)
kl = lambda r: np.isin(K, [i for i, x in enumerate(NM) if re.search(r, x)]) & (K >= 0)
GN = [g.name for g in O.vertex_groups]; W = np.zeros((n, len(GN)))
for v in O.data.vertices:
    for e in v.groups: W[v.index, e.group] = e.weight
F = [p.vertices[:] for p in O.data.polygons]; kh = kl("khalat"); sv = kl("Sviter_2_tors|Kurtka_2_telo|Telo_tors"); po = kl("povyazka"); ruk = kl("Sviter_2_rukav|Kurtka_2_rukav")
def vahy(m, dzh, k, d):
    ix = np.nonzero(dzh)[0]; kd = KDTree(len(ix)); [kd.insert(P[i], a) for a, i in enumerate(ix)]; kd.balance()
    for i in np.nonzero(m)[0]:
        f = kd.find_n(P[i], k); w = 1 / (np.array([x[2] for x in f]) + d) ** 2; W[i] = (W[ix[[x[1] for x in f]]] * w[:, None]).sum(0) / w.sum()
def shtovkh(m, dzh, vid, far, znak):
    """Сдвигает вглубь, чтобы до поверхности было не меньше vid"""
    t = BVHTree.FromPolygons([Vector(p) for p in P], [f for f in F if dzh[list(f)].all()]); D = np.zeros((n, 3)); kk = 0
    for i in np.nonzero(m)[0]:
        c = Vector((0, float(np.clip(P[i, 1], -2, 4)), P[i, 2])) if znak < 0 else os_(P[i]); r = Vector(P[i]) - c; L = r.length
        if L < 2: continue
        r /= L; h = [t.ray_cast(c + r * a, r, 60)[3] for a in (.0,)]; h = h[0]
        if h is None: continue
        tsil = h - vid if znak < 0 else None
        if L > tsil: D[i] = np.array(r) * (tsil - L); kk += 1
    P[m] += D[m]; print("ZSUV", kk, "max", np.linalg.norm(D, axis=1).max().round(1))
# свитер и всё под ним движется вместе с халатом, на 1,6 см глубже; края сглажены
vahy(sv, kh & (P[:, 2] > 78), 60, 3.)
do = P.copy(); shtovkh(sv, kh, 1.6, 40, -1); d = P - do
ix = np.nonzero(sv)[0]; kd = KDTree(len(ix)); [kd.insert(do[i], a) for a, i in enumerate(ix)]; kd.balance(); D = np.linalg.norm(d, axis=1); ds = d.copy()
for i in ix:
    f = kd.find_n(do[i], 40); j = ix[[x[1] for x in f]]; w = np.exp(-(np.array([x[2] for x in f]) / 2.) ** 2); q = (d[j] * w[:, None]).sum(0) / w.sum(); ds[i] = q if np.linalg.norm(q) > D[i] else d[i]
P[sv] = do[sv] + ds[sv]
vahy(ruk, kh, 30, 2.)
# повязка: веса рукава, чуть толще
ru = kh & (P[:, 0] > 17) & (P[:, 2] > 112) & (P[:, 2] < 140); vahy(po, ru, 12, .5); c = P[po].mean(0); q = P[ru]; q = q[(abs(q[:, 2] - c[2]) < 6)]; a = np.linalg.svd(q - q.mean(0))[2]
ax = np.array([SK.matrix_world @ SK.data.bones[b].head_local for b in ("upperarm_l", "lowerarm_l")]) * MAS; u = (ax[1] - ax[0]) / np.linalg.norm(ax[1] - ax[0]); r = P[po] - ax[0]; r = r - np.outer(r @ u, u); P[po] += r / np.linalg.norm(r, axis=1)[:, None] * .7
# штаны под халатом на 1,2 см тоньше в бёдрах, чтобы ткань их не касалась
sh = kl("Shtany"); z_ = P[:, 2]; k_ = np.clip((z_ - 58) / 14, 0, 1) * np.clip((101 - z_) / 5, 0, 1)
for s_, zn_ in (("l", 1), ("r", -1)):
    a, b = [np.array(SK.matrix_world @ SK.data.bones[x + s_].head_local) * MAS for x in ("thigh_", "calf_")]; m_ = sh & (P[:, 0] * zn_ > 0) & (k_ > 0); u = (b - a) / np.linalg.norm(b - a); r = P[m_] - a; r = r - np.outer(r @ u, u); P[m_] -= r / np.linalg.norm(r, axis=1)[:, None] * (1.2 * k_[m_] * np.clip(P[m_][:, 0] * zn_ / 4, 0, 1))[:, None]
Pl = (P / MAS - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T; zm = sv | po | sh
N = [None] * 0
for i in np.nonzero(zm)[0]: O.data.vertices[i].co = Pl[i]
for i in np.nonzero(sv | po | ruk)[0]:
    for g in list(O.data.vertices[i].groups): O.vertex_groups[g.group].remove([int(i)])
    w = W[i]; w[w < .01] = 0; o = np.argsort(-w)[:8]; s = w[o].sum()
    for k in o:
        if w[k] > 0: O.vertex_groups[int(k)].add([int(i)], float(w[k] / s), "REPLACE")
bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in (O, SK)]; bpy.context.view_layer.objects.active = O
mw = SK.matrix_world.copy(); SK.parent = None; SK.matrix_world = mw
print([m.name for m in O.data.materials], SK.name, O.data.shape_keys)
bpy.ops.export_scene.fbx(filepath=IE + "SK_Vrach_1.fbx", use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", use_tspace=True, use_mesh_modifiers=False, armature_nodetype="NULL")
np.savez(IE + "Vrach_1_klas.npz", K=K, P=P, names=z["names"]); print("HOTOVO", sv.sum(), po.sum())
