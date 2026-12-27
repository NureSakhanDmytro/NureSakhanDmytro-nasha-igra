"""Простые сетки ткани для одежды экипажа.
blender -b --factory-startup -P skripty/tkan.py -- ПАПКА [имена]
Берёт модели, выгруженные из игры, и таблицу, какая вершина к какой вещи относится (tkan_veshchi.py).
Даёт SK_<Имя>_tkan.fbx, карту свободы T_<Имя>_svoboda.png (белое = 7 см) и <Имя>_tilo.json (капсулы тела)."""
import bpy, bmesh, math, os, sys, json, re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
IE = os.path.abspath(sys.argv[sys.argv.index("--") + 1])      # папка с SK_<Имя>.fbx и <Имя>_klas.npz, сюда же пишется результат
def luch(t, c, d, far=70):
    h = t.ray_cast(Vector(c + d * far), Vector(-d), far)
    return None if h[0] is None else far - h[3]
def gladko(r, k, zam):
    for _ in range(k):
        a = np.pad(r, ((1, 1), (0, 0)), "edge"); s = a[2:] + a[:-2] + 2 * r
        if zam: s = s / 4; r = (np.roll(s, 1, 1) + np.roll(s, -1, 1) + 2 * s) / 4
        else: b = np.pad(s / 4, ((0, 0), (1, 1)), "edge"); r = (b[:, 2:] + b[:, :-2] + 2 * b[:, 1:-1]) / 4
    return r
VGLUB = 1.1            # ткань посередине толщины вещи
def zapoln(r):
    for j in range(len(r)):
        b = np.isnan(r[j])
        if b.all(): r[j] = r[j - 1]
        elif b.any(): x = np.arange(r.shape[1]); r[j, b] = np.interp(x[b], x[~b], r[j, ~b], period=r.shape[1])
    return r
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def zapoln(r):
    ok = [j for j in range(len(r)) if (~np.isnan(r[j])).sum() > 2]
    if not ok: raise SystemExit("PORTOZHNYA TRUBA")
    for j in range(len(r)):
        if j not in ok: r[j] = r[min(ok, key=lambda k: abs(k - j))]
        b = np.isnan(r[j])
        if b.any(): x = np.arange(r.shape[1]); r[j, b] = np.interp(x[b], x[~b], r[j, ~b], period=r.shape[1])
    return r
def zavant(n):
    global O, SK, P, W, GN, F, MF, MT, KL, NM, BN
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01
    bpy.ops.import_scene.fbx(filepath=os.path.join(IE, "SK_%s.fbx" % n)); O = next(o for o in bpy.data.objects if o.type == "MESH"); SK = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P = np.array([(O.matrix_world @ v.co)[:] for v in O.data.vertices]); GN = [g.name for g in O.vertex_groups]; W = np.zeros((len(P), len(GN)))
    global MAS; MAS = 100 if abs(P).max() < 5 else 1; P *= MAS
    for v in O.data.vertices:
        for e in v.groups: W[v.index, e.group] = e.weight
    F = [p.vertices[:] for p in O.data.polygons]; MF = np.array([p.material_index for p in O.data.polygons]); MT = [m.name for m in O.data.materials]
    BN = {b.name: np.array((SK.matrix_world @ b.head_local)[:]) for b in SK.data.bones}; BN = {k: v * MAS for k, v in BN.items()}
    f = os.path.join(IE, n + "_klas.npz"); KL = NM = None
    if os.path.exists(f): z = np.load(f); KL, NM = z["K"], [str(x) for x in z["names"]]
def vahy(*b): return W[:, [GN.index(x) for x in b if x in GN]].sum(1)
def derevo(m): return BVHTree.FromPolygons([Vector(p) for p in P], [f for f in F if m[list(f)].all()])
def truba(t, tochky, S, NC, far, vglub, k=1, rozriz=False):
    T_ = np.array(tochky); dl = np.linalg.norm(np.diff(T_, axis=0), axis=1); cum = np.r_[0, np.cumsum(dl)]; rr, cc, dd = [], [], []
    def pt(q): i = int(np.clip(np.searchsorted(cum, q) - 1, 0, len(dl) - 1)); return T_[i] + (T_[i + 1] - T_[i]) * (q - cum[i]) / dl[i]
    for q in S:
        p = pt(q); T = pt(q + 5) - pt(q - 5); T /= np.linalg.norm(T); X = np.cross(T, [0, 1, 0]); X /= np.linalg.norm(X); Y = np.cross(T, X)
        d = [X * math.cos(u) + Y * math.sin(u) for u in np.linspace(0, 2 * math.pi, NC, endpoint=False)]
        rr.append([(lambda h: np.nan if h is None else h)(luch(t, p, x, far)) for x in d]); cc.append(p); dd.append(d)
    rr = np.array(rr); dirka = np.isnan(rr) & rozriz; r = gladko(zapoln(rr), k, True) - vglub
    return np.array([[cc[j] + r[j, i] * dd[j][i] for i in range(NC)] for j in range(len(S))]), dirka, r
def tverde(m, skilky):
    """Грубая копия твёрдой вещи: она движется за костями, чтобы инструменты и ботинки не липли к ткани."""
    bm = bmesh.new(); ix = {}
    for f in F:
        if m[list(f)].all():
            for i in f:
                if i not in ix: ix[i] = bm.verts.new(P[i])
            try: bm.faces.new([ix[i] for i in f])
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.05); bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new("t"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o)
    if skilky > 1000:      # толстая вещь со складками: одна сплошная оболочка без внутренних слоёв
        x = o.modifiers.new("r", "SOLIDIFY"); x.thickness = 3.2; x.offset = 0; x = o.modifiers.new("v", "REMESH"); x.mode = "VOXEL"; x.voxel_size = 1.1
        bpy.context.view_layer.objects.active = o; [bpy.ops.object.modifier_apply(modifier=q) for q in "rv"]; me = o.data; print("OBOLONKA", len(me.polygons))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if len(me.polygons) > skilky:
        bpy.context.view_layer.objects.active = o; d = o.modifiers.new("d", "DECIMATE"); d.ratio = skilky / len(me.polygons); bpy.ops.object.modifier_apply(modifier="d")
    V = np.array([v.co[:] for v in o.data.vertices]).reshape(-1, 3); f = [p.vertices[:] for p in o.data.polygons if p.area > .005]; bpy.data.objects.remove(o); return V, f
VS = 7.0     # самая большая свобода в сантиметрах; карта хранит долю от неё
def rech(name, truby, tv, usi, mat, myaki=(), tyho=None):
    """truby: (сетка колец, дыры, маска видимых вершин, свобода(q, z)); tv: маски твёрдых вещей; usi: все вершины этого материала"""
    V, FF, UV, WW, SV, shm = [], [], [], [], [], []; b = 0; n = len(truby); nm_ = len(myaki); ns = n + nm_; ch = np.full(len(P), -1)
    def add_w(vs, m, k=10, d=.7):
        ix = np.nonzero(m)[0]; kd = KDTree(len(ix)); [kd.insert(P[i], a) for a, i in enumerate(ix)]; kd.balance()
        for v in vs: f = kd.find_n(v, k); ww = 1 / (np.array([x[2] for x in f]) + d) ** 2; WW.append((W[ix[[x[1] for x in f]]] * ww[:, None]).sum(0) / ww.sum())
    for k, (A, di, m, sv) in enumerate(truby):
        J, C, _ = A.shape; x0, x1 = .9 * k / ns + .01, .9 * (k + 1) / ns - .01
        for j in range(J - 1):
            for i in range(C):
                q = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
                if any(di[a, c % C] for a, c in q): continue
                a, b_, c = A[q[0]], A[q[1]], A[j + 1, (i + 1) % C]
                if np.dot(np.cross(b_ - a, c - a), a - A[j].mean(0)) < 0: q = q[::-1]
                FF.append([b + jj * C + ii % C for jj, ii in q]); UV += [(x0 + (x1 - x0) * ii / C, .98 - .96 * jj / (J - 1)) for jj, ii in q]
        if tyho is not None:      # где на ткани висит твёрдая вещь, ткань почти стоит
            kt = KDTree(len(tyho)); [kt.insert(p, a) for a, p in enumerate(tyho)]; kt.balance()
        add_w(A.reshape(-1, 3), m); V.append(A.reshape(-1, 3)); ch[m] = k; shm += [k] * (J * C)
        SV += [min(float(sv(j / (J - 1), A[j, i, 2])), 9 if tyho is None else .4 + 3.6 * float(sstep(4, 14, kt.find(A[j, i])[2]))) / VS for j in range(J) for i in range(C)]; b += J * C
    MY = []
    for k, (m, sk, sv) in enumerate(myaki):          # мягкая мелкая вещь (ветошь, полотенце): упрощённая копия, свобода по месту
        v, f = tverde(m, sk); g = np.array([sv(*x) for x in v]) / VS; mx = max(g.max(), 1e-3); x0, x1 = .9 * (n + k) / ns + .01, .9 * (n + k + 1) / ns - .01; lo, hi = v.min(0), v.max(0) + .01
        for q in f: FF.append([b + i for i in q]); UV += [(x0 + (x1 - x0) * (v[i, 0] - lo[0]) / (hi - lo)[0], .02 + .94 * g[i] / mx + .02 * (v[i, 2] - lo[2]) / (hi - lo)[2]) for i in q]
        add_w(v, m, *((400, 4.) if sk > 1000 else ())); V.append(v); ch[m] = n + k; shm += [n + k] * len(v); SV += g.tolist(); b += len(v); MY.append((x0, x1, mx))
    for k, (m, sk) in enumerate(tv):
        k += nm_
        v, f = tverde(m, sk)
        if not f: continue
        lo, hi = v.min(0), v.max(0) + .01
        for q in f: FF.append([b + i for i in q]); UV += [(.93 + .06 * (v[i, 0] * .7 + v[i, 1] * .3 - lo[0] * .7 - lo[1] * .3) / (hi - lo)[:2].sum(), .05 + .9 * (v[i, 2] - lo[2]) / (hi[2] - lo[2])) for i in q]
        add_w(v, m); V.append(v); ch[m] = n + k; shm += [n + k] * len(v); SV += [0.] * len(v); b += len(v)
    V = np.concatenate(V); shm = np.array(shm); SV = np.array(SV); ch[~usi] = -1
    t = BVHTree.FromPolygons([Vector(v) for v in V], FF); bad = set(); kk = 0
    for i in np.nonzero(ch >= 0)[0]:
        h = t.find_nearest(Vector(P[i]))
        if shm[FF[h[2]][0]] != ch[i] and SV[FF[h[2]]].max() > 0: bad |= set(FF[h[2]]); kk += 1
    if bad:
        kd = KDTree(len(bad)); [kd.insert(V[x], a) for a, x in enumerate(bad)]; kd.balance(); SV *= sstep(1, 8, np.array([kd.find(v)[2] for v in V]))
    WW_ = np.array(WW); WW_[WW_ < .01] = 0; WW_ /= WW_.sum(1, keepdims=True); M = np.linalg.inv(np.array(O.matrix_world)); Vl = V / MAS @ M[:3, :3].T + M[:3, 3]
    vz = np.unique(np.concatenate([list(f) for f in FF])); nov = np.full(len(V), -1); nov[vz] = np.arange(len(vz))
    me = bpy.data.meshes.new(name); me.from_pydata(Vl[vz].tolist(), [], [[int(nov[i]) for i in f] for f in FF]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(UV).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for k, nm in enumerate(GN):
        vg = o.vertex_groups.new(name=nm)
        for i in np.nonzero(WW_[vz, k])[0]: vg.add([int(i)], float(WW_[vz[i], k]), "REPLACE")
    o.parent = SK; o.matrix_world = O.matrix_world; o.modifiers.new("s", "ARMATURE").object = SK; me.materials.append(bpy.data.materials.new(mat + "_tkan"))
    bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in (o, SK)]; bpy.context.view_layer.objects.active = o
    mw = SK.matrix_world.copy(); SK.parent = None; SK.matrix_world = mw
    bpy.ops.export_scene.fbx(filepath=os.path.join(IE, name + ".fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type="FACE", use_tspace=False, use_mesh_modifiers=False, armature_nodetype="NULL")
    # карта свободы: каждая труба занимает свою полосу, остальное ноль
    T = 128; im = np.zeros((T, T), np.float32); u, v = np.meshgrid((np.arange(T) + .5) / T, (np.arange(T) + .5) / T); st = 0
    for k, (A, *_) in enumerate(truby):
        J, C, _ = A.shape; x0, x1 = .9 * k / ns + .01, .9 * (k + 1) / ns - .01; q = (u >= x0 - .012) & (u <= x1 + .012); a = SV[st:st + J * C].reshape(J, C); a = np.concatenate([a, a[:, :1]], 1); st += J * C
        y = np.clip((.98 - v[q]) / .96, 0, 1) * (J - 1); x = np.clip((u[q] - x0) / (x1 - x0), 0, 1) * C; j = np.minimum(y.astype(int), J - 2); i = np.minimum(x.astype(int), C - 1); y -= j; x -= i
        im[q] = (a[j, i] * (1 - x) + a[j, i + 1] * x) * (1 - y) + (a[j + 1, i] * (1 - x) + a[j + 1, i + 1] * x) * y
    for x0, x1, mx in MY: q = (u >= x0 - .012) & (u <= x1 + .012); im[q] = (np.clip((v[q] - .03) / .94, 0, 1) * mx)
    a = np.ones((T, T, 4), np.float32); a[..., :3] = im[..., None]; tn = "T_" + name[3:].replace("_tkan", "") + "_svoboda"; t = bpy.data.images.new(tn, T, T); t.colorspace_settings.name = "Non-Color"; t.pixels.foreach_set(a.ravel()); t.filepath_raw = os.path.join(IE, tn + ".png"); t.file_format = "PNG"; t.save()
    print("SETKA", name, "vershyn", len(vz), "chuzhi", kk, "svoboda max", (SV.max() * VS).round(1), "vilnykh", int((SV * VS > .3).sum()), flush=True)
def tilo(n, nogi, kor, tovsti=False):
    """Капсулы тела в мире игры: (кость, конец, конец, радиус)."""
    K = []; mix = lambda a, b, t: a + (b - a) * t
    for s in "lr":
        r = np.nanmedian(nogi[s], axis=1); J = len(r); a, b, c = BN["thigh_" + s], BN["calf_" + s], BN["foot_" + s]
        r1 = np.clip(r[int(J * .3):int(J * .5)].min() - 1.6, 4, 9.5); r2 = np.clip(r[int(J * .55):int(J * .9)].min() - 1.6, 3.5, 6.5)
        if tovsti: r1, r2 = np.percentile(r[int(J * .15):int(J * .5)], 80) + .4, np.percentile(r[int(J * .55):int(J * .8)], 60) + .3
        if n == "Povar_nogi": r1 += 1.3
        K += [("thigh_" + s, mix(a, b, .06), b, r1), ("calf_" + s, b, c, r2)]
    for b, z, half, r, y in kor: K.append((b, np.array([-half, y, z]), np.array([half, y, z]), r))
    json.dump([(b, [float(p[0]), float(-p[1]), float(p[2])], [float(q[0]), float(-q[1]), float(q[2])], float(r)) for b, p, q, r in K], open(os.path.join(IE, n + "_tilo.json"), "w")); print("TILO", n, [(b, round(float(r), 1)) for b, _, _, r in K])
def nogi_truby(m, zv, niz, kil=16, nc=12):
    """Две штанины от высоты zv до niz"""
    o, r_ = [], {}
    for s, z in (("l", 1), ("r", -1)):
        mm = m & (P[:, 0] * z > -.3) & (P[:, 2] < zv + 3); a, b, c = BN["thigh_" + s], BN["calf_" + s], BN["foot_" + s]; a = a + (a - b) / np.linalg.norm(a - b) * max(0, zv - a[2])
        L = np.linalg.norm(b - a) + np.linalg.norm(c - b); L -= max(0, niz - c[2]) * 1.0; A, di, r = truba(derevo(mm), [a, b, c], np.linspace(0, L, kil), nc, 26, .3); o.append([A, di, mm]); r_[s] = r
    return o, r_
def rukava(m, kil=8, nc=10):
    o = []
    for s in "lr":
        mm = m[s]; a, b, c = BN["upperarm_" + s], BN["lowerarm_" + s], BN["hand_" + s]; q = P[mm]; ax = (c - a) / np.linalg.norm(c - a); L = min(np.linalg.norm(b - a) + np.linalg.norm(c - b), ((q - a) @ ax).max()) - 1
        A, di, _ = truba(derevo(mm), [a, b, c], np.linspace(0, L, kil), nc, 24, .3); o.append([A, di, mm])
    return o
def tors_truba(m, zv, zn, kil, nc, rozriz=False, far=45):
    y = np.median(P[m & (P[:, 2] < zv) & (P[:, 2] > 95)][:, 1]) if rozriz is False else 0; A, di, r = truba(derevo(m), [[0, y, zv], [0, y, zn]], np.linspace(0, zv - zn, kil), nc, far, .3, rozriz=rozriz); return [A, di, m]
def korpus(A, zz=(("pelvis", 94), ("spine_01", 104), ("spine_02", 116), ("spine_03", 129)), z_=1.8):
    o = []
    for b, z in zz:
        j = int(np.argmin(abs(A[:, 0, 2] - z))); q = A[j]; ry = (q[:, 1].max() - q[:, 1].min()) / 2 - z_; rx = (q[:, 0].max() - q[:, 0].min()) / 2 - z_; o.append((b, z, max(.5, rx - ry), ry, (q[:, 1].max() + q[:, 1].min()) / 2))
    return o
KL_ = lambda rx: np.isin(KL, [i for i, x in enumerate(NM) if re.search(rx, x)]) & (KL >= 0)
def reshta(pokr, usi, sk=70):
    """Всё, что не труба: каждая вещь отдельно, твёрдой копией"""
    return [(KL == k, sk) for k in np.unique(KL[usi & ~pokr]) if k >= 0 and (KL == k).sum() > 25 and not (pokr & (KL == k)).any()]
SHT, SVI, RUK, KAP = 3., 1.5, 0., 3.     # штаны, свитер, рукава, капюшон: свобода с одежды героя, см
def bryuki_svoboda(zv, zn): return lambda q, z: SHT * sstep(zv - 2, zv - 18, z) * sstep(zn + 5, zn + 15, z)
CFG = sys.argv[sys.argv.index("--") + 2:] or ["Dizelist", "Mekhanik", "Administrator", "Vrach_1", "Vrach_2", "Povar"]
for n in CFG:
    zavant(n); arm = {s: vahy("upperarm_" + s, "lowerarm_" + s, "hand_" + s) > .5 for s in "lr"}; a_ = arm["l"] | arm["r"]
    if n == "Povar":
        sek = lambda x: np.isin(np.arange(len(P)), np.unique([i for f, k in zip(F, MF) if MT[k].split(".")[0].replace("MI_", "") == x for i in f]))
        br, ku, fa = sek("Bryuki"), sek("Kurtka_povara"), sek("Fartuk"); print("SEK", MT, br.sum(), ku.sum(), fa.sum(), P[fa].min(0).round(), P[fa].max(0).round(), P[ku].min(0).round(), P[br].min(0).round(), P[br].max(0).round())
        nt, r = nogi_truby(br, P[br][:, 2].max() - 6, P[br][:, 2].min()); zv = nt[0][0][0, 0, 2]
        rech("SK_Povar_bryuki_tkan", [(*x, bryuki_svoboda(P[fa][:, 2].min() + 4, P[br][:, 2].min())) for x in nt], [], br, "Bryuki")
        zk = P[ku][:, 2].min(); t = tors_truba(ku & ~a_, 138, zk + .6, 14, 24); rech("SK_Povar_kurtka_tkan", [(*t, lambda q, z: SVI * sstep(118, 92, z))] + [(*x, lambda q, z: RUK * sstep(.2, .6, q) * sstep(1, .8, q)) for x in rukava({s: ku & arm[s] for s in "lr"})], [], ku, "Kurtka_povara")
        niz = P[fa][:, 2].min(); ma = fa & (P[:, 2] < 101); f = tors_truba(ma, 100, niz + .6, 14, 40, rozriz=True); rech("SK_Povar_fartuk_tkan", [(*f, lambda q, z: 4 * sstep(92, niz + 6, z))], [(fa & (P[:, 2] >= 97), 260)], fa, "Fartuk", tyho=P[sek("Metall_cherpak")])
        po = sek("Polotentse"); zt, zh = P[po][:, 2].min(), P[po][:, 2].max(); rech("SK_Povar_polotentse_tkan", [], [], po, "Polotentse", [(po, 160, lambda x, y, z: 5 * sstep(zh - 4, zt, z))]); tilo(n, r, korpus(t[0])); tilo(n + "_nogi", r, korpus(t[0], z_=.3), True); continue
    usi = KL >= 0
    if n in ("Dizelist", "Mekhanik"):
        ko = KL_("Kombinezon$"); zn = P[ko][:, 2].min(); zp = 88; no = ko & (P[:, 2] < zp + 1); nt, r = nogi_truby(no, zp, zn); to = ko & ~no & ~a_
        t = tors_truba(ko & ~a_, 136, 84, 14, 24); t[2] = to; ru = {s: (KL_("rukav_" + s.upper()) | KL_("zakat_" + s.upper())) for s in "lr"}
        tr = [(*x, bryuki_svoboda(76, zn)) for x in nt] + [(*t, lambda q, z: SVI * sstep(132, 120, z) * sstep(107, 113, z))] + [(*x, lambda q, z: RUK * sstep(.2, .5, q) * sstep(1, .8, q)) for x in rukava(ru)]
    elif n == "Administrator":
        sh, kh = KL_("Shtany"), KL_("Khudi$"); zn = P[sh][:, 2].min(); nt, r = nogi_truby(sh, 98, zn); t = tors_truba(kh & ~a_, 140, P[kh][:, 2].min() + .6, 16, 26)
        tr = [(*x, bryuki_svoboda(84, zn)) for x in nt] + [(*t, lambda q, z: 2 * sstep(134, 108, z) * sstep(84, 95, z))] + [(*x, lambda q, z: RUK * sstep(.2, .5, q) * sstep(1, .8, q)) for x in rukava({s: KL_("rukav_" + s.upper()) for s in "lr"})]
    elif n == "Vrach_1":
        sh, kh = KL_("Shtany"), KL_("khalat"); zn = max(P[sh][:, 2].min(), 28); nt, r = nogi_truby(sh, 98, zn); t = tors_truba(kh & ~a_, 142, P[kh][:, 2].min() + .6, 24, 40, rozriz=True); print("DIRKY", t[1].sum(1).tolist())
        tr = [(*x, lambda q, z: 0.) for x in nt] + [(*t, lambda q, z: 7 * sstep(101, 76, z))] + [(*x, lambda q, z: RUK * sstep(.2, .5, q) * sstep(1, .8, q)) for x in rukava({s: kh & arm[s] for s in "lr"})]
    else:
        sh, kh = KL_("Shtany"), KL_("Sviter_2_tors"); zn = max(P[sh][:, 2].min(), 28); nt, r = nogi_truby(sh, 98, zn); t = tors_truba(kh & ~a_, 140, P[kh][:, 2].min() + .6, 16, 26)
        tr = [(*x, bryuki_svoboda(82, zn)) for x in nt] + [(*t, lambda q, z: SVI * sstep(128, 98, z))] + [(*x, lambda q, z: RUK * sstep(.2, .5, q) * sstep(1, .8, q)) for x in rukava({s: KL_("Sviter_2_rukav_" + s.upper()) for s in "lr"})]
    my = []
    # Капюшон администратора тонкий, из двух слоёв: ткань мнёт подкладку, поэтому он твёрдый и идёт за спиной
    if n == "Dizelist": my = [(KL_("Vetosh"), 90, lambda x, y, z: 2.5 * sstep(94, 76, z))]
    pokr = np.any([x[2] for x in tr] + [x[0] for x in my], 0); tv = reshta(pokr, usi)
    print("TVERDI", [NM[KL[np.nonzero(m)[0][0]]] for m, _ in tv]); rech("SK_%s_tkan" % n, tr, tv, usi, n, my)
    tilo(n, r, korpus(t[0]) if n != "Vrach_1" else [("pelvis", 94, 5, 9.5, 0), ("spine_01", 104, 4.5, 9, 0), ("spine_02", 116, 5, 9.5, 0), ("spine_03", 129, 5.5, 9.5, 0)], n == "Vrach_1")
