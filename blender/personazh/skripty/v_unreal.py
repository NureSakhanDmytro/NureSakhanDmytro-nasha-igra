# Готовит человека экипажа для Unreal: лёгкая сетка, запечённые текстуры, свой скелет и движение «стоит».
# blender -b --factory-startup ЧЕЛОВЕК.blend -P skripty/v_unreal.py -- ИМЯ ПАПКА_FBX
# Исходный .blend не меняется. Берётся рабочая одежда: всё видимое, кроме предметов из LISHNEE.
import bpy, bmesh, sys, os, math, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
IMYA, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
OUT = os.path.abspath(OUT)      # иначе Блендер сохраняет текстуры в корень диска
os.makedirs(OUT, exist_ok=True)
# tel, odezhda: сколько треугольников у головы с кистями и у одежды; volosy: у волос из готовых сеток
# melkie: не меньше скольких треугольников оставить мелкой вещи, если 700 мало
# pryadi: сколько волосков оставить у подробных волос и во сколько раз сделать их шире, третье число темнит цвет
NASTR = {
    "Dizelist": dict(telo=16000, odezhda=42000, volosy=0, pryadi={"Telo_volosy": (6500, 3.0), "Boroda": (7000, 3.0), "Telo_brovi": (420, 1.8)}),
    "Vrach_1": dict(telo=16000, odezhda=42000, volosy=24000, pryadi={}),
    "Vrach_2": dict(telo=16000, odezhda=40000, volosy=24000, pryadi={}),
    "Administrator": dict(telo=16000, odezhda=36000, melkie=2200, volosy=0, pryadi={"Telo_volosy": (10500, 2.3, .55), "Telo_brovi": (420, 1.8), "Telo_resnitsy": (160, 1.5), "Telo_shchetina": (1500, 1.3, .7)}),
    "Mekhanik": dict(telo=17000, odezhda=40000, melkie=1500, volosy=0, pryadi={"Telo_volosy": (8500, 2.5, .65), "Telo_usy": (2600, 2.2, .65), "Telo_brovi": (420, 1.8), "Telo_resnitsy": (160, 1.5), "Telo_shchetina": (2200, 1.3, .7)}),
    # на палубе холодно: первый и вторая в куртках. В pryadi четвёртое число: сколько граней у пряди в исходнике, пятое: сколько сечений у ленты
    "Uchenyy_1": dict(poly=True, dlina=80, cvet_pryadey=True, telo=16000, odezhda=46000, melkie=1200, volosy=5000, lishnee=("Rukavitsy", "Shapka"), pryadi={"Uchenyy_1_volosy": (99999, 1.5, 1, 4, 5), "Uchenyy_1_Kurtka_2_kap_snyat_mekh": (3600, 2.0)}),
    "Uchenyy_2": dict(poly=True, dlina=80, cvet_pryadey=True, telo=16000, odezhda=44000, volosy=5000, lishnee=("Rukavitsy", "Shapka"), pryadi={"Uchenyy_2_volosy": (99999, 1.6, 1, 4, 6)}),
    "Uchenyy_3": dict(poly=True, dlina=80, cvet_pryadey=True, telo=21000, lysina=.16, gladko="Sviter", odezhda=44000, volosy=5000, pryadi={"Uchenyy_3_volosy": (99999, 1.6, 1, 4, 4)}),
    # борода длинная, поэтому лент в ней больше; дым идёт отдельной вещью из kapitan/dym.py
    "Kapitan": dict(poly=True, dlina=40, cvet_pryadey=True, telo=20000, odezhda=46000, melkie=2600, volosy=5000, lishnee=("Rukavitsy", "Shapka", "dym"), pryadi={"Kapitan_volosy_boroda": (3600, 2.0, 1, 4, 5), "Kapitan_volosy": (99999, 1.6, 1, 4, 4)}),
}[IMYA]
LISHNEE = NASTR.get("lishnee", ("Kurtka", "Rukavitsy", "Shapka"))
R = np.random.default_rng(4)
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arm.animation_data_clear() if not bpy.data.actions else None
KM = arm.scale.x * 100          # в Unreal сантиметры, рост задан масштабом скелета
BN = [b.name for b in arm.data.bones]
src = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and not any(x in o.name for x in LISHNEE)]
if "Иней" in bpy.data.node_groups:                     # в каюте снега на одежде нет
    bpy.data.node_groups["Иней"].nodes["Сила"].outputs[0].default_value = 0
sc.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
try:
    pr.compute_device_type = "OPTIX"
except TypeError:               # видеокарты NVIDIA нет, печём на процессоре
    pass
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device, sc.cycles.samples = "GPU" if any(d.use for d in pr.devices) else "CPU", 8
bk = sc.render.bake
bk.use_selected_to_active, bk.margin, bk.normal_g = True, 0, "NEG_Y"
bk.cage_extrusion, bk.max_ray_distance = .004, .012
COL = bpy.data.collections.new("Unreal")
sc.collection.children.link(COL)
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def massiv(me):
    P = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", P)
    return P.reshape(-1, 3)


def treug(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def vesa(o):
    W = np.zeros((len(o.data.vertices), len(BN)))
    ix = {g.index: BN.index(g.name) for g in o.vertex_groups if g.name in BN}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in ix:
                W[v.index, ix[g.group]] = g.weight
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def zadat_vesa(o, W):
    o.vertex_groups.clear()
    for j, n in enumerate(BN):
        g = o.vertex_groups.new(name=n)
        q = np.round(W[:, j] * 50).astype(int)
        for lv in np.unique(q):
            if lv > 0:
                g.add(np.nonzero(q == lv)[0].tolist(), lv / 50, "REPLACE")


def podrobnyy(o):
    """Копия вещи без скелета: маски применены, кисти расслаблены."""
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks[1:]:
            k.value = float(k.name == "Rasslablena")
    for m in o.modifiers:
        if m.type == "ARMATURE":
            m.show_viewport = m.show_render = False
    o.hide_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    n = bpy.data.objects.new(o.name + "_h", me)
    for g in o.vertex_groups:
        n.vertex_groups.new(name=g.name)
    COL.objects.link(n)
    return n


def glaza_naruzhu(o):
    """Игра не рисует грани, повёрнутые от камеры. Разворачиваем их наружу, а невидимую заднюю половину глаза убираем."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    sx = {s: [f for f in bm.faces if (f.calc_center_median().x > 0) == s] for s in (True, False)}
    nazad = []
    for fs in sx.values():
        c = sum((f.calc_center_median() for f in fs), Vector()) / len(fs)
        kr = [f for f in fs if f.normal.dot(f.calc_center_median() - c) < 0]
        print("GLAZ", o.name, "vyvernuto", len(kr), "iz", len(fs))
        bmesh.ops.reverse_faces(bm, faces=kr)
        nazad += [f for f in fs if f.calc_center_median().y > c.y + .002]
    bmesh.ops.delete(bm, geom=nazad, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def napravleniya(n):
    k = np.arange(n) + .5
    z, a = 1 - 2 * k / n, k * math.pi * (1 + 5 ** .5)
    return [Vector((math.cos(x) * (1 - y * y) ** .5, math.sin(x) * (1 - y * y) ** .5, y)) for x, y in zip(a, z)]


def naruzhu(objs):
    """Целые куски сетки, повёрнутые внутрь (штанины, накладки), разворачиваем: игра рисует только лицевую сторону.
    Кусок вывернут, если снаружи видна в основном его изнанка."""
    V, F, b = [], [], 0
    for o in objs:
        V += [v.co[:] for v in o.data.vertices]
        F += [[i + b for i in p.vertices] for p in o.data.polygons]
        b += len(o.data.vertices)
    t, S = BVHTree.FromPolygons(V, F), napravleniya(48)
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bylo, doloy, vsego = set(), [], 0
        for f0 in bm.faces:
            if f0 in bylo:
                continue
            kus, st = [], [f0]
            bylo.add(f0)
            while st:
                f = st.pop()
                kus.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in bylo:
                            bylo.add(g)
                            st.append(g)
            vsego += 1
            l = r = 0
            for f in kus[::max(1, len(kus) // 150)]:
                c, n = f.calc_center_median(), f.normal
                for d in S:
                    q = d.dot(n)
                    if abs(q) > .2 and t.ray_cast(c + n * math.copysign(.0006, q), d, 3)[0] is None:
                        if q > 0:
                            l += 1
                        else:
                            r += 1
            if r > 2 * l and r > 5:
                doloy.append((len(kus), r, l))
                bmesh.ops.reverse_faces(bm, faces=kus)
        if doloy:
            print("VYVERNUTY", o.name, "kuskov", len(doloy), "iz", vsego, sorted(doloy, reverse=True)[:8], flush=True)
            bm.to_mesh(o.data)
        bm.free()


def cvet_mat(m):
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        return np.array([.5, .5, .5])
    v = b.inputs["Base Color"]
    if v.is_linked and v.links[0].from_node.type == "MIX":        # пятнистый цвет: берём середину
        x = v.links[0].from_node
        return np.mean([i.default_value[:3] for i in x.inputs if i.type == "RGBA" and i.enabled], 0)
    return np.array(v.default_value[:3])


def lenty(o, skolko, shir, svet=1, st=3, sech=3):
    """Подробные трёхгранные волоски превращаются в плоские ленты: три сечения, цвет в вершинах."""
    me = o.data
    P, W = massiv(me), vesa(o)
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    L = np.arange(len(P))
    while True:
        m = np.minimum(L[e[:, 0]], L[e[:, 1]])
        N = L.copy()
        np.minimum.at(N, e[:, 0], m)
        np.minimum.at(N, e[:, 1], m)
        N = N[N]
        if (N == L).all():
            break
        L = N
    np_ = len(me.polygons)
    mi, lt, lv = np.empty(np_, int), np.empty(np_, int), np.empty(len(me.loops), int)
    me.polygons.foreach_get("material_index", mi)
    me.polygons.foreach_get("loop_total", lt)
    me.loops.foreach_get("vertex_index", lv)
    vm = np.zeros(len(P), int)
    vm[lv] = np.repeat(mi, lt)
    u, inv, cnt = np.unique(L, return_inverse=True, return_counts=True)
    vsego = len(u)
    V, F, C, WW, NN, b = [], [], [], [], [], 0
    for c in np.unique(cnt):
        if c % st or c > NASTR.get("dlina", 40):
            print("PROPUSK", o.name, c, (cnt == c).sum())
            continue
        iv = np.nonzero(cnt[inv] == c)[0]
        iv = iv[np.argsort(L[iv], kind="stable")].reshape(-1, c // st, st)
        iv = iv[R.uniform(size=len(iv)) < skolko / vsego]
        kol = np.unique(np.linspace(0, c // st - 1, sech).round().astype(int))
        ctr = P[iv].mean(2)[:, kol]
        r = np.linalg.norm(P[iv[:, kol]] - ctr[:, :, None], axis=3).mean(2) * shir
        T = np.gradient(ctr, axis=1)
        T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9)
        q0 = ctr[:, :1]
        nar = q0 - (np.array([0, .01, .40]) + q0 * [0, 0, .75])
        nar /= np.linalg.norm(nar, axis=2, keepdims=True)
        n = nar - T * (nar * T).sum(2, keepdims=True) + .02
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        w = np.cross(T, n)
        ug = R.uniform(-.7, .7, (len(iv), 1, 1))
        w = w * np.cos(ug) + n * np.sin(ug)
        k = len(kol)
        ix = np.arange(len(iv) * k * 2).reshape(-1, k, 2) + b
        F.append(np.stack([ix[:, :-1, 0], ix[:, 1:, 0], ix[:, 1:, 1], ix[:, :-1, 1]], -1).reshape(-1, 4))
        V.append(np.stack([ctr + w * r[..., None], ctr - w * r[..., None]], 2).reshape(-1, 3))
        NN.append(np.repeat(n[:, :, None], 2, 2).reshape(-1, 3))
        base = np.array([cvet_mat(x) for x in me.materials])[vm[iv[:, 0, 0]]]
        if NASTR.get("cvet_pryadey") and me.color_attributes and me.color_attributes[0].domain == "POINT":      # у волос свой цвет в вершинах
            a = np.empty(len(P) * 4, np.float32)
            me.color_attributes[0].data.foreach_get("color", a)
            base = a.reshape(-1, 4)[iv][..., :3].mean((1, 2))
        yark = svet * R.uniform(.75, 1.3, (len(iv), 1, 1, 1)) * np.linspace(.72, 1.1, k)[None, :, None, None]
        C.append(np.broadcast_to(base[:, None, None] * yark, (len(iv), k, 2, 3)).reshape(-1, 3))
        WW.append(np.repeat(W[iv[:, kol, 0]][:, :, None], 2, 2).reshape(-1, len(BN)))
        b += len(iv) * k * 2
    me2 = bpy.data.meshes.new(o.name + "_lenty")
    me2.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist())
    n = bpy.data.objects.new(me2.name, me2)
    COL.objects.link(n)
    a = me2.color_attributes.new("Cvet", "FLOAT_COLOR", "POINT")
    C = np.concatenate(C)
    a.data.foreach_set("color", np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    zadat_vesa(n, np.concatenate(WW))
    me2.polygons.foreach_set("use_smooth", np.ones(len(me2.polygons), bool))
    me2.normals_split_custom_set_from_vertices(np.concatenate(NN).tolist())
    return n


def uprostit(o, dolya, litso=False):
    n = o.copy()
    n.data = o.data.copy()
    COL.objects.link(n)
    bpy.ops.object.select_all(action="DESELECT")
    n.select_set(True)
    bpy.context.view_layer.objects.active = n
    n.modifiers.new("w", "WELD").merge_threshold = .00005
    if NASTR.get("gladko", "-") in o.name:            # крупная вязка при упрощении даёт ямы: сглаживаем, узор остаётся в карте нормалей
        g = n.modifiers.new("g", "SMOOTH")
        g.factor, g.iterations = .5, 30
        P, kr = massiv(n.data), np.zeros(len(n.data.edges), int)
        ek = {e.key: e.index for e in n.data.edges}
        for p in n.data.polygons:
            for k in p.edge_keys:
                kr[ek[k]] += 1
        ves = np.clip((1.33 - P[:, 2]) / .05, 0, 1)      # ворот и края не трогаем, иначе появятся щели
        for e in n.data.edges:
            if kr[e.index] < 2:
                ves[list(e.vertices)] = 0
        q = n.vertex_groups.new(name="_gladko")
        for lv in np.unique(np.round(ves, 1)):
            if lv > 0:
                q.add(np.nonzero(np.round(ves, 1) == lv)[0].tolist(), float(lv), "REPLACE")
        g.vertex_group = "_gladko"
    d = n.modifiers.new("d", "DECIMATE")
    d.ratio, d.use_collapse_triangulate = min(1, dolya), True
    if litso:            # лицу больше сетки, затылку и шее меньше
        P = massiv(n.data)
        g = n.vertex_groups.new(name="_lico")
        z = P[:, 2].max()
        f = (P[:, 1] < -.045) & (P[:, 2] > z - .30) | (P[:, 2] > z - NASTR.get("lysina", 0))      # лысую макушку не гранить
        g.add(np.nonzero(~f)[0].tolist(), 1.0, "REPLACE")
        g.add(np.nonzero(f)[0].tolist(), .25, "REPLACE")
        d.vertex_group, d.vertex_group_factor = "_lico", 1.0
    for m in [m.name for m in n.modifiers if m.name in ("w", "g", "d")]:
        bpy.ops.object.modifier_apply(modifier=m)
    if "_gladko" in n.vertex_groups:
        n.vertex_groups.remove(n.vertex_groups["_gladko"])
    if litso:
        n.vertex_groups.remove(n.vertex_groups["_lico"])
    return n


def poly_za_bedrami(o):
    """Кости pola_ двигает только герой. У экипажа низ длинной куртки ведут бёдра, иначе при ходьбе нога проходит сквозь ткань."""
    W, P = vesa(o), massiv(o.data)
    st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    pl = [j for j, n in enumerate(BN) if n.startswith("pola_")]
    W[:, BN.index("pelvis")] += W[:, pl].sum(1)
    W[:, pl] = 0
    k = .92 * st(-P[:, 2], -.95, -.72)
    l = st(P[:, 0] * np.sign(arm.data.bones["thigh_l"].head_local.x), -.07, .07)
    W *= 1 - k[:, None]
    W[:, BN.index("thigh_l")] += k * l
    W[:, BN.index("thigh_r")] += k * (1 - l)
    zadat_vesa(o, W)
    print("POLY", o.name, int((k > 0).sum()), "iz", len(k))


def utopit(niz, verkh, glub=.007):
    """Вещь под халатом опускаем глубже, чтобы упрощённая сетка его не протыкала."""
    t = BVHTree.FromPolygons([v.co[:] for v in verkh.data.vertices], [p.vertices[:] for p in verkh.data.polygons])
    k = 0
    for v in niz.data.vertices:
        c, n = v.co, v.normal
        q, _, _, d = t.ray_cast(c - n * .008, n, .035)
        if q is not None:
            v.co = c - n * glub
            k += 1
    print("UTOPLENO", niz.name, k, "iz", len(niz.data.vertices))


def ubrat_skrytoe(objs, eschyo):
    """Удаляет грани, которых не видно ни с одной стороны: свитер под комбинезоном, тело под одеждой."""
    V, F, b = [], [], 0
    for o in objs + eschyo:
        V += [v.co[:] for v in o.data.vertices]
        F += [[i + b for i in p.vertices] for p in o.data.polygons]
        b += len(o.data.vertices)
    t = BVHTree.FromPolygons(V, F)
    S = napravleniya(64)
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        vid = set()
        for f in bm.faces:
            c, n = f.calc_center_median(), f.normal
            if any(abs(d.dot(n)) > .08 and t.ray_cast(c + n * math.copysign(.0012, d.dot(n)) + d * .0004, d, 3)[0] is None for d in S):
                vid.add(f)
        for _ in range(3):                      # запас вокруг видимого, чтобы при движении не было дыр
            vid |= {g for f in vid for v in f.verts for g in v.link_faces}
        doloy = [f for f in bm.faces if f not in vid]
        print("SKRYTO", o.name, len(doloy), "iz", len(bm.faces))
        bmesh.ops.delete(bm, geom=doloy, context="FACES")
        bm.to_mesh(o.data)
        bm.free()


def izluch(m, chto):
    """Временно светим цветом или шероховатостью, чтобы запечь без света."""
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    if not b:
        print("BEZ PRINCIPLED", m.name)
        return
    e = nt.nodes.get("_em") or nt.nodes.new("ShaderNodeEmission")
    e.name = "_em"
    for l in list(e.inputs[0].links):
        nt.links.remove(l)

    def vzyat(vhod, kuda):
        if vhod.is_linked:
            nt.links.new(vhod.links[0].from_socket, kuda)
        else:
            kuda.default_value = vhod.default_value
    if chto == "cvet":
        vzyat(b.inputs["Base Color"], e.inputs[0])
    elif chto == "orm":
        c = nt.nodes.get("_orm") or nt.nodes.new("ShaderNodeCombineColor")
        c.name = "_orm"
        c.inputs[0].default_value = 1
        vzyat(b.inputs["Roughness"], c.inputs[1])
        vzyat(b.inputs["Metallic"], c.inputs[2])
        nt.links.new(c.outputs[0], e.inputs[0])
    nt.links.new((b if chto == "normal" else e).outputs[0], out.inputs[0])


def zalit(im):
    """Растягивает цвет за края кусков развёртки, иначе в игре по швам видны пятна."""
    n = im.size[0]
    A = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(A)
    A = A.reshape(n, n, 4)
    ok = A[..., 3] > .5
    C = A[..., :3] * ok[..., None]
    sr = C[ok].mean(0)
    print("ZAPOLNENO", im.name, round(float(ok.mean()), 2))
    for _ in range(48):
        s, k = np.zeros_like(C), np.zeros((n, n), np.float32)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            s += np.roll(C, d, ax)
            k += np.roll(ok, d, ax)
        new = ~ok & (k > 0)
        if not new.any():
            break
        C[new] = s[new] / k[new][:, None]
        ok |= new
    C[~ok] = sr
    im.pixels.foreach_set(np.dstack([C, np.ones((n, n), np.float32)]).ravel())


def razlozhit(objs, tex):
    """Каждая вещь получает свой прямоугольник текстуры: издалека цвета соседних вещей не смешиваются."""
    gr = {}
    for o in objs:
        k = next((x for x in ("Kombinezon", "Khudi", "khalat", "Sviter", "Shtany", "Botinki", "golova", "kist", "glaz", "sumka", "kompas", "furazhka", "trubka") if x in o.name), "raznoe")
        gr.setdefault("Sviter" if "Telo_tors" in o.name else k, []).append(o)
    pl = sorted((({"glaz": 12, "kompas": 8, "furazhka": 2, "trubka": 4}.get(k, 1) * sum(f.area for o in g for f in o.data.polygons) ** .8, k) for k, g in gr.items()), reverse=True)

    def delit(q, x, y, w, h):
        if len(q) == 1:
            return {q[0][1]: (x, y, w, h)}
        vs = sum(a for a, _ in q)
        i = min(range(1, len(q)), key=lambda i: abs(sum(a for a, _ in q[:i]) / vs - .5))
        d = sum(a for a, _ in q[:i]) / vs
        if w >= h:
            return delit(q[:i], x, y, w * d, h) | delit(q[i:], x + w * d, y, w * (1 - d), h)
        return delit(q[:i], x, y, w, h * d) | delit(q[i:], x, y + h * d, w, h * (1 - d))
    zaz = 8 / tex
    for k, (x, y, w, h) in delit(pl, 0, 0, 1, 1).items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in gr[k]:
            o.select_set(True)
        bpy.context.view_layer.objects.active = gr[k][0]
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=3 / tex / min(w, h), shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        U = []
        for o in gr[k]:
            u = np.empty(len(o.data.loops) * 2, np.float32)
            o.data.uv_layers[0].data.foreach_get("uv", u)
            U.append(u.reshape(-1, 2))
        a = np.concatenate(U)
        mn, mx = a.min(0), a.max(0)
        for o, u in zip(gr[k], U):
            u = (u - mn) / (mx - mn) * [w - 2 * zaz, h - 2 * zaz] + [x + zaz, y + zaz]
            o.data.uv_layers[0].data.foreach_set("uv", u.astype(np.float32).ravel())
        print("UCHASTOK", k, [round(q, 2) for q in (x, y, w, h)])


def zapech(pary, chast, tex):
    mt = bpy.data.materials.new("MI_%s_%s" % (IMYA, chast))
    mt.use_nodes = True
    for _, n in pary:
        n.data.materials.clear()
        n.data.materials.append(mt)
        n.data.polygons.foreach_set("material_index", np.zeros(len(n.data.polygons), int))
        n.data.polygons.foreach_set("use_smooth", np.ones(len(n.data.polygons), bool))
        for uv in list(n.data.uv_layers):
            n.data.uv_layers.remove(uv)
        n.data.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    for _, n in pary:
        n.select_set(True)
    bpy.context.view_layer.objects.active = pary[0][1]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(86), island_margin=0, area_weight=.3)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    razlozhit([n for _, n in pary], tex)
    te = mt.node_tree.nodes.new("ShaderNodeTexImage")
    mt.node_tree.nodes.active = te
    mats = {m for h, _ in pary for m in h.data.materials if m}
    for chto, suf in (("cvet", "D"), ("normal", "N"), ("orm", "ORM")):
        im = bpy.data.images.new("T_%s_%s_%s" % (IMYA, chast, suf), tex, tex, alpha=True)
        im.colorspace_settings.name = "sRGB" if suf == "D" else "Non-Color"
        im.generated_color = (.5, .5, 1, 0) if suf == "N" else (0, 0, 0, 0)
        te.image = im
        for m in mats:
            izluch(m, chto)
        for h, n in pary:
            bpy.ops.object.select_all(action="DESELECT")
            h.hide_render = False
            h.select_set(True)
            n.select_set(True)
            bpy.context.view_layer.objects.active = n
            bpy.ops.object.bake(type="NORMAL" if suf == "N" else "EMIT", use_clear=False)
        zalit(im)
        im.filepath_raw = os.path.join(OUT, im.name + ".png")
        im.file_format = "PNG"
        im.save()
    return mt


t0 = time.time()
telo, odezhda, volosy = [], [], []
for o in src:
    h = podrobnyy(o)
    if len(h.data.materials) and any(m and "Стекло" in m.name for m in h.data.materials):      # линзы очков в игре не нужны
        bm = bmesh.new()
        bm.from_mesh(h.data)
        st = [i for i, m in enumerate(h.data.materials) if m and "Стекло" in m.name]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in st], context="FACES")
        bm.to_mesh(h.data)
        bm.free()
    pr_ = next((v for k, v in NASTR["pryadi"].items() if o.name.startswith(k)), None)
    if pr_:
        volosy.append(lenty(h, *pr_))
    elif "volosy" in o.name or "brovi" in o.name:
        volosy.append((h, "gotovye"))
    elif any(x in o.name.lower() for x in ("golova", "kist", "glaz")):
        if "glaz" in o.name.lower():
            glaza_naruzhu(h)
        telo.append(h)
    else:
        odezhda.append(h)
naruzhu([h for h in telo + odezhda if "glaz" not in h.name.lower()])
n_ = sum(treug(x[0]) for x in volosy if isinstance(x, tuple))
for i, x in enumerate(volosy):
    if isinstance(x, tuple):
        volosy[i] = uprostit(x[0], NASTR["volosy"] / n_)
        c = volosy[i].data.color_attributes
        c[0].name = "Cvet"
print("VOLOSY", [(o.name, treug(o)) for o in volosy], round(time.time() - t0, 1), flush=True)
gt, go = [h for h in telo if "glaz" in h.name.lower()], sum(treug(h) for h in telo if "glaz" not in h.name.lower())
pt = [(h, uprostit(h, 1 if h in gt else NASTR["telo"] / go, "golova" in h.name)) for h in telo]
gs = sum(treug(h) for h in odezhda)
po = [(h, uprostit(h, max(NASTR["odezhda"] / gs, min(1, NASTR.get("melkie", 700) / treug(h))))) for h in odezhda]
khalat = next((n for h, n in po if "khalat" in h.name), None)
if khalat:
    for h, n in po:
        if "Sviter" in h.name or "Telo_tors" in h.name:
            utopit(n, khalat)
ubrat_skrytoe([n for h, n in pt + po if h not in gt], [n for h, n in pt if h in gt])
po = [(h, n) for h, n in po if len(n.data.polygons)]
pt = [(h, n) for h, n in pt if len(n.data.polygons)]
zapech(pt, "telo", 1024)
print("TELO", round(time.time() - t0, 1), flush=True)
zapech(po, "odezhda", 2048)
print("ODEZHDA", round(time.time() - t0, 1), flush=True)
mv = bpy.data.materials.new("MI_%s_volosy" % IMYA)
for o in volosy:
    o.data.materials.clear()
    o.data.materials.append(mv)
    o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), int))
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
vse = [n for _, n in pt + po] + volosy
if NASTR.get("poly"):
    for _, n in po:
        if "Kurtka" in n.name and "telo" in n.name or any(x in n.name for x in ("khalat", "pugovitsy")):
            poly_za_bedrami(n)
# скелет в сантиметрах: те же 22 кости и корень
ad = bpy.data.armatures.new("Armature")
SK = bpy.data.objects.new("Armature", ad)
sc.collection.objects.link(SK)
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = SK
SK.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
e = ad.edit_bones.new("root")
e.head, e.tail = (0, 0, 0), (0, 0, 10)
for b in arm.data.bones:
    e = ad.edit_bones.new(b.name)
    e.head, e.tail = b.head_local * KM, b.tail_local * KM
    e.matrix = Matrix.Translation(b.head_local * KM) @ b.matrix_local.to_3x3().to_4x4()
    e.length = b.length * KM
    e.parent = ad.edit_bones[b.parent.name if b.parent else "root"]
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT")
for o in vse:
    for a in [a.name for a in o.data.color_attributes if a.name != "Cvet"]:
        o.data.color_attributes.remove(o.data.color_attributes[a])
    if "Cvet" not in o.data.color_attributes:
        c = o.data.color_attributes.new("Cvet", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", np.ones(len(o.data.vertices) * 4, np.float32))
    o.data.color_attributes.active_color = o.data.color_attributes["Cvet"]
    o.data.transform(Matrix.Scale(KM, 4))
    o.select_set(True)
bpy.context.view_layer.objects.active = vse[0]
bpy.ops.object.join()
T = vse[0]
T.name = T.data.name = "SK_" + IMYA
T.parent = SK
T.modifiers.clear()
T.modifiers.new("s", "ARMATURE").object = SK
print("ITOGO", IMYA, treug(T), "materialy", [m.name for m in T.data.materials], "rost", round(max(v.co.z for v in T.data.vertices), 1))
sc.unit_settings.system, sc.unit_settings.scale_length = "METRIC", .01


def fbx(objs, path, anim):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=anim, bake_anim_use_all_bones=True,
                             bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0,
                             mesh_smooth_type="FACE", use_tspace=False, use_mesh_modifiers=False, armature_nodetype="NULL", colors_type="LINEAR")


fbx([T, SK], os.path.join(OUT, "SK_%s.fbx" % IMYA), False)
act = next(a for a in bpy.data.actions if a.name.lower().endswith("stoit"))
arm.animation_data_create().action = act
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
arm.hide_viewport = False
SK.animation_data_create().action = bpy.data.actions.new("A_Stoit_igra")
f1 = int(act.frame_range[1])
for i, f in enumerate(range(0, f1 + 1, 2)):         # 60 кадров в секунду превращаем в 30
    sc.frame_set(f)
    for b in arm.pose.bones:
        q = SK.pose.bones[b.name]
        q.rotation_mode = "QUATERNION"
        q.rotation_quaternion = b.matrix_basis.to_quaternion()
        q.location = b.matrix_basis.to_translation() * KM
        q.keyframe_insert("rotation_quaternion", frame=i)
        q.keyframe_insert("location", frame=i)
sc.render.fps, sc.frame_start, sc.frame_end = 30, 0, i
fbx([SK], os.path.join(OUT, "A_%s_Stoit.fbx" % IMYA), True)
arm.hide_render = True
for o in bpy.data.objects:
    if o.type == "MESH" and o != T:
        o.hide_render = o.hide_viewport = True
# сохраняем готовое рядом с FBX, чтобы можно было посмотреть
for n, s in (("telo", "D"), ("odezhda", "D")):
    m = bpy.data.materials["MI_%s_%s" % (IMYA, n)]
    N, K = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
    te = next(x for x in N if x.type == "TEX_IMAGE")
    te.image = bpy.data.images["T_%s_%s_D" % (IMYA, n)]
    K.new(te.outputs[0], b.inputs["Base Color"])
mv.use_nodes = True
v = mv.node_tree.nodes.new("ShaderNodeVertexColor")
v.layer_name = "Cvet"
mv.node_tree.links.new(v.outputs[0], next(x for x in mv.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "proverka_%s.blend" % IMYA), copy=True)
print("VSE", round(time.time() - t0, 1))
