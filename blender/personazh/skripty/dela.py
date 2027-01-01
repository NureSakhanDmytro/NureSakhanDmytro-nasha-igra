# Движения для дел экипажа: спокойный шаг, готовка, ремонт, бумаги, разговор. Пишет FBX для Unreal.
# blender -b --factory-startup ЧЕЛОВЕК.blend -P skripty/dela.py -- ИМЯ ПАПКА [Delo,Delo...] [foto]
# Длину рук скрипт берёт из самого скелета, поэтому для каждого человека движения свои. ИМЯ "Obshchee" и povar_skelet.blend: люди с руками как у героя.
import bpy, sys, os, math
import numpy as np
from mathutils import Matrix, Vector
A_ = sys.argv[sys.argv.index("--") + 1:]
IMYA, OUT = A_[:2]
os.makedirs(OUT, exist_ok=True)
FPS = 30
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
M = arm.scale.x                       # рост человека задан масштабом скелета
KM = M * 100                          # в Unreal сантиметры
BONES = [b for b in arm.data.bones if not b.name.startswith("pola_") and b.name != "root"]
REST = {b.name: (np.array(b.head_local), np.array(b.tail_local), b.parent.name if b.parent and b.parent.name != "root" else None) for b in BONES}
R3 = lambda ax, d: np.array(Matrix.Rotation(math.radians(d), 3, ax))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
V = lambda *a: np.array(a, float)
TAU = 2 * math.pi
sn = lambda x: math.sin(TAU * x)
cs = lambda x: math.cos(TAU * x)


def ed(v):
    return v / np.linalg.norm(v)


def os_(z, f):
    """Оси: вдоль z, f вбок от него."""
    z = ed(z)
    f = ed(f - z * f.dot(z))
    return np.stack([np.cross(f, z), f, z], 1)


def tochka(f, r, h):
    """Точка перед человеком в метрах: вперёд, вправо, высота."""
    return V(-r, -f, h) / M


def napr(f, r, h):
    return ed(V(-r, -f, h))


def koleno(H, W, d, an, stopa, pole):
    th, ca, fo, ba = "thigh" + d, "calf" + d, "foot" + d, "ball" + d
    hip, an0, fw = H[th], REST[fo][0], V(0, -1, 0)
    l1, l2 = np.linalg.norm(REST[ca][0] - REST[th][0]), np.linalg.norm(an0 - REST[ca][0])
    D = an - hip
    r = np.linalg.norm(D)
    if r > (l1 + l2) * .9985:
        an = hip + D / r * (l1 + l2) * .9985
        D = an - hip
        r = np.linalg.norm(D)
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    u = D / r
    pole = ed(pole - u * pole.dot(u))
    kn = hip + u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0))
    W[th] = os_(kn - hip, pole) @ os_(REST[ca][0] - REST[th][0], fw).T
    W[ca] = os_(an - kn, pole) @ os_(an0 - REST[ca][0], fw).T
    H[ca], H[fo], W[fo] = kn, an, stopa


def ruka(H, W, d, kist, palcy, bolshoy, lokot, imya):
    """Кисть ставим в точку, палцы и большой палец смотрят куда сказано, локоть уходит в сторону lokot."""
    s = 1 if d == "_l" else -1
    up, lo, ha = "upperarm" + d, "lowerarm" + d, "hand" + d
    pl = H[up]
    l1, l2 = np.linalg.norm(REST[lo][0] - REST[up][0]), np.linalg.norm(REST[ha][0] - REST[lo][0])
    D = kist - pl
    r = np.linalg.norm(D)
    if r > (l1 + l2) * .985:
        NE[imya + d] = max(NE.get(imya + d, 0), r - (l1 + l2) * .985)
        D *= (l1 + l2) * .985 / r
        r = np.linalg.norm(D)
    r = max(r, abs(l1 - l2) + .05)
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    u = ed(D)
    p = V(s * lokot[0], lokot[1], lokot[2])
    p = ed(p - u * p.dot(u))
    el = pl + u * x + p * math.sqrt(max(l1 * l1 - x * x, 0))
    ki = pl + u * r
    e0, w0 = REST[lo][0] - REST[up][0], REST[ha][0] - REST[lo][0]
    u0 = ed(REST[ha][0] - REST[up][0])
    p0 = ed(e0 - u0 * e0.dot(u0))                    # куда локоть смотрит в исходной позе
    W[up] = os_(el - pl, p) @ os_(e0, p0).T
    lo_sgib = os_(ki - el, p) @ os_(w0, p0).T
    f0, b0 = REST[ha][1] - REST[ha][0], V(0, -1, 0)
    kistW = os_(palcy, bolshoy) @ os_(f0, b0).T
    # предплечье берёт половину скручивания кисти, иначе запястье выглядит выжатым
    b = kistW @ b0
    lo_kist = os_(ki - el, b) @ os_(w0, b0).T
    a = Matrix(lo_sgib.tolist()).to_quaternion()
    q = Matrix(lo_kist.tolist()).to_quaternion()
    W[lo] = np.array(a.slerp(q, .5).to_matrix())
    W[ha] = kistW
    H[lo], H[ha] = el, ki


def shag(p, g):
    """Щиколотка и наклон стопы в фазе шага. Земля едет назад со скоростью v, поэтому стопа не скользит."""
    T, v, op = g["T"], g["v"] / M, g["opora"]
    A, PY, NO = V(0, .030, .10), V(0, .085, 0), V(0, -.110, 0)

    def t_(p):
        u = p / op
        if u < g["pyatka"]:
            ug, O = g["udar"] * (1 - sm(0, g["pyatka"], u)), PY
        else:
            ug, O = -g["tolchok"] * sm(g["podyom"], 1, u) ** 1.3, NO
        return O + R3("X", -ug) @ (A - O) + V(0, -(v * T * op * .5 + g["vpered"] - v * T * p), 0), ug
    if p <= op:
        return t_(p)
    e = 1e-3
    (a0, u0), (am, _), (a1, u1), (ap, _) = t_(op), t_(op - e), t_(0), t_(e)
    L = 1 - op
    t = (p - op) / L
    m0, m1 = (a0 - am) / e * L * g["mah"], (ap - a1) / e * L * g["mah"]
    a = (2 * t ** 3 - 3 * t * t + 1) * a0 + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * a1 + (t ** 3 - t * t) * m1
    a = a + V(0, 0, g["vysota"] * math.sin(math.pi * t) ** 1.5)
    return a, u0 + (u1 - u0) * sm(.1, .9, t)


def kadr(imya, g, p):
    """Повороты и начала костей в фазе p от 0 до 1."""
    W, H = {}, {}
    idet, sidit = "v" in g, g.get("sidit", 0)
    q = lambda n: g[n](p) if callable(g.get(n)) else g.get(n, 0)
    yaw = g.get("taz_povorot", 1) * cs(p - .024)
    kren = -g.get("taz_kren", .8) * sn(p + .02) + q("bedro")
    nak = q("naklon")                                # на сколько градусов корпус наклонён вперёд
    kt = 1 if g.get("pryamo") else .35              # pryamo: корпус наклоняется целиком от таза и не сгибается, чтобы фартук не протыкало
    W["pelvis"] = R3("Z", -yaw) @ R3("Y", kren) @ R3("X", nak * kt if not sidit else 0)
    bob = g.get("podskok", 0) * cs(2 * (p - .29))
    H["pelvis"] = REST["pelvis"][0] + V(g.get("kachka", .008) * sn(p + .02) + q("sdvig"), -g.get("taz_vpered", 0) + math.sin(math.radians(nak)) * .10, -g.get("prisest", .012) - (1 - math.cos(math.radians(nak))) * .2 + bob)
    if sidit:
        H["pelvis"] = REST["pelvis"][0] * V(1, 1, 0) + V(0, 0, sidit / M)

    def dal(n):
        a, _, pr = REST[n]
        if n not in H:
            H[n] = H[pr] + W[pr] @ (a - REST[pr][0])
        return H[n]
    vd = 1.3 * sn(p * g.get("vdohov", 1))
    gr = q("grud")
    for n, k in (("spine_01", .33), ("spine_02", .66), ("spine_03", 1.)):
        W[n] = R3("Z", -yaw * (1 - k) + (gr + g.get("grud_mah", .6) * cs(p - .04)) * k) @ R3("Y", kren * (1 - k)) @ R3("X", nak * (kt + (1 - kt) * k) + g.get("spina", 1.5) - vd * k)
        dal(n)
    gy, gv = q("vzglyad"), q("golova_vniz")          # куда повёрнута голова и на сколько опущена
    W["neck_01"] = R3("Z", gr * .5 + gy * .4) @ R3("X", nak * .8 + gv * .45)
    dal("neck_01")
    W["head"] = R3("Z", gr * .3 + gy) @ R3("Y", q("golova_nabok")) @ R3("X", nak * .45 + gv + g.get("kivok", 0) * cs(2 * p))
    dal("head")
    ROT[:] = [H["head"] + W["head"] @ (V(0, -.104, 1.542) - REST["head"][0])]      # где сейчас рот, это нужно движению «ест»
    IK = g["ruki"](p) if "ruki" in g else {}
    for d, s, ph in (("_l", 1, p), ("_r", -1, (p + .5) % 1)):
        dal("thigh" + d)
        noski = R3("Z", s * g.get("noski", 7))
        x0 = REST["foot" + d][0][0]
        if idet:
            a, ug = shag(ph, g)
            a = a + V(x0 * (1 - g["uzhe"]), 0, 0)
        elif sidit:
            a, ug = V(x0 * 1.05, -.40 + s * .05, .10), 0.
        else:
            nv, nn = g.get("nogi", (0, 0)), 0.
            a, ug = V(x0 + s * .012 + s * g.get("shire", 0), .030 - nv[0 if s > 0 else 1] / M + s * .012, .10), nn
        koleno(H, W, d, a, noski @ R3("X", -ug), V(s * .16, -1, .6 if sidit else 0))
        dal("ball" + d)
        W["ball" + d] = noski @ R3("X", -ug * (.45 if ug < 0 else 1) if not idet or ph <= g["opora"] else -ug * .8)
        # рука: качается при ходьбе или занята делом
        cl, up, lo, ha = "clavicle" + d, "upperarm" + d, "lowerarm" + d, "hand" + d
        m = cs(ph + .5 - .055)
        W[cl] = W["spine_03"] @ R3("Y", -s * (vd * .8 + g.get("plechi", 0))) @ R3("Z", s * g.get("plecho", 0) * m)
        dal(cl)
        dal(up)
        if d in IK:
            k = IK[d]
            ruka(H, W, d, k[0], k[1], k[2], k[3] if len(k) > 3 else (.45, .55, -1), imya)
            continue
        W[up] = W["spine_03"] @ R3("X", nak * .8 + g.get("ruka_nazad", 2) - g.get("ruka_mah", 1) * m) @ R3("Y", s * g.get("ruka_k_telu", 5))
        dal(lo)
        ax = Vector(ed(np.cross(REST[lo][0] - REST[up][0], V(0, -1, 0))))
        W[lo] = W[up] @ np.array(Matrix.Rotation(math.radians(g.get("lokot", 7) + g.get("lokot_mah", 1.5) * (.5 + .5 * cs(ph + .5 - .12))), 3, ax)) @ np.array(Matrix.Rotation(math.radians(s * 8), 3, Vector(ed(REST[lo][0] - REST[up][0]))))
        dal(ha)
        W[ha] = W[lo]
    return W, H


# --- Дела. Точки рук в метрах от середины стоп: вперёд, вправо, высота. Высоты взяты с мебели корабля. ---
VPER, VNIZ, VVERH = napr(1, 0, 0), napr(0, 0, -1), napr(0, 0, 1)


def meshaet(p):       # ложка ходит по кругу в сковороде, левая рука держит край плиты
    a = TAU * p * 4
    return {"_r": (tochka(.42 + .035 * math.cos(a), .04 + .045 * math.sin(a), 1.20 + .03 * sm(.70, .78, p) * sm(1, .9, p)), napr(.75, -.1, -.6), napr(.5, -.5, .6)),
            "_l": (tochka(.36, -.27, 1.00), napr(.8, .1, -.45), napr(.2, .9, .2))}


def rubit(p):         # нож часто стучит по доске и понемногу сдвигается, левая придерживает
    u = (p * 2) % 1
    st = abs(math.sin(math.pi * p * 16)) * sm(0, .06, u) * sm(1, .86, u)
    return {"_r": (tochka(.40 - .015 * st, .10 - .06 * u * sm(1, .9, u), 1.045 + .055 * st), napr(.8, -.35, -.25 + .30 * st), napr(.35, -.2, .9)),
            "_l": (tochka(.45, -.13 - .03 * u * sm(1, .9, u), 1.03), napr(.65, .55, -.5), napr(.3, .8, .4))}


def moet(p):          # моет руки: кисти трутся друг о друга под краном
    a = TAU * p * 6
    return {"_r": (tochka(.41 + .025 * math.sin(a), .07, 1.02 + .012 * math.cos(a)), napr(.75, -.6, -.35), napr(.3, 0, 1)),
            "_l": (tochka(.41 - .025 * math.sin(a), -.07, 1.02 - .012 * math.cos(a)), napr(.75, .6, -.35), napr(.3, 0, 1))}


def dostayot(p):      # тянется на полку одной рукой, потом другой, перекладывает
    k1, k2 = sm(.05, .22, p) * sm(.52, .38, p), sm(.45, .62, p) * sm(.96, .80, p)
    m = .02 * sn(p * 5)
    return {"_r": (tochka(.28 + .22 * k1, .17 - .05 * k1 + m, .98 + .06 * k1), napr(.9, -.1, -.3 + .3 * k1), napr(.2, -.5, .9)),
            "_l": (tochka(.28 + .22 * k2, -.17 + .05 * k2 - m, 1.02 + .02 * k2), napr(.9, .1, -.3 + .3 * k2), napr(.2, .5, .9))}


def klyuch(p):        # затягивает гайку: рывок вниз и медленный возврат, левая опирается рядом
    u = (p * 4) % 1
    k = sm(0, .28, u) * sm(1, .45, u)
    a = math.radians(38 - 62 * k)
    return {"_r": (tochka(.37 + .02 * k, .20 * math.cos(a) - .02, .92 + .20 * math.sin(a)), napr(.55, -.75 * math.cos(a), -.75 * math.sin(a) - .1), napr(.6, -.5, .4)),
            "_l": (tochka(.38, -.16, .95), napr(.9, .2, -.1), napr(.1, .5, .9))}


def molotok(p):       # бьёт молотком, левая придерживает деталь
    u = (p * 4) % 1
    k = sm(0, .42, u) * (1 - sm(.44, .56, u))
    pz = sm(.72, .80, p) * sm(1, .92, p)             # раз в несколько ударов останавливается и смотрит
    k *= 1 - pz
    return {"_r": (tochka(.40 - .08 * k, .13, 1.02 + .19 * k), napr(.85, -.15, -.1 + .75 * k), napr(-.1, -.2, 1)),
            "_l": (tochka(.43, -.10, .98), napr(.75, .5, -.4), napr(.3, .7, .5))}


def shchitok(p):      # щёлкает выключатели на щите: три места по очереди
    m = [(.00, .22, 1.00), (.30, .06, 1.00), (.60, .14, .80)]
    n = min(int(p / .3), 2) if p < .9 else 0
    i = [k for k in range(3) if p >= m[k][0]][-1]
    a, b = m[i], m[(i + 1) % 3]
    u = (p - a[0]) / ((b[0] if i < 2 else 1.0) - a[0])
    k = sm(.68, 1, u)
    x, h = a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
    nazh = sm(.18, .30, u) * sm(.48, .36, u)
    return {"_r": (tochka(.27 + .07 * nazh - .05 * math.sin(math.pi * k), x, h + .02), napr(1, -.1, .05), napr(.1, -.7, .7))}


def planshet(p):      # левая держит планшетку у живота, правая пишет
    u = (p * 3) % 1
    pish = sm(.02, .1, p) * sm(.74, .66, p)
    return {"_l": (tochka(.27, -.13, 1.10), napr(.55, .80, .12), napr(.45, -.35, .8), (.35, .5, -1)),
            "_r": (tochka(.33 - .05 * (1 - pish), .10 + .08 * (1 - pish) - .10 * u * sm(1, .85, u) * pish + .004 * sn(p * 34) * pish, 1.20 + .008 * sn(p * 41) * pish + .0 * u), napr(.45, -.75, -.35), napr(.6, .1, .8))}


def pishet_sidya(p):  # сидит за столом и пишет, иногда замирает и думает
    u = (p * 3) % 1
    pish = sm(.02, .1, p) * sm(.80, .72, p)
    return {"_r": (tochka(.44 + .01 * (1 - pish), .05 - .13 * u * sm(1, .85, u) * pish + .004 * sn(p * 40) * pish, .815 + .006 * sn(p * 47) * pish), napr(.75, -.55, -.35), napr(.5, -.1, .85), (.8, .2, -.8)),
            "_l": (tochka(.42, -.20, .81), napr(.7, .7, -.15), napr(.5, -.3, .75), (.8, .2, -.8))}


def ratsiya(p):       # прижимает наушник, слушает, другой рукой крутит рацию на поясе
    t = .008 * sn(p * 6) * sm(.4, .5, p) * sm(.9, .8, p)
    return {"_r": (tochka(.04, .155, 1.60 * 1.0), napr(-.1, -.45, .9), napr(.8, .2, .3), (1, -.25, -.7)),
            "_l": (tochka(.22 + t, -.12 + t, 1.03), napr(.55, .75, -.2), napr(.5, -.2, .8), (.7, .5, -1))}


def popravlyaet(p):   # наклонился над кушеткой и расправляет одеяло
    k = .5 + .5 * sn(p * 2 - .25)
    return {"_r": (tochka(.44 + .07 * k, .10 + .11 * k, .80), napr(.85, .2, -.4), napr(.2, -.9, .2)),
            "_l": (tochka(.44 + .07 * k, -.10 - .11 * k, .80), napr(.85, -.2, -.4), napr(.2, .9, .2))}


def govorit(p):       # спокойно говорит и показывает руками
    a, b = sm(.06, .18, p) * sm(.60, .46, p), sm(.52, .64, p) * sm(.98, .86, p)
    m = .035 * sn(p * 5)
    return {"_r": (tochka(.12 + .24 * a, .28 - .06 * a, .86 + (.26 + m) * a), napr(.25 + .7 * a, -.05, -.95 + 1.0 * a), napr(.8 - .4 * a, .3 * a, .1 + .7 * a), (.35, .8, -1)),
            "_l": (tochka(.12 + .22 * b, -.28 + .05 * b, .86 + (.24 - m) * b), napr(.25 + .7 * b, .05, -.95 + 1.0 * b), napr(.8 - .4 * b, -.3 * b, .1 + .7 * b), (.35, .8, -1))}


def slushaet(p):      # руки сложены перед собой
    v = .004 * sn(p)
    return {"_r": (tochka(.235, .045, 1.00 + v), napr(.35, -.85, -.35), napr(.6, .2, .75), (.7, .5, -1)),
            "_l": (tochka(.215, -.055, .98 + v), napr(.35, .85, -.35), napr(.6, -.2, .75), (.7, .5, -1))}


def smotrit(p):       # руки за спиной, смотрит по сторонам
    return {"_r": (tochka(-.215, .06, .90), napr(-.15, -.85, -.5), napr(-.3, .3, .9), (1, .35, -.3)),
            "_l": (tochka(-.225, -.05, .94), napr(-.15, .85, -.5), napr(-.3, -.3, .9), (1, .35, -.3))}


def mikroskop(p):     # смотрит в микроскоп и крутит винт
    return {"_r": (tochka(.40, .10, 1.02), napr(.9, -.3, .0 + .15 * sn(p * 3)), napr(.1, -.4, .9)),
            "_l": (tochka(.40, -.16, .95), napr(.9, .3, -.3), napr(.2, .9, .3))}


def izmeryaet(p):     # поднимает ветромер, ждёт и сверяется с планшеткой в левой руке
    k = sm(.02, .14, p) * sm(.76, .62, p)
    q = .008 * sn(p * 3)
    return {"_r": (tochka(.30 + .08 * k, .14 + .04 * k + q, 1.22 + .46 * k), napr(.6, -.5, .6), napr(-.5, .3, .8), (.5, .7, -.9)),
            "_l": (tochka(.27, -.13, 1.10), napr(.55, .80, .12), napr(.45, -.35, .8), (.35, .5, -1))}


def gladit(p):        # гладит чайку на поручне: она сидит боком, голова слева. Правая ладонь три раза идёт от шеи к хвосту, левая лежит на поручне
    k = sm(.02, .16, p) * sm(.86, .72, p)
    u = ((p - .16) / .56 * 3) % 1 if .16 < p < .72 else 0
    v = sm(0, .62, u) * sm(1, .66, u)
    pod = .035 * math.sin(math.pi * sm(.62, 1, u))   # назад рука идёт чуть выше перьев
    return {"_r": (tochka(.13 + .27 * k, .26 - (.235 - .125 * v) * k, .88 + (.475 - .055 * v + pod) * k), napr(.25 + .65 * k, -.45 * k, -.95 + .72 * k), napr(.8 - .75 * k, -.75 * k, .1 + .05 * k), (.8, .4, -.7)),
            "_l": (tochka(.13 + .27 * k, -.28 - .06 * k, .88 + .19 * k), napr(.25 + .6 * k, .05, -.95 + .55 * k), napr(.8 - .5 * k, .8 * k, .1), (.45, .7, -1))}


def put(p, *K):
    """Плавный путь руки через точки (фаза, точка, пальцы, большой палец). Две одинаковые точки подряд: рука ждёт."""
    n = max(i for i in range(len(K)) if p >= K[i][0]) if p < 1 else len(K) - 2
    n = min(n, len(K) - 2)
    F, X = [k[0] for k in K], [np.concatenate([tochka(*k[1]), napr(*k[2]), napr(*k[3])]) for k in K]

    def skor(i):                                     # скорость в точке, на концах и перед остановкой ноль
        if i in (0, len(K) - 1) or np.allclose(X[i], X[i - 1]) or np.allclose(X[i], X[i + 1]):
            return 0 * X[0]
        return (X[i + 1] - X[i - 1]) / (F[i + 1] - F[i - 1])
    h = F[n + 1] - F[n]
    t = (p - F[n]) / h
    x = (2 * t ** 3 - 3 * t * t + 1) * X[n] + (t ** 3 - 2 * t * t + t) * h * skor(n) + (3 * t * t - 2 * t ** 3) * X[n + 1] + (t ** 3 - t * t) * h * skor(n + 1)
    return x[:3], x[3:6], x[6:], (.55, .6, -1)


def beret(p):         # берёт вещь со стола правой рукой, смотрит на неё и кладёт в карман куртки
    a, b = ((.13, .26, .88), (.25, -.05, -.95), (.8, 0, .1)), ((.13, -.27, .88), (.25, .05, -.95), (.8, 0, .1))
    vzyal = ((.47, .07, .97), (.85, -.10, -.45), (.25, -.75, .5))
    return {"_r": put(p, (0, *a), (.30, *vzyal), (.38, *vzyal), (.56, (.33, .05, 1.17), (.65, -.60, .15), (.35, .1, .9)), (.63, (.33, .05, 1.17), (.65, -.60, .15), (.35, .1, .9)),
                      (.80, (.20, .25, 1.02), (.10, -.35, -.9), (.9, -.2, .1)), (.86, (.17, .24, .96), (.10, -.35, -.9), (.9, -.2, .1)), (1, *a)),
            "_l": put(p, (0, *b), (.30, (.20, -.25, .93), (.55, .1, -.8), (.7, .3, .3)), (.60, (.20, -.24, .95), (.55, .15, -.8), (.7, .3, .3)), (1, *b))}


k_chinit = lambda p: sn(p * 8 + .1) * (sm(.50, .46, p) + sm(.78, .82, p) * sm(1, .96, p))


def chinit(p):        # чинит прибор: затягивает ключом, потом присматривается и левой рукой проверяет деталь, снова затягивает
    u = ((p / .50) * 4) % 1 if p < .5 else (((p - .78) / .22) * 2) % 1 if p > .78 else 0
    k = sm(0, .30, u) * sm(1, .45, u)
    o = sm(.50, .57, p) * sm(.80, .73, p)            # пауза: ключ в стороне
    a = math.radians(38 - 62 * k)
    shch = .012 * sn(p * 14) * o                     # левая шевелит деталь
    x, h = .27 * math.cos(a) - .03, .94 + .25 * math.sin(a)        # ладонь ходит вокруг гайки, головка ключа остаётся на ней
    return {"_r": (tochka(.375 + .02 * k - .05 * o, x + (.23 - x) * o, h + (1.00 - h) * o), napr(.55 + .1 * o, -.75 * math.cos(a) * (1 - o) + .15 * o, (-.75 * math.sin(a) - .1) * (1 - o) + .55 * o), napr(.6 - .7 * o, -.5 * (1 - o) - .2 * o, .4 + .4 * o)),
            "_l": (tochka(.40 + .04 * o, -.23 + .16 * o + shch, .95 + .03 * o + shch), napr(.95, .05 + .40 * o, -.1 - .2 * o), napr(.1 + .2 * o, .5, .9))}


DR = lambda p: (.45 + .55 * max(0, sn(p * 2)) ** .5) * (.7 * sn(p * 30) + .3 * sn(p * 22 + .3))      # дрожь: мелкая и быстрая, два раза за круг накатывает сильнее


def merznet(p):       # обхватил себя руками, трёт плечи и дрожит
    t, d = .5 + .5 * sn(p * 6), .011 * DR(p + .01)
    return {"_r": (tochka(.150, -.165, 1.185 + .045 * t + d), napr(-.22, -.92, .28), napr(.35, .25, .9), (.25, -.35, -1)),
            "_l": (tochka(.195, .160, 1.150 + .045 * (1 - t) - d), napr(-.22, .92, .28), napr(.35, -.25, .9), (.25, -.35, -1))}


ROT = []
LOZHKA = dict(vpered=.085, k_ladoni=.028, dlina=.112)     # ложка в кулаке: на сколько метров от запястья её держат пальцы, на сколько она ближе к ладони и где черпак


def lozhka(f, b):
    """Куда смотрит ложка и где её держат, если пальцы смотрят по f, а большой палец по b."""
    b = ed(b - f * b.dot(f))
    d = ed(.34 * f + .94 * b)
    return d, f * LOZHKA["vpered"] + np.cross(b, f) * LOZHKA["k_ladoni"]


def est(p):           # сидит за столом и ест: зачерпнул из миски, поднёс ложку ко рту, опустил. Левая рука лежит у миски
    k = sm(.24, .50, p) * sm(.90, .66, p)            # 0 ложка в миске, 1 у рта
    u = sm(.0, .10, p) * sm(.26, .16, p)             # черпает: ложка идёт от себя и поднимается с борщом
    f0, b0 = napr(.55, -.60, -.30), napr(.30, -.35, -.80)
    f1, b1 = napr(.30, -.92, .12), napr(-.72, -.30, .42)
    q0, qm, q1 = [Matrix(os_(x, y).tolist()).to_quaternion() for x, y in ((f0, b0), (napr(.92, -.15, .30), napr(-.05, -1, .02)), (f1, b1))]      # на полпути ложка лежит ровно, чтобы борщ не вылился
    o = np.array(q0.slerp(qm, sm(0, .3, k)).slerp(q1, sm(.4, 1, k)).to_matrix())
    f, b = o[:, 2], o[:, 1]
    d, hv = lozhka(f, b)
    cherpak = tochka(.42 + .035 * u, .015, .852 - .012 * u) * (1 - k) + (ROT[0] + V(0, -.012, 0)) * k + V(-.05, -.05, .05) * math.sin(math.pi * k)
    return {"_r": (cherpak - d * LOZHKA["dlina"] - hv, f, b, (.75, .25, -.75)),
            "_l": (tochka(.33, -.205, .815), napr(.70, .66, -.12), napr(.45, -.45, .75), (.8, .2, -.8))}


UKUSY = (.40, .57, .74)                              # когда кусает
k_ukus = lambda p: max(sm(u - .075, u - .01, p) * sm(u + .085, u + .02, p) for u in UKUSY)


def kushaet(p):       # стоит и ест пирожок: достал из кармана, три раза откусил, опустил руку. Пирожок зажат в кулаке вдоль большого пальца, как ложка
    f1, b1 = napr(.30, -.92, .12), napr(-.72, -.30, .42)
    d, hv = lozhka(f1, b1)
    rot = ROT[0] - d * .040 - hv - d * .065 * (1 - k_ukus(p)) * sm(.24, .34, p) * sm(.90, .80, p) + V(0, 0, -.012) * (1 - k_ukus(p))
    m = lambda v: tuple(-v[i] * (M if n else 1) for i in (1, 0)) + (v[2] * (M if n else 1),)
    n = 1
    t = m(rot)
    n = 0
    f, b = m(f1), m(b1)
    a, l = ((.13, .26, .88), (.25, -.05, -.95), (.8, 0, .1)), ((.13, -.27, .88), (.25, .05, -.95), (.8, 0, .1))
    return {"_r": put(p, (0, *a), (.12, (.17, .24, .96), (.10, -.35, -.9), (.9, -.2, .1)), (.16, (.17, .24, .96), (.10, -.35, -.9), (.9, -.2, .1)), (.33, t, f, b), (.83, t, f, b), (1, *a))[:3] + ((.60, .35, -.9),),
            "_l": put(p, (0, *l), (1, *l))}


STOYA = dict(T=4.0, nogi=(.03, -.03), shire=.015)
DELA = {
    "Idet": dict(T=1.0, v=1.1, opora=.62, vpered=.04, pyatka=.18, podyom=.50, udar=17, tolchok=42, mah=.55, vysota=.045, uzhe=.25, taz_povorot=6, taz_kren=2.6, podskok=.014, kachka=.020, prisest=.034, naklon=2, grud_mah=5,
                 plecho=2.5, ruka_nazad=0, ruka_mah=17, ruka_k_telu=4, lokot=11, lokot_mah=13, noski=6, kivok=.4),
    "Topchetsya": dict(T=.9, v=0, opora=.60, vpered=0, pyatka=.1, podyom=.6, udar=0, tolchok=22, mah=.5, vysota=.055, uzhe=.1, taz_povorot=1, taz_kren=2, podskok=.008, kachka=.024, prisest=.028, naklon=1.5,
                       ruka_mah=4, lokot=10, noski=6),
    "Meshaet": dict(STOYA, T=6, ruki=meshaet, pryamo=1, spina=0, naklon=8, golova_vniz=lambda p: 17 - 14 * sm(.68, .76, p) * sm(1, .92, p), vzglyad=lambda p: 14 * sm(.68, .76, p) * sm(1, .92, p), grud=lambda p: 2 * sn(p * 4)),
    "Rubit": dict(STOYA, T=4, ruki=rubit, pryamo=1, spina=0, naklon=9, golova_vniz=20, grud=3),
    "Moet": dict(STOYA, T=4, ruki=moet, pryamo=1, spina=0, naklon=10, golova_vniz=17),
    "Dostayot": dict(STOYA, T=5, ruki=dostayot, naklon=lambda p: 7 + 3 * sn(p * 2 - .2), golova_vniz=10, grud=lambda p: 11 * (sm(.05, .22, p) * sm(.52, .38, p) - sm(.45, .62, p) * sm(.96, .80, p)), vzglyad=lambda p: 6 * sn(p)),
    "Klyuch": dict(STOYA, T=5, ruki=klyuch, naklon=lambda p: 17 + 2.5 * sn(p * 4), golova_vniz=16, nogi=(.12, -.12), shire=.04, prisest=.05, grud=lambda p: 5 * sn(p * 4 + .1)),
    "Molotok": dict(STOYA, T=4, ruki=molotok, naklon=11, golova_vniz=17, nogi=(.07, -.07), shire=.03),
    "Shchitok": dict(STOYA, T=6, ruki=shchitok, naklon=5, golova_vniz=lambda p: 10 + 5 * sm(.55, .65, p) * sm(1, .92, p), vzglyad=lambda p: -6 * cs(p)),
    "Planshet": dict(STOYA, T=8, ruki=planshet, naklon=2, golova_vniz=lambda p: 24 - 22 * sm(.68, .76, p) * sm(1, .92, p), vzglyad=lambda p: 20 * sm(.70, .80, p) * sm(1, .92, p)),
    "Sidit": dict(T=8, sidit=.60, ruki=pishet_sidya, naklon=lambda p: 13 - 6 * sm(.74, .82, p) * sm(1, .92, p), golova_vniz=lambda p: 17 - 14 * sm(.74, .82, p) * sm(1, .92, p), vzglyad=lambda p: 10 * sm(.76, .84, p) * sm(1, .92, p)),
    "Ratsiya": dict(STOYA, T=8, ruki=ratsiya, naklon=1, golova_vniz=lambda p: 5 + 6 * sm(.35, .5, p) * sm(.95, .8, p), golova_nabok=-5, vzglyad=lambda p: 7 * sn(p), bedro=1.5),
    "Popravlyaet": dict(STOYA, T=6, ruki=popravlyaet, naklon=lambda p: 33 + 4 * sn(p * 2 - .25), golova_vniz=10, nogi=(.08, -.08), prisest=.03),
    "Govorit": dict(STOYA, T=6, ruki=govorit, naklon=1.5, golova_vniz=lambda p: 2 + 3.5 * sn(p * 3), vzglyad=lambda p: 4 * sn(p * 2), grud=lambda p: 4 * sn(p), golova_nabok=lambda p: 3 * sn(p + .2)),
    "Slushaet": dict(STOYA, T=6, ruki=slushaet, golova_vniz=lambda p: 2 + 6 * max(0, sn(p * 5)) * sm(.38, .42, p) * sm(.82, .78, p), golova_nabok=3, bedro=1.5),
    "Smotrit": dict(STOYA, T=10, ruki=smotrit, naklon=-1, golova_vniz=lambda p: 1 + 2 * sn(p * 2), vzglyad=lambda p: 27 * sn(p) * (.75 + .25 * sn(p * 2)), grud=lambda p: 5 * sn(p - .04)),
    "Izmeryaet": dict(STOYA, T=8, ruki=izmeryaet, naklon=0, golova_vniz=lambda p: 20 - 30 * sm(.04, .16, p) * sm(.74, .62, p), vzglyad=lambda p: -8 * sm(.04, .16, p) * sm(.74, .62, p)),
    "Gladit": dict(STOYA, T=4, ruki=gladit, naklon=lambda p: 10 * sm(.0, .16, p) * sm(.9, .72, p), golova_vniz=lambda p: 16 * sm(.0, .14, p) * sm(.95, .75, p), vzglyad=lambda p: 8 * sm(.1, .25, p) * sm(.8, .65, p)),
    "Beret": dict(STOYA, T=2.4, ruki=beret, nogi=(-.02, .05), naklon=lambda p: 17 * sm(.02, .28, p) * sm(.62, .40, p), golova_vniz=lambda p: 16 * sm(.0, .2, p) * sm(.95, .8, p) + 5 * sm(.45, .55, p) * sm(.95, .8, p),
                  vzglyad=lambda p: -16 * sm(.66, .78, p) * sm(1, .88, p), grud=lambda p: 9 * sm(.05, .28, p) * sm(.58, .40, p)),
    "Chinit": dict(STOYA, T=8, ruki=chinit, naklon=lambda p: 17 + 2 * k_chinit(p) + 7 * sm(.50, .60, p) * sm(.80, .72, p), golova_vniz=lambda p: 15 + 4 * sm(.50, .60, p) * sm(.80, .72, p), vzglyad=lambda p: 7 * sm(.50, .60, p) * sm(.80, .72, p),
                   golova_nabok=lambda p: 7 * sm(.52, .60, p) * sm(.80, .72, p), nogi=(.12, -.10), shire=.04, prisest=.05, grud=lambda p: 4 * k_chinit(p)),
    "Merznet": dict(T=4, ruki=merznet, nogi=(.015, -.015), shire=-.022, noski=1, prisest=.030, plechi=9, vdohov=2, naklon=lambda p: 9 + 1.6 * DR(p), golova_vniz=lambda p: 9 + 2.4 * DR(p + .013), vzglyad=lambda p: 5 * sn(p) + 1.8 * DR(p + .02),
                    grud=lambda p: 1.5 * sn(p * 2) + 2.8 * DR(p + .007), sdvig=lambda p: .010 * sn(p) + .005 * DR(p + .005)),
    "Est": dict(T=4, sidit=.575, ruki=est, naklon=lambda p: 15 + 4 * sm(.24, .48, p) * sm(.86, .66, p), golova_vniz=lambda p: 15 - 9 * sm(.24, .48, p) * sm(.90, .68, p), grud=lambda p: 3 * sm(.24, .50, p) * sm(.90, .66, p)),
    "Kushaet": dict(STOYA, T=3.6, ruki=kushaet, naklon=lambda p: 2 + 3 * k_ukus(p), golova_vniz=lambda p: 4 + 9 * sm(.02, .12, p) * sm(.30, .18, p) + 5 * k_ukus(p) + 1.2 * sn(p * 11) * sm(.44, .48, p) * sm(1, .92, p), vzglyad=lambda p: -7 * sm(.03, .12, p) * sm(.30, .18, p), grud=lambda p: -3 * sm(.20, .33, p) * sm(1, .85, p)),
    "Mikroskop": dict(STOYA, T=6, ruki=mikroskop, naklon=22, golova_vniz=26, nogi=(.05, -.05)),
}
NE = {}


def zapisat(SK, imya, g):
    n = int(round(g["T"] * FPS))
    act = bpy.data.actions.new("%s_%s" % (IMYA, imya))
    act.use_fake_user = True
    SK.animation_data_create().action = act
    rest = {b.name: b.matrix_local.copy() for b in SK.data.bones}
    prev = {}
    for f in range(n + 1):
        W, H = kadr(imya, g, (f / n) % 1.0)
        W["root"], H["root"] = np.eye(3), V(0, 0, 0)
        ps = {}
        for b in SK.data.bones:
            m = (Matrix(W[b.name].tolist()) @ rest[b.name].to_3x3()).to_4x4()
            m.translation = Vector(H[b.name]) * KM
            ps[b.name] = m
        for b in SK.data.bones:
            k, pb = b.name, SK.pose.bones[b.name]
            pb.rotation_mode = "QUATERNION"
            if b.parent:
                m = (rest[b.parent.name].inverted() @ rest[k]).inverted() @ (ps[b.parent.name].inverted() @ ps[k])
            else:
                m = rest[k].inverted() @ ps[k]
            q = m.to_quaternion()
            if k in prev and prev[k].dot(q) < 0:
                q = -q
            prev[k] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.location = m.translation if k == "pelvis" else (0, 0, 0)
            pb.keyframe_insert("location", frame=f)
    return act, n


def skelet_unreal():
    """Скелет в сантиметрах с корнем, как в v_unreal.py."""
    ad = bpy.data.armatures.new("Armature")
    SK = bpy.data.objects.new("Armature", ad)
    sc.collection.objects.link(SK)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = SK
    SK.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    e = ad.edit_bones.new("root")
    e.head, e.tail = (0, 0, 0), (0, 0, 10)
    for b in BONES:
        e = ad.edit_bones.new(b.name)
        e.head, e.tail = b.head_local * KM, b.tail_local * KM
        e.matrix = Matrix.Translation(b.head_local * KM) @ b.matrix_local.to_3x3().to_4x4()
        e.length = b.length * KM
        e.parent = ad.edit_bones[REST[b.name][2] or "root"]
    bpy.ops.object.mode_set(mode="OBJECT")
    return SK


if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
chto = A_[2].split(",") if len(A_) > 2 else list(DELA)
SK = skelet_unreal()
sc.unit_settings.system, sc.unit_settings.scale_length = "METRIC", .01
sc.render.fps = FPS
for imya in chto:
    act, n = zapisat(SK, imya, DELA[imya])
    sc.frame_start, sc.frame_end = 0, n
    if "foto" in A_:
        continue
    bpy.ops.object.select_all(action="DESELECT")
    SK.select_set(True)
    bpy.context.view_layer.objects.active = SK
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "A_%s_%s.fbx" % (IMYA, imya)), use_selection=True, object_types={"ARMATURE"}, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_bones=True,
                             bake_anim_use_nla_strips=False, bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, armature_nodetype="NULL")
print("GOTOVO", IMYA, chto, "NE_DOSTAYOT_sm", {k: round(v * 100, 1) for k, v in NE.items()})
