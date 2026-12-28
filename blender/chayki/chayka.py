# Чайка: модель, скелет и движения. Запуск: blender -b --factory-startup -P blender/chayki/chayka.py [-- foto ПАПКА]
# Делает fbx/SK_Chayka.fbx (модель со скелетом) и fbx/A_Chayka_*.fbx (движения). С «foto» вместо этого рисует картинки для просмотра.
# Сантиметры, нос чайки по +X, ноль под лапами. Текстур нет: цвет лежит в вершинах (RGB), шероховатость в альфе.
# Крыльев две пары: сложенные (slozh_L, slozh_R) и раскрытые (plecho, predplechye, kist). Движение показывает одну пару, а другую сжимает в точку.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
TUT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(TUT, 'fbx')
ARG = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
FPS = 30
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.render.fps = FPS
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .01

def lin(h): return tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4)))
BELYY, SERYY, CHERNYY = lin('F1F2EF'), lin('8E9AA6'), lin('1D1F24')
ZHELTYY, KRASNYY, ROZOVYY = lin('EDB429'), lin('C8371F'), lin('D9968A')
def mix(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))
def sm(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def lomanaya(pts, t):
    "Плавная линия через точки, t от 0 до 1"
    n = len(pts)-1; i = min(n-1, int(t*n)); f = t*n-i; P = [np.array(pts[min(n, max(0, k))], float) for k in (i-1, i, i+1, i+2)]
    return .5*(2*P[1]+(P[2]-P[0])*f+(2*P[0]-5*P[1]+4*P[2]-P[3])*f*f+(3*P[1]-P[0]-3*P[2]+P[3])*f**3)

# ---------------- скелет ----------------
KOSTI = {'root': ((0, 0, 0), None), 'telo': ((-3, 0, 17), 'root'), 'sheya_1': ((9, 0, 23), 'telo'), 'sheya_2': ((13, 0, 28.5), 'sheya_1'),
         'golova': ((15, 0, 34.5), 'sheya_2'), 'klyuv_niz': ((20.5, 0, 35.2), 'golova'), 'khvost': ((-18, 0, 16.5), 'telo')}
for s, d in ((1, 'L'), (-1, 'R')):
    KOSTI |= {f'veko_{d}': ((18.6, 3.1*s, 38), 'golova'), f'slozh_{d}': ((8, 6*s, 23), 'telo'), f'plecho_{d}': ((6, 5*s, 23), 'telo'),
              f'predplechye_{d}': ((3, 18*s, 23.4), f'plecho_{d}'), f'kist_{d}': ((10, 33*s, 23.6), f'predplechye_{d}'),
              f'bedro_{d}': ((-1, 3.6*s, 13.5), 'root'), f'golen_{d}': ((-3, 3.6*s, 8), f'bedro_{d}'), f'lapa_{d}': ((-.5, 3.6*s, 1), f'golen_{d}')}
ar = bpy.data.armatures.new('Chayka'); arm = bpy.data.objects.new('root_chayki', ar); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (p, r) in KOSTI.items():
    b = ar.edit_bones.new(n); b.head = p; b.tail = Vector(p)+Vector((0, 0, 4)); b.parent = ar.edit_bones[r] if r else None
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- модель ----------------
class Set:
    def __init__(s): s.v, s.f, s.c, s.w = [], [], [], []
    def dob(s, V, F, C, W):
        b = len(s.v); s.v += [tuple(p) for p in V]; s.f += [tuple(i+b for i in f) for f in F]; s.c += C; s.w += W
S = Set()
def cvet(c, r=.75): return (*c, r)

def trubka(kol, W, C, n=10, konets=True):
    "Трубка по кольцам (центр, полуширина, полувысота, направление)"
    V, F = [], []
    for c, a, b, d in kol:
        d = Vector(d).normalized(); y = Vector((0, 1, 0)); u = d.cross(y).normalized()*-1; y = u.cross(d)
        V += [Vector(c)+y*a*math.cos(math.tau*k/n)+u*b*math.sin(math.tau*k/n) for k in range(n)]
    m = len(kol)
    F += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(m-1) for k in range(n)]
    if konets: F += [tuple(range(n))[::-1], tuple((m-1)*n+k for k in range(n))]
    return V, F

def shar(c, r, u=10, v=7):
    t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=u, v_segments=v, radius=1)
    r = r if isinstance(r, tuple) else (r,)*3
    V = [Vector((p.co.x*r[0], p.co.y*r[1], p.co.z*r[2]))+Vector(c) for p in t.verts]; F = [tuple(q.index for q in f.verts) for f in t.faces]; t.free(); return V, F

# тело с шеей и головой одной кожей: складываем простые формы и сливаем их в одну сетку
T = [(-21.5, 0, 16.2, 2.6, 1.5), (-17, 0, 16.6, 4.6, 3.4), (-10, 0, 17.4, 7, 6.2), (-2, 0, 18.8, 8.3, 8), (5, 0, 21, 8.2, 8.3), (10, 0, 24.6, 6.6, 7), (13, 0, 29, 4.7, 5.2), (14.8, 0, 33, 3.9, 4.4), (15.6, 0, 36.5, 3.6, 3.8)]
P = [lomanaya(T, i/32) for i in range(33)]
kol = [(p[:3], max(.5, p[3]), max(.5, p[4]), P[min(32, i+1)][:3]-P[max(0, i-1)][:3]) for i, p in enumerate(P)]
V, F = trubka(kol, None, None, 24); V = list(V); F = list(F)
for c, r in (((17, 0, 37.6), (5.3, 3.75, 3.9)), ((20, 0, 36.6), (2.7, 2.1, 2.1)), ((-1.4, 3.4, 13), (3.6, 2.5, 2.9)), ((-1.4, -3.4, 13), (3.6, 2.5, 2.9))):
    v, f = shar(c, r, 20, 14); b = len(V); V += v; F += [tuple(i+b for i in q) for q in f]
me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob)
m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .55
m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 9
m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = .16
tm = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob)
TELO = BVHTree.FromPolygons([v.co for v in tm.vertices], [tuple(p.vertices) for p in tm.polygons])
def ves_tela(p):
    x, y, z = p
    g = sm(32.5, 36, z+.25*(x-15)); s2 = sm(26, 31, z+.3*(x-11))*(1-g); s1 = sm(20, 25, z+.55*(x-8))*(1-g-s2)
    kh = sm(-14, -19.5, x); return {'golova': g, 'sheya_2': s2, 'sheya_1': s1, 'khvost': kh*(1-g-s2-s1), 'telo': (1-kh)*(1-g-s2-s1)}
C = []
for v in tm.vertices:
    x, y, z = v.co; spina = sm(.25, .7, v.normal.z)*sm(-17, -13, x)*(1-sm(6, 11, x))*(1-sm(28.5, 31.5, z))
    c = mix(mix(BELYY, lin('D9DCDC'), .55*sm(0, -.9, v.normal.z)), SERYY, spina); C.append(cvet(c, .85))
S.dob([v.co for v in tm.vertices], [tuple(p.vertices) for p in tm.polygons], C, [ves_tela(v.co) for v in tm.vertices])

# клюв: верх с загнутым кончиком и низ с красным пятном
def klyuv(pts, kost, niz):
    kol = [((x, 0, z), a, b, (1, 0, dz)) for x, z, a, b, dz in pts]; V, F = trubka(kol, None, None, 8)
    C = []
    for x, z, a, b, dz in pts:
        t = (x-20)/8; C += [cvet(mix(ZHELTYY, KRASNYY, sm(.42, .55, t)*(1-sm(.78, .9, t))) if niz else mix(ZHELTYY, lin('F4DB8C'), sm(.8, 1, t)), .4)]*8
    S.dob(V, F, C, [{kost: 1}]*len(V))
klyuv([(20.4, 36.9, 1.45, 1.35, 0), (22.5, 36.7, 1.15, 1.1, -.05), (24.8, 36.6, .85, .95, -.1), (26.6, 36.3, .65, .85, -.3), (27.8, 35.6, .4, .6, -.8), (28.1, 34.9, .15, .2, -2)], 'golova', False)
klyuv([(20.4, 35.3, 1.25, .7, 0), (22.5, 35.35, .95, .6, .02), (24.6, 35.35, .75, .65, 0), (26, 35.3, .55, .6, .1), (27.2, 35.4, .2, .2, .2)], 'klyuv_niz', True)
for s, d in ((1, 'L'), (-1, 'R')):
    V, F = shar((18.6, 3.1*s, 38), (1.02, .62, 1.02), 12, 9); S.dob(V, F, [cvet(lin('0B0A0A'), .08)]*len(V), [{'golova': 1}]*len(V))
    V, F = shar((18.6, 2.86*s, 38), (1.32, .55, 1.3), 12, 7); S.dob(V, F, [cvet(lin('B4532A'), .7)]*len(V), [{'golova': 1}]*len(V))
    V, F = shar((18.95, 3.54*s, 38.42), .2, 6, 5); S.dob(V, F, [cvet((1, 1, 1), .3)]*len(V), [{'golova': 1}]*len(V))
    V, F = shar((18.6, 3.1*s, 38), (1.38, .68, 1.36), 14, 12); S.dob(V, F, [cvet(mix(mix(BELYY, SERYY, .12), lin('3A3330'), .9*(1-sm(.1, .3, abs(p.z-37.85)))), .8) for p in V], [{f'veko_{d}': 1}]*len(V))

# ноги с перепонками
for s, d in ((1, 'L'), (-1, 'R')):
    y = 3.6*s
    kol = [((-1, y, 13), 1.3, 1.5, (-.3, 0, -1)), ((-2.6, y, 9), .75, .85, (-.3, 0, -1)), ((-3, y, 8), .8, .9, (.1, 0, -1)), ((-2.4, y, 6.4), .55, .6, (.4, 0, -1)), ((-.7, y, 1.6), .55, .6, (.4, 0, -1)), ((-.2, y, .5), .8, .55, (.6, 0, -1))]
    V, F = trubka(kol, None, None, 8); S.dob(V, F, [cvet(ROZOVYY, .55)]*len(V), [({f'bedro_{d}': 1} if p.z > 8.6 else {f'golen_{d}': 1} if p.z > 1.2 else {f'lapa_{d}': 1}) for p in V])
    paltsy = [(5, -2.9), (3.7, -1.4), (6.2, 0), (3.7, 1.4), (5, 2.9)]; verh = [(-1, y, .9)]+[(x, y+q, .32 if i % 2 == 0 else .2) for i, (x, q) in enumerate(paltsy)]; niz = [(x, q, 0) for x, q, z in verh]
    F = [(0, i, i+1) for i in range(1, 5)]+[(6, i+7, i+6) for i in range(1, 5)]+[(i, i+6, i+7, i+1) for i in range(1, 5)]+[(0, 6, 7, 1), (5, 11, 6, 0)]
    S.dob(verh+niz, F, [cvet(ROZOVYY if i % 2 else mix(ROZOVYY, BELYY, .1), .55) for i in range(12)], [{f'lapa_{d}': 1}]*12)
    for x, q in (paltsy[0], paltsy[2], paltsy[4]):
        V, F = trubka([((-.6, y, .55), .5, .45, (x, q, 0)), ((x*.55, y+q*.58, .42), .36, .34, (x, q, 0)), ((x+.3, y+q*1.03, .22), .2, .2, (x, q, 0))], None, None, 6); S.dob(V, F, [cvet(ROZOVYY, .55)]*len(V), [{f'lapa_{d}': 1}]*len(V))

# хвост: веер из перьев
for i in range(-4, 5):
    a = math.radians(i*4.4); L = 13.5-abs(i)*.35; z0 = 16.6-abs(i)*.16; V, C = [], []
    for k, (t, w) in enumerate(((0, .9), (.35, 1.45), (.75, 1.7), (.93, 1.35), (1, .5))):
        for q in (-1, 0, 1):
            X, Y = -17-L*t, w*q; V.append((-17+(X+17)*math.cos(a)-Y*math.sin(a), -(X+17)*math.sin(a)*1+Y*math.cos(a)+i*.3, z0-1.6*t+(.22 if q == 0 else 0))); C.append(cvet(mix(BELYY, SERYY, .16 if q else 0), .85))
    n = len(V); F = [(k*3+q, k*3+q+1, k*3+q+4, k*3+q+3) for k in range(4) for q in range(2)]
    S.dob(V+[(x, y, z-.12) for x, y, z in V], F+[tuple(j+n for j in f[::-1]) for f in F], C*2, [{'khvost': 1}]*2*n)

# сложенное крыло: лежит на боку, перья рядами, чёрные кончики выходят за хвост
def slozh(s, d):
    N, M_ = 40, 11; V, C = [], []
    os_ = [(11.5, 23.2, 1.2), (8.5, 22.6, 4.9), (2, 20.8, 6.5), (-7, 19.2, 6), (-15, 18.2, 4.3), (-22, 17.4, 2.7), (-29, 16.6, 1.6), (-35, 16, .5)]
    for i in range(N+1):
        t = i/N; x, z, h = lomanaya(os_, t)
        for j in range(M_+1):
            q = j/M_*2-1; zz = z+h*q; hit = TELO.ray_cast(Vector((x, 30*s, zz)), Vector((0, -s, 0)))
            yb = abs(hit[0].y) if hit[0] else 0; yy = max(yb, 3.6*(1-sm(-14, -33, x))+1)*1+.25+1.25*(1-q*q)**.5*(1-.75*sm(.55, 1, t))
            yy += .22*(1-((q*5+t*9) % 1))*(1-sm(.8, 1, t)); V.append(Vector((x, yy*s, zz)))
            per = (q*3.5+t*16) % 1; c = mix(SERYY, lin('6F7B88'), .55*sm(.72, 1, per)*sm(.08, .3, t))
            c = mix(c, BELYY, sm(.5, .56, t)*(1-sm(.60, .66, t))*sm(-.9, -.2, q)*.95); c = mix(c, CHERNYY, sm(.64, .70, t)); c = mix(c, BELYY, .95*sm(-.82, -.98, q)*(1-sm(.5, .62, t)))
            for tb in (.78, .88, .985): c = mix(c, BELYY, .9*(1-sm(.008, .018, abs(t-tb)))*sm(-.7, 0, q))
            C.append(cvet(c, .8))
    W = M_+1; F = [(i*W+j, (i+1)*W+j, (i+1)*W+j+1, i*W+j+1) for i in range(N) for j in range(M_)]
    if s < 0: F = [f[::-1] for f in F]
    n = len(V); V2 = [Vector((p.x, max(.2, abs(p.y)-1.3)*s, p.z)) for p in V]
    kr = [j for j in range(W)]+[i*W+M_ for i in range(1, N+1)]+[N*W+j for j in range(M_-1, -1, -1)]+[i*W for i in range(N-1, 0, -1)]
    F2 = [tuple(i+n for i in f[::-1]) for f in F]; R = [(a, b, b+n, a+n) if s < 0 else (b, a, a+n, b+n) for a, b in zip(kr, kr[1:]+kr[:1])]
    S.dob(V+V2, F+F2+R, C*2, [{f'slozh_{d}': 1}]*2*n)
# раскрытое крыло: передний край толстый, сзади отдельные перья, на конце маховые
PER = [(9.5, 3.5), (9.2, 10), (9.4, 18), (12.6, 28), (13.6, 34), (11, 45), (5, 57), (-3.5, 70)]
ZAD = [(-7, 3.5), (-8.5, 10), (-8, 18), (-6, 28), (-6.5, 36), (-7.5, 47), (-8, 58), (-6, 70)]
def ves_kryla(y, d):
    a = sm(13.5, 22, y); b = sm(29, 38, y); k = sm(3, 7, y); return {'telo': 1-k, f'plecho_{d}': k*(1-a), f'predplechye_{d}': k*a*(1-b), f'kist_{d}': k*a*b}
def raskr(s, d):
    N, M_ = 72, 6; verh, niz, CV, CN = [], [], [], []
    for i in range(N+1):
        t = i/N; p, z = lomanaya(PER, t), lomanaya(ZAD, t); y = p[1]; k = (t*24) % 1; zub = (1-abs(2*k-1))**.6
        kon = sm(.62, 1, t); glub = 1.1+4.6*kon; z = z+np.array([(1-zub)*glub, 0])
        for j in range(M_+1):
            q = j/M_; x = p[0]+(z[0]-p[0])*q**1.15; yy = p[1]+(z[1]-p[1])*q
            tol = (1.5*(1-t)**.8+.18)*(4*(q+.02)**.5*(1-q)**1.2)*.62; iz = 23+1.4*math.sin(math.pi*min(1, t*1.15))+.9*(1-(2*q-1)**2)
            verh.append((x, yy*s, iz+tol+.06)); niz.append((x, yy*s, iz-tol*.45-.06))
            c = mix(SERYY, lin('74808D'), .6*sm(.35, .5, q)*(1-zub)); c = mix(c, lin('A3AEB8'), .5*(1-sm(.0, .3, q)))
            c = mix(c, BELYY, sm(.80, .87, q)*(1-sm(.62, .74, t))); chern = sm(.70-.10*(1-q), .80-.06*(1-q), t)*1; c = mix(c, CHERNYY, chern)
            pyat = sm(.90, .93, t)*(1-sm(.965, .985, t))*sm(.15, .3, q)*(1-sm(.75, .9, q)); c = mix(c, BELYY, pyat)
            CV.append(cvet(c, .8)); u = mix(BELYY, lin('BFC7CC'), .7*sm(.5, .7, q)*(1-zub)+.12); u = mix(u, CHERNYY, .9*sm(.78, .86, t)); CN.append(cvet(mix(u, BELYY, pyat), .85))
    W = M_+1; n = len(verh); F = [(i*W+j, i*W+j+1, (i+1)*W+j+1, (i+1)*W+j) for i in range(N) for j in range(M_)]
    if s < 0: F = [f[::-1] for f in F]
    kr = [j for j in range(W)]+[i*W+M_ for i in range(1, N+1)]+[N*W+j for j in range(M_-1, -1, -1)]+[i*W for i in range(N-1, 0, -1)]
    R = [(b, a, a+n, b+n) if s < 0 else (a, b, b+n, a+n) for a, b in zip(kr, kr[1:]+kr[:1])]
    # обход всех граней проверяется ниже, при сборке
    S.dob(verh+niz, F+[tuple(i+n for i in f[::-1]) for f in F]+R, CV+CN, [ves_kryla(abs(v[1]), d) for v in verh+niz])
for s, d in ((1, 'L'), (-1, 'R')): slozh(s, d); raskr(s, d)

me = bpy.data.meshes.new('SK_Chayka'); me.from_pydata(S.v, [], S.f); me.validate()
at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(S.c, 'f').ravel()); me.color_attributes.active_color = at
# нормали наружу: каждый отдельный кусок замкнут, поэтому хватает пересчёта
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
me.set_sharp_from_angle(angle=math.radians(50))
ch = bpy.data.objects.new('SK_Chayka', me); bpy.context.collection.objects.link(ch); ch.parent = arm
G = {n: ch.vertex_groups.new(name=n) for n in KOSTI}
for i, w in enumerate(S.w):
    for n, x in w.items():
        if x > .004: G[n].add([i], x, 'REPLACE')
mod = ch.modifiers.new('Skelet', 'ARMATURE'); mod.object = arm
mt = bpy.data.materials.new('M_Chayka'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; ca = nt.nodes.new('ShaderNodeVertexColor'); ca.layer_name = 'Col'
nt.links.new(ca.outputs['Color'], bs.inputs['Base Color']); nt.links.new(ca.outputs['Alpha'], bs.inputs['Roughness']); me.materials.append(mt)
print('MODEL', len(me.vertices), 'vershin', sum(len(p.vertices)-2 for p in me.polygons), 'treugolnikov')

# ---------------- движения ----------------
tau = math.tau
NOL = (.001,)*3
def poza(**k): return k
def stoya(t=0, dykh=0):
    p = {'telo': dict(l=(0, 0, .18*dykh)), 'sheya_1': dict(r=(0, -.8*dykh, 0))}
    for d in 'LR': p |= {f'plecho_{d}': dict(s=NOL), f'veko_{d}': dict(s=NOL), f'slozh_{d}': dict(r=(0, 0, 0))}
    return p
def dob(p, kost, r=(0, 0, 0), l=(0, 0, 0), s=None):
    q = p.setdefault(kost, {}); q['r'] = tuple(a+b for a, b in zip(q.get('r', (0, 0, 0)), r)); q['l'] = tuple(a+b for a, b in zip(q.get('l', (0, 0, 0)), l))
    if s is not None: q['s'] = s
def golova(p, pov=0, kivok=0, naklon=0):
    "поворот вбок (плюс: влево), кивок (плюс: вниз), наклон к плечу"
    for k, a in (('sheya_1', .2), ('sheya_2', .3), ('golova', .5)): dob(p, k, (naklon*a, kivok*a, pov*a))
def veki(p, z):
    for d in 'LR': dob(p, f'veko_{d}', s=(max(.001, z),)*3)
def ryvki(t, tochki):
    "голова птицы не плывёт, а быстро перескакивает: (время, угол)"
    a = tochki[0][1]
    for (t0, x), (t1, y) in zip(tochki, tochki[1:]): a += (y-x)*sm(t1, t1+.13, t)
    return a
def morg(t, *kogda): return max([0]+[1-sm(.04, .1, abs(t-k)) for k in kogda])

def sidit(t):
    p = stoya(t, math.sin(tau*t/2)); golova(p, ryvki(t, [(0, 0), (.9, 38), (2.1, 22), (3.0, -45), (4.4, -12), (5.4, 0)]), ryvki(t, [(0, 0), (.9, -4), (3.0, 7), (5.4, 0)]), ryvki(t, [(0, 0), (2.1, 14), (3.0, 0), (4.4, -10), (5.4, 0)]))
    veki(p, morg(t, .95, 3.05, 4.9)); dob(p, 'khvost', (0, 0, 7*math.sin(tau*t*4)*sm(3.6, 3.7, t)*(1-sm(4.0, 4.2, t)))); return p
def chistitsya(t):
    k = sm(.2, .6, t)*(1-sm(3.2, 3.7, t)); p = stoya(t, math.sin(tau*t/2)); m = math.sin(tau*t*4)*k
    dob(p, 'sheya_1', (0, 12*k, 48*k)); dob(p, 'sheya_2', (0, 22*k, 58*k)); dob(p, 'golova', (0, 18*k+7*m, 52*k)); dob(p, 'klyuv_niz', (0, 7*k*(1+math.sin(tau*t*6))/2, 0))
    dob(p, 'slozh_L', (7*k, 0, 3*k)); veki(p, max(.0, k*.95)); return p
def gladyat(t):
    k = sm(.05, .45, t)*(1-sm(2.6, 3.1, t)); p = stoya(t, math.sin(tau*t)*.6); u = math.sin(tau*t*1.25)
    dob(p, 'telo', l=(0, 0, -2.2*k)); golova(p, (30+7*u)*k, 16*k+4*u*k, -10*k); dob(p, 'sheya_1', (0, -14*k, 0)); veki(p, sm(.25, .5, t)*(1-sm(2.6, 2.75, t)))
    push = 1+.07*k; dob(p, 'telo', s=(1, push, 1+.03*k)); f = sm(3.1, 3.2, t)*(1-sm(3.7, 3.9, t)); dob(p, 'khvost', (0, 0, 13*math.sin(tau*t*5)*f)); dob(p, 'telo', (2.2*math.sin(tau*t*5)*f, 0, 0))
    for s, d in ((1, 'L'), (-1, 'R')): dob(p, f'slozh_{d}', (s*(2.5*k+4*abs(math.sin(tau*t*2.5))*f), 0, 0))
    return p
def krichit(t):
    k = sm(0, .3, t)*(1-sm(1.6, 2, t)); r = k*max(0, math.sin(tau*(t-.3)*2.6)) if t > .3 else 0; p = stoya(t)
    dob(p, 'sheya_1', (0, 10*k, 0)); dob(p, 'sheya_2', (0, -20*k, 0)); dob(p, 'golova', (0, -19*k-7*r, 0)); dob(p, 'klyuv_niz', (0, 24*r+4*k, 0)); dob(p, 'telo', (0, -4*k, 0), (0, 0, .4*r)); veki(p, 0); return p
def krylya(p, vverh, lokot=0, kist=0, mah=0, s=1):
    "vverh, lokot, kist: насколько подняты три части крыла, mah: отвести назад"
    for z, d in ((1, 'L'), (-1, 'R')):
        dob(p, f'plecho_{d}', (vverh*z, 0, mah*z*.45), s=(s,)*3); dob(p, f'predplechye_{d}', (lokot*z, 0, -mah*z*.2)); dob(p, f'kist_{d}', (kist*z, 0, mah*z))
def polyot(p, k=1):
    dob(p, 'telo', (0, 10*k, 0)); dob(p, 'sheya_1', (0, 26*k, 0)); dob(p, 'sheya_2', (0, 14*k, 0)); dob(p, 'golova', (0, -46*k, 0)); dob(p, 'khvost', (0, 2*k, 0), s=(1, 1+.3*k, 1))
    for d in 'LR': dob(p, f'slozh_{d}', s=NOL if k > .15 else (1,)*3); dob(p, f'bedro_{d}', (0, 68*k, 0), (-5*k, 0, 1.6*k)); dob(p, f'golen_{d}', (0, 26*k, 0)); dob(p, f'lapa_{d}', (0, 40*k, 0))
    return p
def vzmah(p, f, a=1):
    "f: доля взмаха, 0 крылья вверху"
    c = math.cos(tau*f); krylya(p, a*(8+34*c), a*(-6+13*math.cos(tau*(f-.10))), a*(-4+24*math.cos(tau*(f-.2))), a*16*max(0, math.sin(tau*(f+.03))*-1)); dob(p, 'telo', l=(0, 0, -1.5*c*a))
def mashet(t):
    p = stoya(); polyot(p); vzmah(p, t/.5); veki(p, 0); return p
def parit(t):
    p = stoya(); polyot(p); u, w = math.sin(tau*t/4), math.sin(tau*t/2+1); krylya(p, 9+1.6*u, -7+1.2*w, -5+2*w, 5)
    for z, d in ((1, 'L'), (-1, 'R')): dob(p, f'kist_{d}', (1.2*u, 0, 0))
    golova(p, ryvki(t, [(0, 0), (1.0, 28), (2.2, -24), (3.4, 0)]), 6); veki(p, 0); return p
def vzlet(t):
    # 0-0.27 присела, 0.27-0.4 раскрыла крылья, дальше два сильных взмаха. Наверх и вперёд её везёт Blueprint
    pr = sm(0, .2, t)*(1-sm(.27, .4, t)); k = sm(.3, .75, t); p = stoya(); polyot(p, k); dob(p, 'telo', (0, 9*pr, 0), (0, 0, -3.6*pr)); golova(p, 0, 8*pr)
    if t >= .27:
        o = sm(.25, .4, t); vzmah(p, (t-.4)/.4 if t > .4 else 0, .6+.6*o if t < .9 else 1.2-.2*sm(.9, 1.2, t)); veki(p, 0)
        for z, d in ((1, 'L'), (-1, 'R')): dob(p, f'plecho_{d}', (0, 0, 50*(1-o)*z), s=(max(.001, .35+.65*o),)*3); dob(p, f'kist_{d}', (0, 0, 60*(1-o)*z)); dob(p, f'slozh_{d}', s=NOL)
    return p
DVIZH = {'Sidit': (sidit, 6), 'Chistitsya': (chistitsya, 4), 'Gladyat': (gladyat, 4), 'Krichit': (krichit, 2), 'Vzlet': (vzlet, 1.2), 'Mashet': (mashet, .5), 'Parit': (parit, 4)}

OS = {n: ar.bones[n].matrix_local.to_3x3() for n in KOSTI}
def postavit(p):
    for n in KOSTI:
        q = p.get(n, {}); b = arm.pose.bones[n]; b.rotation_mode = 'QUATERNION'; R = OS[n]
        r = Euler([math.radians(a) for a in q.get('r', (0, 0, 0))], 'XYZ').to_matrix(); b.rotation_quaternion = (R.inverted() @ r @ R).to_quaternion(); b.location = R.inverted() @ Vector(q.get('l', (0, 0, 0)))
        x, y, z = q.get('s', (1, 1, 1)); m = R.inverted() @ Matrix.Diagonal((x, y, z)) @ R; b.scale = (m[0][0], m[1][1], m[2][2])

def zapisat(imya, fn, T):
    "Кадры движения в отдельное действие"
    a = bpy.data.actions.new('A_Chayka_'+imya); arm.animation_data_create(); arm.animation_data.action = a; n = round(T*FPS)
    for i in range(n+1):
        postavit(fn(i/FPS if i < n or imya == 'Vzlet' else 0))
        for b in arm.pose.bones: b.keyframe_insert('location', frame=i); b.keyframe_insert('rotation_quaternion', frame=i); b.keyframe_insert('scale', frame=i)
    sc.frame_start, sc.frame_end = 0, n; return n

def eksport(imya, dvizh):
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ch.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{imya}.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=dvizh, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0, mesh_smooth_type='FACE', colors_type='LINEAR', armature_nodetype='NULL', path_mode='STRIP', axis_forward='-Z', axis_up='Y')

if __name__ == '__main__' and 'foto' not in ARG:
    os.makedirs(OUT, exist_ok=True); eksport('SK_Chayka', False)
    for imya, (fn, T) in DVIZH.items(): print('DVIZHENIE', imya, zapisat(imya, fn, T)); eksport('A_Chayka_'+imya, True)
    print('GOTOVO')
elif __name__ == '__main__':
    exec(compile(open(os.path.join(TUT, 'foto.py'), encoding='utf-8').read(), 'foto.py', 'exec'))
