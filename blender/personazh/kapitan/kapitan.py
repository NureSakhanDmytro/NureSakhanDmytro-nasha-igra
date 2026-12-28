# Собирает капитана: лицо, кисти и волосы от третьего учёного, одежда и движения от первого, остальное делается здесь.
# Из папки blender/personazh: blender -b --factory-startup -P kapitan/kapitan.py -- uchenyy_1/uchenyy_1.blend uchenyy_3/uchenyy_3.blend КУДА.blend
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
F1, F3, KUDA = sys.argv[-3:]
R = np.random.default_rng(60)
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
gs = lambda x, s: np.exp(-(np.asarray(x) / s) ** 2)

# ---------- исходники
bpy.ops.wm.open_mainfile(filepath=F1, load_ui=False)
D = bpy.data
NE_NUZHNO = ("golova", "glaza", "brovi", "volosy", "Ochki", "binokl", "remeshok", "kap_", "Telo_kist", "Botinki")
for a in D.actions:
    a.use_fake_user = True
for o in list(D.objects):
    if any(x in o.name for x in NE_NUZHNO):
        D.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
ARM = D.objects["Uchenyy_1"]
KOL = D.objects["Uchenyy_1_Shtany_1"].users_collection[0]
with D.libraries.load(F3) as (a, b):
    b.objects = [n for n in a.objects if any(x in n for x in ("golova", "glaza", "brovi", "volosy", "Telo_kist", "Botinki"))]
for o in b.objects:
    KOL.objects.link(o)
    o.parent = ARM
    o.matrix_parent_inverse = Matrix()
    for m in o.modifiers:
        if m.type == "ARMATURE":
            m.object = ARM
for o in [o for o in D.objects if o.type == "ARMATURE" and o != ARM]:
    D.objects.remove(o)
for n in ("objects", "meshes", "materials", "armatures"):
    for x in getattr(D, n):
        x.name = x.name.replace("Uchenyy_1", "Kapitan").replace("Uchenyy_3", "Kapitan")
V = lambda n: D.objects["Kapitan_" + n]


def tochki(me, chto="co"):
    P = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get(chto, P)
    return P.reshape(-1, 3)


def dvigat(o, f):
    """Меняет форму вещи вместе со всеми её формами (моргание, кулак)."""
    P = tochki(o.data)
    o.data.vertices.foreach_set("co", f(P).ravel())
    for k in o.data.shape_keys.key_blocks if o.data.shape_keys else ():
        Q = np.empty(P.size)
        k.data.foreach_get("co", Q)
        k.data.foreach_set("co", f(Q.reshape(-1, 3)).ravel())
    o.data.update()


def cveta(me, C=None):
    a = me.color_attributes["VertexColors"].data
    if C is None:
        C = np.empty(len(a) * 4, np.float32)
        a.foreach_get("color", C)
        return C.reshape(-1, 4)
    a.foreach_set("color", C.astype(np.float32).ravel())


def material(n, cvet, sher=.6, metall=0., tkan=0.):
    m = D.materials.new("Kapitan_" + n)
    m.use_nodes = True
    N, K = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cvet, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = sher, metall
    if tkan:
        t, q, u = N.new("ShaderNodeTexNoise"), N.new("ShaderNodeTexCoord"), N.new("ShaderNodeBump")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 700, 2
        u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = tkan, .0008
        K.new(q.outputs["Object"], t.inputs["Vector"])
        K.new(t.outputs[0], u.inputs["Height"])
        K.new(u.outputs[0], b.inputs["Normal"])
    return m


def veshch(n, kuski, vesa):
    """kuski: список (вершины, грани, материал). vesa: {кость: вес} или функция от вершин."""
    P, F, mi, mt, b = [], [], [], [], 0
    for v, f, m in kuski:
        if m not in mt:
            mt.append(m)
        P.append(np.asarray(v, float).reshape(-1, 3))
        F += [[i + b for i in q] for q in f]
        mi += [mt.index(m)] * len(f)
        b += len(P[-1])
    P = np.concatenate(P)
    me = D.meshes.new("Kapitan_" + n)
    me.from_pydata(P.tolist(), [], F)
    for m in mt:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    o = D.objects.new("Kapitan_" + n, me)
    KOL.objects.link(o)
    o.parent = ARM
    o.modifiers.new("Skelet", "ARMATURE").object = ARM
    W = vesa(P) if callable(vesa) else {k: np.full(len(P), w) for k, w in vesa.items()}
    for k, w in W.items():
        g = o.vertex_groups.new(name=k)
        for lv in np.unique(np.round(w, 2)):
            if lv > 0:
                g.add(np.nonzero(np.round(w, 2) == lv)[0].tolist(), float(lv), "REPLACE")
    return o


def naruzhu(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def setka(P, zamk=True):
    """Грани для сетки точек (ряды, точки в ряду, 3)."""
    a, b = P.shape[:2]
    return [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b if zamk else b - 1)]


def truba(C, r, k=12, zakr=True):
    """Трубка вдоль точек C с радиусами r."""
    C, r = np.asarray(C, float), np.broadcast_to(np.asarray(r, float), len(C))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    P, n = [], np.array([.13, .31, .94])
    for c, t, q in zip(C, T, r):
        n = n - t * n.dot(t)
        n /= np.linalg.norm(n)
        w = np.cross(t, n)
        P.append([c + q * (math.cos(a) * n + math.sin(a) * w) for a in np.arange(k) * 2 * math.pi / k])
    P = np.array(P)
    f = setka(P)
    if zakr:
        f += [tuple(range(k)), tuple(range((len(C) - 1) * k, len(C) * k))]
    return P.reshape(-1, 3), f


def krivaya(T, n=24):
    """Гладкая линия через точки."""
    T = np.asarray(T, float)
    t, u = np.arange(len(T)), np.linspace(0, len(T) - 1, n)
    X = np.concatenate([[2 * T[0] - T[1]], T, [2 * T[-1] - T[-2]]])
    i = np.minimum(u.astype(int), len(t) - 2)
    s = (u - i)[:, None]
    a, b, c, d = X[i], X[i + 1], X[i + 2], X[i + 3]
    return .5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3)


# ---------- одежда: ярко-красная куртка, живот, тёмные штаны, чёрные ботинки
D.node_groups["Иней"].nodes["Сила"].outputs[0].default_value = 0
for n in ("Kurtka_2_telo",):
    o = V(n)
    o.shape_key_clear()
for n, kak in (("Kurtka_2_telo", 1), ("Sviter_2_tors", .5), ("Telo_tors", .3)):
    def zhivot(P, kak=kak):
        P = P.copy()
        k = gs(P[:, 2] - 1.03, .17) * gs(P[:, 0], .19) * kak
        P[:, 1] -= .036 * k * st(-P[:, 1], 0, .10)
        P[:, 0] *= 1 + .07 * gs(P[:, 2] - 1.03, .22) * kak * st(.30 - abs(P[:, 0]), 0, .06)
        return P
    dvigat(V(n), zhivot)


def pokrasit(n, cvet, temnee=.72):
    """Красит процедурную ткань героя: светлый и тёмный тон пятен."""
    m = D.materials["Kapitan_" + n]
    for x in m.node_tree.nodes:
        if x.type != "MIX":
            continue
        for i in x.inputs:
            if i.type == "RGBA" and i.enabled and not i.is_linked:
                q = np.array(i.default_value[:3])
                yark = q.max()
                if x.name == "Mix":
                    i.default_value = (*(np.array(cvet) * (1 if i.name == "A" else temnee)), 1)
                elif yark < .9 or x.name in ("Mix.001", "Mix.002"):
                    i.default_value = (*(np.array(cvet) * (.62 if x.name == "Mix.001" else 1.25)).clip(0, 1), 1)


pokrasit("parka", (.72, .012, .010))
pokrasit("parka_tyomn", (.36, .006, .008))
pokrasit("podkladka", (.02, .03, .06))
pokrasit("vyazka", (.02, .035, .075))
pokrasit("shtany_tkan", (.012, .018, .036))
pokrasit("usilenie", (.007, .010, .02))
pokrasit("kozha_bot", (.014, .013, .013))
pokrasit("mekh", (.10, .10, .11))

# ---------- лицо: крупнее нос, шире щёки, морщины
G = V("golova")


def lico(P):
    P = P.copy()
    x, y, z = P.T
    n = gs(x, .020) * gs(z - 1.579, .016) * st(-y, .085, .105)
    niz = st(1.592 - z, 0, .03) * st(-y, -.06, .02) * st(z, 1.46, 1.50)
    P[:, 0] = x * (1 + .20 * n + .055 * niz)
    P[:, 1] = y - .0050 * n
    P[:, 2] = z - .0025 * n + .0035 * gs(abs(x) - .027, .010) * gs(z - 1.541, .010)      # уголки рта вверх
    return P


for n in ("golova", "volosy", "brovi", "glaza"):
    dvigat(V(n), lico)

dg = bpy.context.evaluated_depsgraph_get
G.modifiers["Skelet"].show_viewport = False
sub = G.modifiers.new("sub", "SUBSURF")
sub.levels, formy = 1, {}
for k in ("Basis", "Morgnut"):
    G.data.shape_keys.key_blocks["Morgnut"].value = float(k != "Basis")
    bpy.context.view_layer.update()
    formy[k] = D.meshes.new_from_object(G.evaluated_get(dg()), preserve_all_data_layers=True, depsgraph=dg())
G.modifiers.remove(sub)
G.modifiers["Skelet"].show_viewport = True
me, P, Pm = formy["Basis"], tochki(formy["Basis"]), tochki(formy["Morgnut"])
N = tochki(me, "normal")
DER = lambda *oo: BVHTree.FromPolygons([v.co[:] for m in oo for v in m.vertices], [[i + b for i in p.vertices] for m, b in zip(oo, np.cumsum([0] + [len(m.vertices) for m in oo])) for p in m.polygons])
tg = DER(me)
# линии морщин: точки (x, z) на правой половине, глубина и ширина в мм, зеркально ли
LINII = [
    ([(-.044, 1.647), (-.02, 1.6495), (0, 1.648), (.02, 1.6495), (.044, 1.647)], .9, 1.5, 0),
    ([(-.040, 1.656), (-.015, 1.658), (.012, 1.657), (.041, 1.656)], .9, 1.5, 0),
    ([(-.036, 1.665), (0, 1.667), (.036, 1.665)], .8, 1.5, 0),
    ([(.0055, 1.622), (.0065, 1.631), (.0050, 1.641)], .9, 1.4, 1),
    ([(-.007, 1.6165), (0, 1.6150), (.007, 1.6165)], .6, 1.1, 0),
    ([(.0505, 1.6145), (.058, 1.6195), (.067, 1.627)], .9, 1.2, 1),
    ([(.0510, 1.6110), (.060, 1.6125), (.070, 1.6140)], .9, 1.2, 1),
    ([(.0505, 1.6075), (.059, 1.6045), (.068, 1.6000)], .9, 1.2, 1),
    ([(.0485, 1.6040), (.056, 1.5985), (.063, 1.5910)], .7, 1.2, 1),
    ([(.0190, 1.6005), (.0260, 1.5945), (.0350, 1.5930), (.0460, 1.5985)], 1.1, 1.6, 1),
    ([(.0200, 1.5945), (.0290, 1.5875), (.0400, 1.5870)], .6, 1.4, 1),
    ([(.0165, 1.5850), (.0240, 1.5770), (.0315, 1.5650), (.0345, 1.5520)], 1.8, 2.4, 1),
    ([(.0430, 1.5850), (.0490, 1.5760), (.0520, 1.5640)], .6, 2.6, 1),
]
sdvig, temn = np.zeros(len(P)), np.ones(len(P))
for T, gl, sh, zerk in LINII:
    for s in (1, -1) if zerk else (1,):
        L = krivaya([(x * s, z) for x, z in T], 60)
        H = [tg.ray_cast(Vector((x, -.3, z)), Vector((0, 1, 0)))[0] for x, z in L]
        kd = KDTree(60)
        for i, h in enumerate(H):
            kd.insert(h, i)
        kd.balance()
        sh_ = sh * .001
        for i in np.nonzero((P[:, 1] < .0) & (P[:, 2] > 1.53))[0]:
            _, j, d = kd.find(P[i])
            if d < 4 * sh_:
                t = min(1, math.sin(math.pi * (j + 3) / 66) * 1.6)
                sdvig[i] += t * gl * .001 * (-gs(d, sh_) + .40 * gs(d - 2.1 * sh_, sh_))
                temn[i] *= 1 - .22 * t * gs(d, sh_)
# мешки под глазами чуть припухлые
a = abs(P[:, 0])
sdvig += .0014 * gs(a - .033, .011) * gs(P[:, 2] - 1.5985, .0032) * (P[:, 1] < -.05)
P += N * sdvig[:, None]
Pm += N * sdvig[:, None]
C = cveta(me)
x, y, z = P.T
rum = np.clip(.9 * gs(x, .018) * gs(z - 1.577, .014) * (y < -.09) + .55 * gs(a - .045, .018) * gs(z - 1.583, .014) * (y < -.03), 0, 1)
zagar = np.array([.90, .80, .74])                 # обветренная кожа
rgb = C[:, :3] * zagar * temn[:, None] ** np.array([.8, 1.2, 1.2])
rgb = rgb * (1 - rum[:, None] * np.array([.0, .30, .28]))
C[:, :3] = rgb
cveta(me, C)
me.vertices.foreach_set("co", P.ravel())
G.shape_key_clear()
G.data = me
me.name = "Kapitan_golova"
G.shape_key_add(name="Basis")
G.shape_key_add(name="Morgnut", from_mix=False).data.foreach_set("co", Pm.ravel())
for n in ("Telo_kist_L", "Telo_kist_R"):
    C = cveta(V(n).data)
    C[:, :3] *= zagar
    cveta(V(n).data, C)

# брови: добрее, гуще, светлее
B = V("brovi")


def brovi(P, dz=0., dy=0.):
    P = P.copy()
    q = abs(P[:, 0])
    P[:, 2] += .0045 * st(.040 - q, 0, .030) - .0035 * st(q, .040, .062) + .001 + dz
    P[:, 1] -= .0015 + dy
    return P


B2 = B.copy()
B2.data = B.data.copy()
KOL.objects.link(B2)
dvigat(B, brovi)
dvigat(B2, lambda P: brovi(P * [1.03, 1, 1], -.0028, .0022))
for o in bpy.context.view_layer.objects:
    o.select_set(o in (B, B2))
bpy.context.view_layer.objects.active = B
bpy.ops.object.join()
C = cveta(B.data)
C[:, :3] = C[:, :3] * 1.15 + .06
cveta(B.data, C.clip(0, 1))

# ---------- фуражка: чёрный верх, голубой околыш, чёрный козырёк, латунный якорь
chern = material("furazhka", (.010, .011, .015), .85, tkan=.4)
golub = material("okolysh", (.10, .42, .78), .7, tkan=.3)
lak = material("kozyrek", (.006, .006, .008), .16)
lat = material("latun", (.80, .50, .14), .28, 1)
K = 72
A = np.arange(K) * 2 * math.pi / K                 # 0 спереди
sn, cs = np.sin(A), np.cos(A)
CY, RX, RY, Z0 = .009, .0905, .108, 1.6555


def koltso(r, h, volna=0.):
    per = (cs + 1) / 2
    k = r + volna * (np.sin(5 * A + 1) + .6 * np.sin(9 * A)) * .01
    return np.stack([k * RX * sn, CY - k * RY * cs, Z0 - .006 * (1 - per) + h * (1 + .22 * per)], 1)


def koltsa(L):
    P = np.array([koltso(*q) for q in L])
    return P.reshape(-1, 3), setka(P)


v, f = koltsa([(.94, .002), (1.0, .0), (1.02, .001), (1.025, .004), (1.025, .030), (1.01, .033)])
kuski = [(v, f, golub)]
v, f = koltsa([(1.0, .030), (1.04, .034), (1.13, .044, .3), (1.24, .056, .6), (1.31, .066, .5), (1.325, .071, .3), (1.30, .076, .3), (1.20, .0805, .6), (1.0, .083, 1), (.75, .0835, 1), (.45, .084, .6), (.15, .0845), (.001, .0845)])
kuski.append((v, f, chern))
c = koltso(1.328, .071, .3)
c = np.concatenate([c, c[:2]])
v, f = truba(c, .0022, 8)
kuski.append((v, f, golub))
# козырёк
a_ = np.linspace(-1.12, 1.12, 41)
W = np.linspace(0, 1, 9)
verh = []
for w in W:
    vyl = .052 * np.cos(a_ / 1.12 * math.pi / 2) ** .62 * w
    verh.append(np.stack([(1.02 * RX + vyl * .75) * np.sin(a_), CY - (1.02 * RY + vyl) * np.cos(a_), Z0 + .004 - .020 * w ** 1.25 * np.cos(a_ / 1.12 * math.pi / 2) ** .5 - .004 * (np.sin(a_)) ** 2 * w], 1))
verh = np.array(verh)
niz = verh - [0, 0, .003]
P = np.concatenate([verh, niz[::-1]])
kuski.append((P.reshape(-1, 3), setka(P, False) + [(j, j + 1, 17 * 41 + j + 1, 17 * 41 + j) for j in range(40)], lak))
kant = np.concatenate([verh[-1]]) - [0, 0, .0015]
kuski.append((*truba(kant, .0021, 8), lak))
# шнур и пуговицы
sh = np.stack([1.045 * RX * np.sin(a_ * 1.08), CY - 1.045 * RY * np.cos(a_ * 1.08), Z0 + .0085 + .002 * np.cos(a_)], 1)
for s in (0, 1):
    q = np.linspace(0, 26 * math.pi, 41 * 8) + s * math.pi
    L = krivaya(sh, 41 * 8)
    kuski.append((*truba(L + np.stack([0 * q, .0013 * np.sin(q), .0013 * np.cos(q)], 1), .0014, 6), lat))
for s in (0, -1):
    c = sh[s]
    d = (c - [0, CY, c[2]]) / np.linalg.norm(c - [0, CY, c[2]])
    kuski.append((*truba([c - d * .002, c + d * .002, c + d * .0035, c + d * .004], [.0058, .0058, .0045, .001], 14), lat))
# якорь: лицом вперёд на околыше
yk = [(truba([(0, 0, -.0125), (0, 0, .011)], .0016, 8)), (truba([(-.006, 0, .0075), (.006, 0, .0075)], .0014, 8))]
q = np.linspace(math.radians(200), math.radians(340), 20)
yk.append(truba(np.stack([.0115 * np.cos(q), 0 * q, -.002 + .0112 * np.sin(q)], 1), np.interp(np.arange(20), [0, 4, 15, 19], [.0006, .0018, .0018, .0006]), 8))
q = np.linspace(0, 2 * math.pi, 20)
yk.append(truba(np.stack([.003 * np.cos(q), 0 * q, .0138 + .003 * np.sin(q)], 1), .0011, 6))
for s in (-1, 1):
    yk.append(truba([(s * .0135, 0, -.0025), (s * .0105, 0, -.0062)], [.0004, .0032], 8))
for v, f in yk:
    v = v * [1.25, .9, 1.25]
    v[:, 1] += CY - 1.043 * RY + .6 * abs(v[:, 0]) ** 2 / RX
    kuski.append((v + [0, 0, Z0 + .0245], f, lat))
naruzhu(veshch("furazhka", kuski, {"head": 1}))

# волосы: убираем то, что оказалось бы сквозь фуражку, и старую короткую бороду
VL = V("volosy")
P0 = tochki(VL.data)


def pryadi_id(me):
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    L = np.arange(len(me.vertices))
    while True:
        m = np.minimum(L[e[:, 0]], L[e[:, 1]])
        N_ = L.copy()
        np.minimum.at(N_, e[:, 0], m)
        np.minimum.at(N_, e[:, 1], m)
        if (N_ == L).all():
            return np.unique(L, return_inverse=True)[1]
        L = N_[N_]


L = pryadi_id(VL.data)
kn = np.bincount(L)
cen = np.stack([np.bincount(L, P0[:, i]) / kn for i in range(3)], 1)
mx = np.full(len(kn), -9.)
np.maximum.at(mx, L, P0[:, 2])
boroda_st = (cen[:, 1] < .012) & (cen[:, 2] < 1.625)
doloy = boroda_st | (mx > 1.664)
bm = bmesh.new()
bm.from_mesh(VL.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(doloy[L])[0]], context="VERTS")
bm.to_mesh(VL.data)
bm.free()
C = cveta(VL.data)
C[:, :3] = C[:, :3] * 1.1 + .05
cveta(VL.data, C.clip(0, 1))
print("VOLOSY ostalos", (~doloy).sum(), "iz", len(kn))

# ---------- трубка
derevo = material("derevo", (.17, .055, .018), .30)
nt = derevo.node_tree
w_, r_, t_ = nt.nodes.new("ShaderNodeTexWave"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeTexCoord")
w_.inputs["Scale"].default_value, w_.inputs["Distortion"].default_value, w_.inputs["Detail"].default_value = 90, 7, 3
r_.color_ramp.elements[0].color, r_.color_ramp.elements[1].color = (.085, .024, .008, 1), (.30, .105, .034, 1)
nt.links.new(t_.outputs["Object"], w_.inputs[0])
nt.links.new(w_.outputs[0], r_.inputs[0])
nt.links.new(r_.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
ebonit, tabak = material("mundshtuk", (.008, .008, .009), .2), material("tabak", (.035, .016, .008), .95)
ugolek = material("ugolek", (.9, .16, .02), .9)
b = ugolek.node_tree.nodes["Principled BSDF"]
b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1, .18, .02, 1), 2.5
ROT, CH = np.array([.021, -.092, 1.5415]), np.array([.050, -.183, 1.497])      # рот и низ чаши
stvol = krivaya([ROT, (.0265, -.115, 1.5405), (.0350, -.140, 1.529), (.0440, -.163, 1.509), CH + [-.003, .010, .004]], 30)
kuski = [(*truba(stvol[:15], np.interp(np.arange(15), [0, 3, 14], [.0034, .0036, .0046]), 12), ebonit),
         (*truba(stvol[14:16] + 0, .0056, 14), lat), (*truba(stvol[15:], np.linspace(.0050, .0078, 15), 14), derevo)]
os_ = np.array([.08, -.10, 1.]) / np.linalg.norm([.08, -.10, 1.])
PR = [(.001, -.010), (.007, -.0092), (.012, -.006), (.0152, .001), (.0165, .010), (.0165, .022), (.0158, .034), (.0152, .040), (.0140, .0415), (.0115, .0412), (.0108, .039), (.0106, .033)]
u1 = np.cross(os_, [0, 1, 0])
u1 /= np.linalg.norm(u1)
u2 = np.cross(os_, u1)
kr = np.arange(28) * 2 * math.pi / 28
krug = lambda r, h: CH + os_ * h + r * (np.cos(kr)[:, None] * u1 + np.sin(kr)[:, None] * u2)
P = np.array([krug(*q) for q in PR])
kuski.append((P.reshape(-1, 3), setka(P), derevo))
P = np.array([krug(.0107, .034), krug(.007, .0355), krug(.001, .036)])
kuski.append((P.reshape(-1, 3), setka(P), tabak))
for i in range(9):
    q, w = R.uniform(0, 6.28), R.uniform(0, .007)
    c = CH + os_ * .0356 + w * (math.cos(q) * u1 + math.sin(q) * u2)
    kuski.append((*truba([c - os_ * .001, c + os_ * .0012], [.0017, .0009], 5), ugolek))
naruzhu(veshch("trubka", kuski, {"head": 1}))
USTYE = CH + os_ * .038

# ---------- борода и усы
kurt = V("Kurtka_2_telo").data
der = DER(me, kurt)
C = cveta(formy["Basis"])


def poverkh(x, z):
    h = der.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]
    return h.y if h else .2


setk_x, setk_z = np.linspace(-.12, .12, 61), np.linspace(1.10, 1.62, 131)
POV = np.array([[poverkh(x, z) for x in setk_x] for z in setk_z])


def pov(P):
    i = np.clip((P[..., 2] - setk_z[0]) / (setk_z[1] - setk_z[0]), 0, 129.999)
    j = np.clip((P[..., 0] - setk_x[0]) / (setk_x[1] - setk_x[0]), 0, 59.999)
    a, b = i.astype(int), j.astype(int)
    u, w = i - a, j - b
    return POV[a, b] * (1 - u) * (1 - w) + POV[a + 1, b] * u * (1 - w) + POV[a, b + 1] * (1 - u) * w + POV[a + 1, b + 1] * u * w


P = tochki(me)
N = tochki(me, "normal")
tr = np.array([[p.vertices[0], p.vertices[1], p.vertices[2]] for p in me.polygons] + [[p.vertices[0], p.vertices[2], p.vertices[3]] for p in me.polygons if len(p.vertices) > 3])
ce = P[tr].mean(1)
pl = np.linalg.norm(np.cross(P[tr[:, 1]] - P[tr[:, 0]], P[tr[:, 2]] - P[tr[:, 0]]), axis=1)
ax_ = abs(ce[:, 0])
# верхний край бороды: от виска по щеке к усам
kray = np.interp(ce[:, 1], [-.115, -.095, -.075, -.045, -.015, .005, .02], [1.530, 1.534, 1.546, 1.562, 1.586, 1.612, 1.600])
guby = (ax_ < .031) & (ce[:, 2] > 1.529) & (ce[:, 2] < 1.560)
zb = (ce[:, 2] < kray) & (ce[:, 2] > 1.482) & (ce[:, 1] < .014) & ~guby & (ax_ > -1)
zu = (ax_ < .034) & (ce[:, 2] > 1.5505) & (ce[:, 2] < 1.5665 - .22 * ax_) & (ce[:, 1] < -.07)


def korni(z, n):
    i = R.choice(np.nonzero(z)[0], n, p=pl[z] / pl[z].sum())
    w = R.dirichlet((1, 1, 1), n)
    nn = (N[tr[i]] * w[..., None]).sum(1)
    return (P[tr[i]] * w[..., None]).sum(1), nn / np.linalg.norm(nn, axis=1, keepdims=True)


S = 10
s = np.linspace(0, 1, S)[None, :, None]


def bezier(a, b, c, d):
    return (1 - s) ** 3 * a[:, None] + 3 * s * (1 - s) ** 2 * b[:, None] + 3 * s ** 2 * (1 - s) * c[:, None] + s ** 3 * d[:, None]


def boroda(n, puchki):
    g, gn = korni(zb, puchki)
    per = st(-g[:, 1], -.012, .080)                                      # спереди 1, у ушей 0
    sl = R.uniform(0, 1, puchki)                                         # слой: 0 у тела, 1 снаружи
    zk = 1.275 + .185 * (1 - per) ** 1.1 + 22 * abs(g[:, 0]) ** 2 + R.uniform(0, .035, puchki) + .02 * sl
    zk = np.minimum(zk, g[:, 2] - .035)
    k = np.stack([g[:, 0] * (1 - .23 * np.clip((g[:, 2] - zk) / .16, 0, 1)) + R.normal(0, .010, puchki), g[:, 1] - .01 - .02 * per, zk], 1)
    dl = (g[:, 2] - zk)[:, None]
    Q = bezier(g, g + gn * (.006 + (.004 + .10 * dl) * per[:, None]) - [0, 0, .012], k + np.c_[g[:, 0] * .30 * per * np.clip(dl[:, 0] / .16, 0, 1), -.012 * per, .42 * dl[:, 0]], k)
    zap = .003 + (.007 + .024 * sl)[:, None] * np.sin(np.pi * np.clip(s[..., 0] * .92 + .05, 0, 1)) ** .8 * (.35 + .65 * per[:, None])
    for _ in range(3):
        y_ = np.minimum(Q[..., 1], pov(Q) - zap)
        y_[:, 0] = Q[:, 0, 1]
        y_[:, 1:-1] = .25 * y_[:, :-2] + .5 * y_[:, 1:-1] + .25 * y_[:, 2:]
        v_ = 1 - st(abs(Q[..., 0]), .046, .064)
        Q[..., 1] = y_ * v_ + Q[..., 1] * (1 - v_)
    Q[..., 0] += np.sin(s[..., 0] * 7 + R.uniform(0, 6.3, (puchki, 1))) * .0035 * s[..., 0]      # лёгкая волна
    c, cn = korni(zb, n)
    kd = KDTree(puchki)
    for i, q in enumerate(g):
        kd.insert(q, i)
    kd.balance()
    j = np.array([kd.find_n(q, 3)[R.integers(0, 3)][1] for q in c])
    X = Q[j] + (c - g[j])[:, None] * (1 - .80 * s ** .8)
    X += R.normal(0, .0016, (n, 1, 3)) * s
    X[:, :, 2] += R.uniform(-.012, .03, (n, 1)) * s[..., 0] ** 2
    return X, sl[j]


def usy(n):
    c, cn = korni(zu, n)
    z = np.where(abs(c[:, 0]) < .002, R.choice([-1, 1], n), np.sign(c[:, 0]))
    q = abs(c[:, 0])
    k = c + np.stack([z * (.024 + .45 * q + R.uniform(0, .008, n)), .008 + .30 * q, -.013 - .55 * q - R.uniform(0, .006, n)], 1)
    X = bezier(c, c + cn * .008 + np.stack([z * .004, 0 * z, 0 * z - .002], 1), k + np.stack([-z * .004, 0 * z - .010, 0 * z + .010], 1), k)
    X[..., 1] = np.minimum(X[..., 1], pov(X) - .0045 * np.minimum(1, s[..., 0] * 4) - (.006 + R.uniform(0, .004, (n, 1))) * s[..., 0])
    return X, R.uniform(.5, 1, n)


Xb, sb = boroda(6400, 380)
protk = (Xb[..., 1] > pov(Xb) - .001) & (Xb[..., 2] < 1.485)            # ушли под ворот
Xb, sb = Xb[~protk.any(1)], sb[~protk.any(1)]
Xu, su = usy(1100)
X, sl = np.concatenate([Xb, Xu]), np.concatenate([sb, su])
rad = np.concatenate([R.uniform(.0010, .0018, len(Xb)), R.uniform(.0008, .0012, len(Xu))])
# рядом с трубкой волосков нет
ok = np.linalg.norm(X[:, :, None] - stvol[None, None, 2:], axis=3).min((1, 2)) > .0062
X, sl, rad = X[ok], sl[ok], rad[ok]
n = len(X)
T = np.gradient(X, axis=1)
T /= np.linalg.norm(T, axis=2, keepdims=True).clip(1e-9)
q = np.cross(T, [0, -1, .25])
q /= np.linalg.norm(q, axis=2, keepdims=True).clip(1e-6)
w = np.cross(T, q)
r = rad[:, None] * np.array([.65, .95, 1, 1, 1, .95, .85, .7, .45, .12])
P4 = np.stack([X + r[..., None] * (math.cos(t) * q + .7 * math.sin(t) * w) for t in np.arange(4) * math.pi / 2], 2).reshape(-1, 3)
i = np.arange(n)[:, None, None] * S * 4 + np.arange(S - 1)[None, :, None] * 4
j = np.arange(4)[None, None]
FF = np.stack([i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j], -1).reshape(-1, 4)
FF = np.concatenate([FF, np.arange(n)[:, None] * S * 4 + [3, 2, 1, 0], np.arange(n)[:, None] * S * 4 + (S - 1) * 4 + np.arange(4)])
ves = lambda P: (lambda g: {"head": 1 - g, "spine_03": g})(.60 * st(1.47 - P[:, 2], 0, .16))
BR = veshch("volosy_boroda", [(P4, FF.tolist(), VL.data.materials[0])], ves)
naruzhu(BR)
ton = np.array([.70, .69, .66]) * (R.normal(1, .13, n) * (.72 + .32 * sl))[:, None]
ton[R.uniform(size=n) < .10] *= .55                                     # отдельные тёмные волоски
vd = np.linspace(.70, 1.12, S)[None, :, None, None]
CC = np.broadcast_to(ton[:, None, None] * vd, (n, S, 4, 3)).reshape(-1, 3)
BR.data.color_attributes.new("VertexColors", "FLOAT_COLOR", "POINT")
cveta(BR.data, np.c_[CC.clip(0, .9), np.ones(len(CC))])
print("BORODA", n, "nizh", X[..., 2].min().round(3))

# ---------- квадратный компас в нагрудном кармане
PK = tochki(kurt)
mt = [m.name for m in kurt.materials]
kl = {i for p in kurt.polygons if "tyomn" in mt[p.material_index] for i in p.vertices}
kl = PK[[i for i in kl if .055 < PK[i, 0] < .2 and PK[i, 2] > 1.15 and PK[i, 1] < 0]]
kv, kn_ = kl.min(0), kl.max(0)
print("KLAPAN", kv.round(3), kn_.round(3))
kx, kz = (kv[0] + kn_[0]) / 2, kn_[2]
yk_ = poverkh(kx, (kv[2] + kn_[2]) / 2)
nk = der.ray_cast(Vector((kx, -.6, kz - .012)), Vector((0, 1, 0)))[1]
korob, belyy = material("kompas_korob", (.13, .045, .016), .35), material("kompas_shkala", (.86, .82, .70), .5)
kras, sin_ = material("kompas_krasnyy", (.75, .02, .015), .4), material("kompas_siniy", (.02, .05, .20), .4)
kuski = []
H = .029                                           # полстороны


def plita(h, y0, y1, m, f=.003):
    q = [(-h + f, -h), (h - f, -h), (h, -h + f), (h, h - f), (h - f, h), (-h + f, h), (-h, h - f), (-h, -h + f)]
    P = np.array([[(x, y, z) for x, z in q] for y in (y0, y1)])
    kuski.append((P.reshape(-1, 3), setka(P) + [tuple(range(8)), tuple(range(8, 16))], m))


def disk(r, y0, y1, m, k=32):
    t = np.arange(k) * 2 * math.pi / k
    P = np.array([np.stack([r * np.cos(t), 0 * t + y, r * np.sin(t)], 1) for y in (y0, y1)])
    kuski.append((P.reshape(-1, 3), setka(P) + [tuple(range(k)), tuple(range(k, 2 * k))], m))


plita(H, -.008, .009, korob)
plita(H - .0025, -.0092, -.007, lat)
plita(H - .0045, -.0097, -.007, korob)
t = np.linspace(0, 2 * math.pi, 49)
kuski.append((*truba(np.stack([.0225 * np.cos(t), 0 * t - .0100, .0225 * np.sin(t)], 1), .0017, 8), lat))
disk(.0222, -.0102, -.009, belyy)
for i in range(16):
    t = i * math.pi / 8
    d, dl = np.array([math.sin(t), 0, math.cos(t)]), (.0055 if i % 4 == 0 else .0028)
    kuski.append((*truba([d * (.0200 - dl) + [0, -.0104, 0], d * .0200 + [0, -.0104, 0]], .0009 if i % 4 == 0 else .0005, 6), sin_))
for s_, m in ((1, kras), (-1, sin_)):
    d, e = np.array([math.sin(.6), 0, math.cos(.6)]) * s_, np.array([math.cos(.6), 0, -math.sin(.6)])
    v = np.array([e * .0032, d * .0165, -e * .0032]) + [0, -.0120, 0]
    kuski.append((np.concatenate([v, v + [0, .0010, 0]]), [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], m))
disk(.0022, -.0130, -.0105, lat, 12)
nk = Vector((nk.x * .7, nk.y, nk.z * .5)).normalized()
osY = -nk
osX = Vector((0, 0, 1)).cross(osY) * -1
osX.normalize()
osZ = osX.cross(osY)
M = np.array(Matrix((osX, osY, osZ)).transposed()) @ np.array(Matrix.Rotation(math.radians(9), 3, "Y"))
centr = np.array([kx, yk_ + .0185, kz + .009])
kuski = [(np.asarray(v).reshape(-1, 3) @ M.T + centr, f, m) for v, f, m in kuski]
kd = KDTree(len(PK))
for i, p in enumerate(PK):
    kd.insert(p, i)
kd.balance()
kur = V("Kurtka_2_telo")
W = {}
for _, i, _ in kd.find_n((kx, yk_, kz), 12):
    for g in kur.data.vertices[i].groups:
        nm = kur.vertex_groups[g.group].name
        W[nm] = W.get(nm, 0) + g.weight
W = {k: v / sum(W.values()) for k, v in W.items()}
naruzhu(veshch("kompas", kuski, W))

# ---------- дым: три скрещённые прозрачные ленты над трубкой, в игру пойдут отдельной вещью
dym = D.materials.new("Kapitan_dym")
dym.use_nodes = True
N_, K_ = dym.node_tree.nodes, dym.node_tree.links
N_.clear()
nod = lambda t, **k: (lambda n: [setattr(n, a, b) for a, b in k.items()] and n or n)(N_.new("ShaderNode" + t))
uv, sep, mp, no, mr = nod("UVMap"), nod("SeparateXYZ"), nod("Mapping"), nod("TexNoise"), nod("MapRange")
at, um, um2 = nod("Attribute", attribute_name="Plotnost"), nod("Math", operation="MULTIPLY"), nod("Math", operation="MULTIPLY")
em, tp, mx_, ou = nod("BsdfDiffuse"), nod("BsdfTransparent"), nod("MixShader"), nod("OutputMaterial")
mp.inputs["Scale"].default_value = (2.2, 5.0, 1)
no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.0, 5, 1.6
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .36, .68
em.inputs[0].default_value = (.92, .94, .97, 1)
K_.new(uv.outputs[0], mp.inputs[0])
K_.new(mp.outputs[0], no.inputs["Vector"])
K_.new(no.outputs[0], mr.inputs["Value"])
K_.new(mr.outputs[0], um.inputs[0])
K_.new(at.outputs["Fac"], um.inputs[1])
K_.new(um.outputs[0], mx_.inputs[0])
K_.new(tp.outputs[0], mx_.inputs[1])
K_.new(em.outputs[0], mx_.inputs[2])
K_.new(mx_.outputs[0], ou.inputs[0])
HD, NZ, NX = .34, 60, 13
zz, xx = np.linspace(0, 1, NZ), np.linspace(-1, 1, NX)
os_d = USTYE + np.stack([.17 * zz ** .95 + .012 * np.sin(9 * zz + .4) * zz ** .6, -.045 * zz ** 1.2 + .010 * np.sin(7 * zz + 2) * zz ** .6, HD * zz], 1)
shir = .008 + .050 * zz ** .9
kuski, PL, UVS = [], [], []
for i in range(3):
    t = i * math.pi / 3 + zz * .8
    P = os_d[:, None] + (shir[:, None] * xx[None])[..., None] * np.stack([np.cos(t), np.sin(t), 0 * t], 1)[:, None]
    kuski.append((P.reshape(-1, 3), setka(P, False), dym))
    PL.append((.75 * ((1 - xx ** 2)[None] ** 1.6) * (st(zz, 0, .05) * (1 - st(zz, .30, 1.0)) )[:, None]).ravel())
    UVS.append(np.stack([np.broadcast_to(xx[None] * .5 + .5 + i * 3.7, (NZ, NX)), np.broadcast_to(zz[:, None], (NZ, NX))], -1).reshape(-1, 2))
DM = veshch("dym", kuski, {"head": 1})
DM.data.attributes.new("Plotnost", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(PL).astype(np.float32))
lv = np.empty(len(DM.data.loops), int)
DM.data.loops.foreach_get("vertex_index", lv)
DM.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate(UVS)[lv].astype(np.float32).ravel())
DM.visible_shadow = False

# ---------- порядок в файле
for o in D.objects:
    for k in o.data.shape_keys.key_blocks if o.type == "MESH" and o.data.shape_keys else ():
        k.value = float(k.name == "Rasslablena")
sc = bpy.context.scene
ARM.animation_data_create().action = D.actions["A_Stoit"]
if D.actions["A_Stoit"].slots:
    ARM.animation_data.action_slot = D.actions["A_Stoit"].slots[0]
sc.frame_set(1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
print("ITOGO vershin", sum(len(o.data.vertices) for o in D.objects if o.type == "MESH"), [o.name for o in D.objects])
bpy.ops.wm.save_as_mainfile(filepath=KUDA, compress=True)
