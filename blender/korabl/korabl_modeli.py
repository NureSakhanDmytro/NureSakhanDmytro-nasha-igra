# Модели корабля «Довга зима». Запуск: blender -b --factory-startup -P blender/korabl/korabl_modeli.py
# Все размеры в сантиметрах и в осях Unreal: X к носу, Y к правому борту, Z вверх, палуба на Z=0.
# Имя материала здесь = материал MI_Korabl_<имя> в Unreal.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fbx'); os.makedirs(OUT, exist_ok=True)

class G:
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def m(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def face(s, vs, mat, smooth=False):
        try: f = s.bm.faces.new(vs)
        except ValueError: return
        f.material_index = s.m(mat); f.smooth = smooth; return f
    def box(s, x1, x2, y1, y2, z1, z2, mat, b=0, rot=None, at=None):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        bmesh.ops.scale(t, vec=(x2-x1, y2-y1, z2-z1), verts=t.verts)
        if b: bmesh.ops.bevel(t, geom=t.edges[:], offset=b, segments=2, affect='EDGES', profile=.6)
        M = Matrix.Translation(((x1+x2)/2, (y1+y2)/2, (z1+z2)/2))
        if rot:
            c = Vector(at or ((x1+x2)/2, (y1+y2)/2, (z1+z2)/2)); R = Matrix.Rotation(math.radians(rot[1]), 4, rot[0])
            M = Matrix.Translation(c) @ R @ Matrix.Translation(-c) @ M
        s.join(t, M, mat, bool(b))
    def cb(s, x, y, z, sx, sy, sz, mat, b=0, **k): s.box(x-sx/2, x+sx/2, y-sy/2, y+sy/2, z, z+sz, mat, b, **k)
    def join(s, t, M, mat, smooth):
        i = s.m(mat); mp = {}
        for v in t.verts: mp[v] = s.bm.verts.new(M @ v.co)
        for f in t.faces:
            g = s.face([mp[v] for v in f.verts], mat, smooth)
        t.free()
    def cyl(s, p, q, r, mat, r2=None, n=16):
        p, q = Vector(p), Vector(q); d = q-p; t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        s.join(t, Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), mat, True)
    def pipe(s, pts, r, mat, n=8):
        for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, mat, n=n)
        for a in pts[1:-1]: s.ball(a, (r, r, r), mat, 8, 6)
    def ball(s, c, r, mat, u=20, v=12):
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=u, v_segments=v, radius=1)
        s.join(t, Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)), mat, True)
    def prism(s, pts, z1, z2, mat):
        a = [s.bm.verts.new((x, y, z1)) for x, y in pts]; b = [s.bm.verts.new((x, y, z2)) for x, y in pts]
        s.face(a[::-1], mat); s.face(b, mat)
        for i in range(len(pts)): j = (i+1) % len(pts); s.face([a[i], a[j], b[j], b[i]], mat)
    def plate(s, outer, hole, z, mat):
        "Плоская крышка с дыркой (hole может быть None)"
        t = bmesh.new(); es = []
        for loop in (outer, hole):
            if not loop: continue
            vs = [t.verts.new((x, y, z)) for x, y in loop]
            es += [t.edges.new((vs[i], vs[(i+1) % len(vs)])) for i in range(len(vs))]
        bmesh.ops.triangle_fill(t, use_beauty=True, edges=es)
        s.join(t, Matrix(), mat, False)
    def save(s, name, recalc=True):
        if recalc: bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        for v in s.bm.verts: v.co = Vector((v.co.x, -v.co.y, v.co.z))/100
        bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for n in s.mats: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        me.set_sharp_from_angle(angle=math.radians(38))
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=f'{OUT}/SM_{name}.fbx', use_selection=True, object_types={'MESH'}, mesh_smooth_type='OFF', bake_anim=False, path_mode='STRIP')
        ob.hide_render = True; print('MODEL', name, len(me.polygons))

for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ---------------- корпус ----------------
KEEL, WL = -860, -440           # киль и граница красной краски
IX1, IX2, IY = -2010, 1210, 570  # пустота внутри корпуса, там стоят комнаты
B = 600                          # половина ширины
def mix(a, b, t): return a+(b-a)*t
def zf(z): return min(1, max(0, (z-KEEL)/(-KEEL)))
def ends(z):
    f = zf(z); bow = mix(2560, 3200, f**1.3); s0 = mix(1250, 1400, f)
    st = -3000 if z > -470 else mix(-2430, -3000, max(0, (z-KEEL)/(-470-KEEL))**2.2); return st, -2060, s0, bow
def hw(x, z):
    f = zf(z); st, s1, s0, bow = ends(z); w = B
    if z < -740: w = mix(400, 600, math.sqrt(max(0, 1-((-740-z)/120)**2)))
    if x > s0: w *= max(0, 1-((x-s0)/(bow-s0))**mix(1.55, 2.5, f))
    elif x < s1: t = min(1, (s1-x)/(s1-st)); w *= max(0, 1-t**2.2*mix(.96, .42, min(1, zf(z)*1.7)))
    return w
N1, N2 = 18, 30
def side(z):
    st, s1, s0, bow = ends(z)
    xs = [mix(st, s1, i/N1) for i in range(N1)]+[mix(s1, s0, i/6) for i in range(6)]+[mix(s0, bow, 1-(1-i/N2)**1.5) for i in range(N2)]
    return [(x, hw(x, z)) for x in xs]+[(bow, 0)]
def outline(z, d=0):
    p = [(x, max(0, y-d)) for x, y in side(z)]; p[-1] = (p[-1][0]-d*1.6, 0)
    return p+[(x, -y) for x, y in p[-2::-1]]
RECT = [(IX1, -IY), (IX2, -IY), (IX2, IY), (IX1, IY)]
def hull(name, z1, z2, bottom=False):
    g = G(); zs = sorted({z1, z2, *[z for z in range(-860, 0, 60) if z1 < z < z2], *([WL] if z1 < WL < z2 else [])})
    rings = [[g.bm.verts.new((x, y, z)) for x, y in outline(z)] for z in zs]
    for (za, a), (zb, b) in zip(zip(zs, rings), list(zip(zs, rings))[1:]):
        mat = 'Korpus_krasnyy' if zb <= WL else 'Korpus_seryy'
        for i in range(len(a)): j = (i+1) % len(a); g.face([a[i], a[j], b[j], b[i]], mat, True)
    if bottom:
        c = g.bm.verts.new((0, 0, KEEL-25))
        for i in range(len(rings[0])): g.face([rings[0][(i+1) % len(rings[0])], rings[0][i], c], 'Korpus_krasnyy', True)
    g.plate(outline(z2), RECT, z2, 'Tryum')
    if not bottom: g.plate(outline(z1), RECT, z1, 'Tryum')
    for (x1, y1), (x2, y2) in zip(RECT, RECT[1:]+RECT[:1]):
        zb = -705 if bottom else z1; g.face([g.bm.verts.new(p) for p in ((x1, y1, zb), (x2, y2, zb), (x2, y2, z2), (x1, y1, z2))], 'Tryum')
    # нормали: наружу от оси корабля, внутренние стенки внутрь
    g.bm.normal_update()
    for f in g.bm.faces:
        c = f.calc_center_median(); n = f.normal
        if g.mats[f.material_index] == 'Tryum':
            want = Vector((0, 0, 1 if c.z > (z1+z2)/2 else -1)) if abs(n.z) > .9 else Vector((-c.x if abs(c.x) > 1 and abs(n.x) > .9 else 0, -c.y if abs(n.y) > .9 else 0, 0))
        else: want = Vector((c.x-(1000 if c.x > 0 else -1500), c.y*3, -400 if c.z < -800 else 0)) if abs(c.x) > 1200 else Vector((0, c.y, -1 if abs(n.z) > .5 else 0))
        if n.dot(want) < 0: f.normal_flip()
    if bottom:
        g.ball((2520, 0, -745), (230, 95, 95), 'Korpus_krasnyy', 24, 16)                              # носовой бульб
        g.cyl((-2330, 0, -700), (-2560, 0, -700), 28, 'Metall'); g.cyl((-2560, 0, -700), (-2610, 0, -700), 34, 'Bronza', 14)
        for k in range(4):
            a = math.radians(90*k+20); d = Vector((0, math.cos(a), math.sin(a)))
            for r, w in ((55, 34), (95, 44), (125, 30)): g.box(-2585-6, -2585+6, -w, w, -700+r-26, -700+r+26, 'Bronza', 5, rot=('X', math.degrees(a)-90), at=(-2585, 0, -700))
        g.box(-2790, -2660, -12, 12, -850, -520, 'Korpus_krasnyy', 5); g.cyl((-2700, 0, -530), (-2700, 0, -440), 16, 'Metall')
    if z2 == -265:                                                                                  # якоря в клюзах
        for sg in (1, -1):
            x = 2420; y = hw(x, -300)*sg; g.cyl((x, y-20*sg, -270), (x, y+16*sg, -285), 34, 'Chernyy')
            g.cyl((x, y+22*sg, -275), (x+12, y+2*sg, -400), 9, 'Yakor'); g.box(x-55, x+75, y-22*sg-8, y-22*sg+34, -432, -396, 'Yakor', 6)
            for dx in (-52, 70): g.cyl((x+dx, y+0*sg, -415), (x+dx*1.35, y+26*sg, -335), 13, 'Yakor', 2)
    g.save(name, False)
# корпус режется на высоте 75-90 см над полом яруса, чтобы сверху были видны вещи у ближнего борта
hull('Korpus_niz', KEEL, -590, True); hull('Korpus_sred', -590, -265); hull('Korpus_verkh', -265, -20)

# палуба с проёмом лестницы
g = G(); HOLE = [(-700, -425), (-310, -425), (-310, -295), (-700, -295)]
g.plate(outline(0), HOLE, 0, 'Paluba_dosk'); g.plate(outline(0), HOLE, -20, 'Tryum')
o = outline(0); o2 = outline(-20)
for i in range(len(o)):
    j = (i+1) % len(o); g.face([g.bm.verts.new(p) for p in ((*o2[i], -20), (*o2[j], -20), (*o[j], 0), (*o[i], 0))], 'Korpus_seryy', True)
for (x1, y1), (x2, y2) in zip(HOLE, HOLE[1:]+HOLE[:1]): g.face([g.bm.verts.new(p) for p in ((x1, y1, -20), (x2, y2, -20), (x2, y2, 0), (x1, y1, 0))], 'Metall')
g.bm.normal_update()
for f in g.bm.faces:
    c = f.calc_center_median()
    if abs(f.normal.z) > .9: bad = (f.normal.z > 0) != (c.z > -10)
    elif g.mats[f.material_index] == 'Metall': bad = f.normal.dot(Vector((-505, -360, -10))-c) < 0
    else: bad = f.normal.dot(Vector((c.x-(1000 if c.x > 0 else -1500), c.y*3, 0)) if abs(c.x) > 1200 else Vector((0, c.y, 0))) < 0
    if bad: f.normal_flip()
g.save('Paluba', False)
# швы досок отдельной тонкой сеткой
g = G()
for y in range(-560, 561, 40):
    xs = [x for x in range(-2980, 3180, 20) if hw(x, 0)-14 > abs(y)]
    if len(xs) > 2:
        cut = [(xs[0], -700), (-310, xs[-1])] if -425 <= y <= -295 else [(xs[0], xs[-1])]   # не над проёмом лестницы
        for a, b in cut: g.box(a, b, y-1, y+1, 0, .6, 'Shov')
g.save('Paluba_shvy')

# фальшборт на носу и леера на остальной палубе
g = G(); up = [(x, y) for x, y in side(0) if x >= 850]
for sg in (1, -1):
    for (x1, y1), (x2, y2) in zip(up, up[1:]):
        h1, h2 = (mix(95, 135, max(0, (x-850)/2350)) for x in (x1, x2))
        P = lambda x, y, z, d: g.bm.verts.new((x-d*(1.6 if x > 2900 else .3), sg*max(0, y-d), z))
        for d0, m_ in ((0, 'Korpus_seryy'), (9, 'Bort_temnyy')): g.face([P(x1, y1, 0, d0), P(x2, y2, 0, d0), P(x2, y2, h2, d0), P(x1, y1, h1, d0)], m_, True)
        g.face([P(x1, y1, h1, 0), P(x2, y2, h2, 0), P(x2, y2, h2, 9), P(x1, y1, h1, 9)], 'Belyy')
g.bm.normal_update()
for f in g.bm.faces:
    c = f.calc_center_median(); n = g.mats[f.material_index]
    want = Vector((0, 0, 1)) if n == 'Belyy' else Vector(((c.x-1000)*.4, c.y*3, 0))*(1 if n == 'Korpus_seryy' else -1)
    if f.normal.dot(want) < 0: f.normal_flip()
g.save('Falshbort', False)
g = G(); st = [(x, y-10) for x, y in side(0) if x <= 850]
path = [(x, -y) for x, y in reversed(st)]+st   # вокруг кормы
def rail(g, pts, z=0, h=100, step=150, mat='Perila', wires=3):
    d = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2-x1, y2-y1)
        for k in range(1, wires+1): g.cyl((x1, y1, z+h*k/wires), (x2, y2, z+h*k/wires), 3 if k == wires else 1.6, mat, n=6)
        while d <= L: g.cyl((mix(x1, x2, d/L), mix(y1, y2, d/L), z), (mix(x1, x2, d/L), mix(y1, y2, d/L), z+h), 2.4, mat, n=6); d += step
        d -= L
rail(g, path); g.save('Leera')
g = G()   # те же леера с проходом для трапа по правому борту, для последней сцены
cut = lambda pts, c1, c2: ([p for p in pts if p[0] < c1]+[(c1, B-10)], [(c2, B-10)]+[p for p in pts if p[0] > c2])
r1, r2 = cut(st, -90, 90); rail(g, [(x, -y) for x, y in reversed(st)]+r1); rail(g, r2); g.save('Leera_trap')

# ---------------- надстройка ----------------
def wall(g, ax, at, a, b, z1, z2, doors=(), top=230, zfloor=0, t=20, mat='Belyy', dw=120):
    e0 = a
    def seg(p, q, za, zb):
        if q-p > .5 and zb-za > .5: g.box(*((p, q, at-t/2, at+t/2) if ax == 'x' else (at-t/2, at+t/2, p, q)), za, zb, mat)
    for d in sorted(doors)+[None]:
        seg(e0, b if d is None else d-dw/2, z1, z2)
        if d is not None: seg(d-dw/2, d+dw/2, max(z1, zfloor+top), z2); e0 = d+dw/2
def port(g, ax, at, p, z, sg, r=22):
    a = (p, at, z) if ax == 'x' else (at, p, z); n = Vector((0, sg, 0)) if ax == 'x' else Vector((sg, 0, 0)); a = Vector(a)
    g.cyl(a+n*8, a+n*14, r+6, 'Latun', n=20); g.cyl(a+n*10, a+n*15, r, 'Steklo', n=20)
def win(g, ax, at, p, z1, z2, w, t=20):
    o = t/2+2
    if ax == 'x': g.box(p-w/2-5, p+w/2+5, at-o, at+o, z1-5, z2+5, 'Bort_temnyy'); g.box(p-w/2, p+w/2, at-o-1, at+o+1, z1, z2, 'Steklo')
    else: g.box(at-o, at+o, p-w/2-5, p+w/2+5, z1-5, z2+5, 'Bort_temnyy'); g.box(at-o-1, at+o+1, p-w/2, p+w/2, z1, z2, 'Steklo')
HX1, HX2, HY = -900, 900, 440
def house1(name, z1, z2):
    g = G(); wall(g, 'x', -HY, HX1-10, HX2+10, z1, z2, [-200]); wall(g, 'x', HY, HX1-10, HX2+10, z1, z2, [0]); wall(g, 'y', HX1, -HY, HY, z1, z2, [-150]); wall(g, 'y', HX2, -HY, HY, z1, z2)
    if z1 > 0:
        for sg in (1, -1):
            for x in (-780, -620, -460, -320, 120, 260, 400, 540, 680, 820): port(g, 'x', HY*sg, x, 190, sg); port(g, 'x', HY*sg, x, 190, -sg)
        for y in range(-330, 331, 110): port(g, 'y', HX2, y, 190, 1)
        for y in (120, 260): port(g, 'y', HX1, y, 190, -1)
        for x, y, ax in ((-200, -HY, 'x'), (0, HY, 'x'), (HX1, -150, 'y')):       # козырьки и лампы над дверями
            sg = -1 if (y < 0 or ax == 'y') else 1
            if ax == 'x': g.box(x-80, x+80, min(y, y+sg*50), max(y, y+sg*50), 238, 246, 'Bort_temnyy'); g.ball((x, y+sg*16, 262), (9, 9, 9), 'Lampa', 10, 6)
            else: g.box(x-50, x, y-80, y+80, 238, 246, 'Bort_temnyy'); g.ball((x-16, y, 262), (9, 9, 9), 'Lampa', 10, 6)
    else:
        for sg in (1, -1): g.box(HX1-12, HX2+12, sg*HY-12, sg*HY+12, 0, 0.5, 'Bort_temnyy')
    g.save(name)
house1('Nadstroyka_niz', 0, 80); house1('Nadstroyka_verkh', 80, 320)
UX1, F2 = -740, 340
g = G()   # перила балкона и крыльев мостика
rail(g, [(-740, -430), (-890, -430), (-890, 430), (-740, 430)], F2)
for sg in (1, -1): rail(g, [(500, 445*sg), (500, 610*sg), (900, 610*sg), (900, 445*sg)], F2); g.cyl((700, 615*sg, 322), (700, 450*sg, 200), 8, 'Belyy')
for y in (-520, 520): g.cyl((860, y, F2), (860, y, F2+105), 5, 'Metall'); g.cyl((860, y-12, F2+110), (860, y+12, F2+110), 16, 'Belyy')
g.save('Perila_mostika')
g = G()
for a, b in ((F2, F2+80),):
    wall(g, 'x', -HY, UX1-10, HX2+10, a, b, [600], zfloor=F2); wall(g, 'x', HY, UX1-10, HX2+10, a, b, [600], zfloor=F2); wall(g, 'y', UX1, -HY, HY, a, b, [-150], zfloor=F2); wall(g, 'y', HX2, -HY, HY, a, b)
g.save('Rubka_niz')
g = G(); a, b = F2+80, F2+300
wall(g, 'x', -HY, UX1-10, HX2+10, a, b, [600], zfloor=F2); wall(g, 'x', HY, UX1-10, HX2+10, a, b, [600], zfloor=F2); wall(g, 'y', UX1, -HY, HY, a, b, [-150], zfloor=F2); wall(g, 'y', HX2, -HY, HY, a, b)
for y in range(-365, 366, 122): win(g, 'y', HX2, y, F2+118, F2+205, 104)
for sg in (1, -1):
    for x in (410, 480, 740, 830): win(g, 'x', HY*sg, x, F2+118, F2+205, 60 if x < 500 else 76)
    for x in (-600, -440, -240, -20, 160): port(g, 'x', HY*sg, x, F2+165, sg)
g.box(UX1-30, HX2+45, -HY-35, HY+35, b, b+18, 'Bort_temnyy', 4); g.box(HX2, HX2+40, -HY-20, HY+20, b-34, b, 'Bort_temnyy', 3)   # крыша и козырёк
Z = b+18; rail(g, [(-740, -455), (900, -455), (900, 455), (-740, 455), (-740, -455)], Z, 90)
g.box(250, 330, -40, 40, Z, Z+60, 'Belyy', 4); g.cyl((290, 0, Z), (290, 0, Z+520), 14, 'Belyy', 7)                          # мачта
g.box(282, 298, -170, 170, Z+330, Z+342, 'Belyy'); g.box(278, 302, -110, 110, Z+215, Z+245, 'Bort_temnyy', 4); g.cyl((290, 0, Z+190), (290, 0, Z+215), 20, 'Metall')
for y in (-160, 160): g.cyl((290, y, Z+342), (290, y, Z+470), 2, 'Metall', n=6)
for z, c in ((Z+400, 'Lampa'), (Z+520, 'Lampa')): g.ball((290, 0, z), (13, 13, 13), c, 12, 8)
for x, y in ((-450, 250), (-450, -250)): g.cyl((x, y, Z), (x, y, Z+45), 26, 'Belyy'); g.ball((x, y, Z+85), (62, 62, 62), 'Belyy')                 # антенны
g.cyl((60, 300, Z), (60, 300, Z+30), 10, 'Metall'); g.cyl((60, 300, Z+45), (110, 300, Z+45), 24, 'Metall'); g.cyl((110, 300, Z+45), (113, 300, Z+45), 22, 'Lampa')
for x, y in ((-120, -280), (-120, 280)): g.cyl((x, y, Z), (x, y, Z+55), 20, 'Belyy'); g.ball((x+10, y, Z+62), (32, 28, 26), 'Belyy'); g.cyl((x+32, y, Z+62), (x+43, y, Z+62), 22, 'Korpus_krasnyy')
g.save('Rubka_verkh')
# труба с сине-красной полосой: кожух на палубе и сама труба
g = G(); g.box(-1300, -1000, -130, 130, 0, 120, 'Belyy', 6); g.save('Truba_niz')
g = G()
def ell(x, z, k): return [(x+150*k*math.cos(math.tau*i/28)*(1 if math.cos(math.tau*i/28) > 0 else 1.25), 105*k*math.sin(math.tau*i/28)) for i in range(28)]
def ring(z1, z2, k1, k2, mat):
    A, C = ([g.bm.verts.new((x-(z-300)*.12, y, z)) for x, y in ell(-1140, z, k)] for z, k in ((z1, k1), (z2, k2)))
    for i in range(28): j = (i+1) % 28; g.face([A[i], A[j], C[j], C[i]], mat, True)
    return A, C
g.box(-1300, -1000, -130, 130, 120, 330, 'Belyy', 6)
k = lambda z: 1-(z-330)/6000
for z1, z2, mt in ((330, 560, 'Truba_sinyaya'), (560, 760, 'Truba_krasnaya'), (760, 960, 'Truba_sinyaya')): A, C = ring(z1, z2, k(z1), k(z2), mt)
g.face(C, 'Chernyy')
for y in (-42, 42): g.cyl((-1225, y, 950), (-1245, y, 1010), 26, 'Chernyy')
for sg in (1, -1):
    for z in (180, 215, 250): g.box(-1230, -1070, sg*131-3, sg*131+3, z, z+20, 'Bort_temnyy')
g.save('Truba_verkh')

# ---------------- палубное оборудование ----------------
def item(name):
    def d(f): g = G(); f(g); g.save(name)
    return d
def lofty(g, kol, mat, n=36, dno=True, verkh=False):
    "Гладкая форма по кольцам (x, y, радиус x, радиус y, z)"
    rr = [[g.bm.verts.new((x+a*math.cos(math.tau*k/n), y+b*math.sin(math.tau*k/n), z)) for k in range(n)] for x, y, a, b, z in kol]
    for p, q in zip(rr, rr[1:]):
        for k in range(n): m = (k+1) % n; g.face([p[k], p[m], q[m], q[k]], mat, True)
    if dno: g.face(rr[0][::-1], mat)
    if verkh: g.face(rr[-1], mat)
@item('Brashpil')
def _(g):
    g.box(-110, 110, -170, 170, 0, 14, 'Metall', 3)
    for sg in (1, -1):
        g.cyl((0, 60*sg, 62), (0, 130*sg, 62), 44, 'Yakor'); g.cyl((0, 130*sg, 62), (0, 140*sg, 62), 56, 'Yakor'); g.cyl((0, 52*sg, 62), (0, 62*sg, 62), 56, 'Yakor'); g.box(-30, 30, 142*sg-8, 142*sg+8, 14, 80, 'Metall', 3)
        for i in range(9): g.box(50+i*30, 74+i*30, 95*sg-(9 if i % 2 else 4), 95*sg+(9 if i % 2 else 4), 6, 16 if i % 2 else 24, 'Yakor', 3)
    g.box(-70, 50, -45, 45, 14, 100, 'Zelenyy', 6); g.cyl((0, -140, 62), (0, 140, 62), 9, 'Metall')
@item('Lyuk')
def _(g):
    g.box(-270, 270, -210, 210, 0, 70, 'Korpus_seryy', 4)
    for i in range(4): g.box(-262+i*131, -262+i*131+126, -216, 216, 70, 86, 'Zelenyy', 4)
    for x in (-200, 0, 200):
        for sg in (1, -1): g.box(x-6, x+6, sg*216-6, sg*216+6, 20, 74, 'Zheltyy')
@item('Kran')
def _(g):
    g.cyl((0, 0, 0), (0, 0, 40), 62, 'Metall'); g.cyl((0, 0, 40), (0, 0, 300), 38, 'Zheltyy', 32); g.box(-70, 60, -52, 52, 300, 390, 'Zheltyy', 8); g.box(20, 64, 10, 50, 330, 380, 'Steklo')
    a, b = Vector((40, 0, 370)), Vector((560, 0, 520))
    for y in (-22, 22): g.cyl(a+Vector((0, y, 0)), b+Vector((0, y*.4, 0)), 8, 'Zheltyy', n=8); g.cyl(a+Vector((0, y, 40)), b+Vector((0, y*.4, 12)), 6, 'Zheltyy', n=8)
    for i in range(1, 9):
        p = a.lerp(b, i/9); q = a.lerp(b, (i+.5)/9); g.cyl(p+Vector((0, -18, 0)), q+Vector((0, 16, 26)), 3, 'Zheltyy', n=6)
    g.cyl((556, 0, 512), (556, 0, 250), 2, 'Chernyy', n=6); g.box(540, 572, -12, 12, 215, 250, 'Korpus_krasnyy', 5); g.pipe([(556, 0, 215), (566, 0, 196), (552, 0, 184)], 4, 'Metall')
@item('Shlyupka')
def _(g):
    t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=28, v_segments=16, radius=1); g.join(t, Matrix.Translation((0, 0, 118)) @ Matrix.Diagonal((290, 92, 78, 1)), 'Oranzhevyy', True)
    g.box(-150, 170, -52, 52, 165, 214, 'Oranzhevyy', 18); g.box(172, 177, -40, 40, 172, 204, 'Steklo'); g.cyl((-270, 0, 118), (270, 0, 118), 93, 'Belyy', n=28) if False else None
    for sg in (1, -1):
        for x in (-90, 0, 90): g.box(x-22, x+22, sg*52-2, sg*52+2, 178, 202, 'Steklo')
    for x in (-170, 170):
        g.box(x-12, x+12, -80, 80, 0, 45, 'Metall', 3)
        for y in (-82,): g.pipe([(x, y, 0), (x, y-8, 190), (x, y+30, 262), (x, 0, 275)], 9, 'Belyy'); g.cyl((x, 0, 275), (x, 0, 200), 2, 'Chernyy', n=6)
@item('Knekht')
def _(g):
    g.box(-50, 50, -22, 22, 0, 8, 'Metall', 2)
    for x in (-28, 28): g.cyl((x, 0, 8), (x, 0, 52), 13, 'Yakor'); g.cyl((x, 0, 52), (x, 0, 60), 17, 'Yakor')
@item('Ventilyator')
def _(g):
    g.cyl((0, 0, 0), (0, 0, 110), 22, 'Belyy'); g.ball((6, 0, 118), (36, 32, 32), 'Belyy'); g.cyl((34, 0, 120), (46, 0, 120), 27, 'Korpus_krasnyy')
@item('Mostovaya_machta')
def _(g):
    g.cyl((0, 0, 0), (0, 0, 640), 17, 'Belyy', 8); g.box(-8, 8, -130, 130, 480, 492, 'Belyy'); g.ball((0, 0, 645), (13, 13, 13), 'Lampa', 12, 8); g.cyl((22, 0, 560), (30, 0, 560), 16, 'Lampa')
    for y in (-120, 120): g.cyl((0, y, 486), (-60, y*1.2, 0), 1.5, 'Chernyy', n=6)
    for z in range(40, 470, 35): g.cyl((18, -14, z), (18, 14, z), 2, 'Metall', n=6)
@item('Flagshtok')       # только древко, полотнище отдельно: SM_Flag_ukrainy, его качает ветром материал M_Flag
def _(g):
    g.cyl((0, 0, 0), (0, 0, 420), 4.5, 'Belyy', 3); g.cyl((0, 0, 0), (0, 0, 10), 14, 'Belyy', n=20); g.ball((0, 0, 424), (7, 7, 7), 'Latun', 16, 10); g.pipe([(5, 0, 30), (6.5, 0, 410)], .5, 'Metall')
    for z in (40, 262, 400): g.cyl((0, 0, z), (0, 0, z+4), 6, 'Metall', n=16)
@item('Flag_ukrainy')    # полотнище 210x140 вдоль +X от древка, частая сетка для ветра
def _(g):
    n, m = 48, 24; v = [[g.bm.verts.new((210*i/n, 0, 140*j/m)) for i in range(n+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(n): g.face([v[j][i], v[j][i+1], v[j+1][i+1], v[j+1][i]], 'Flag', True)
@item('Prozhektor')      # палубный прожектор, светит вдоль +Y и вверх на 50 градусов
def _(g):
    q, a = ('X', 50), (0, 0, 34); g.cyl((0, 0, 0), (0, 0, 4), 13, 'Bort_temnyy', n=24)
    for x in (-15, 15): g.box(x-1.5, x+1.5, -4, 4, 4, 38, 'Bort_temnyy', .5)
    g.box(-15, 15, -4, 4, 3, 7, 'Bort_temnyy', .5); t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=28, radius1=9, radius2=13, depth=24); R = Matrix.Translation(a) @ Matrix.Rotation(math.radians(-90+50), 4, 'X'); g.join(t, R, 'Metall', True)
    t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=28, radius1=11.4, radius2=11.4, depth=1); g.join(t, R @ Matrix.Translation((0, 0, 12.2)), 'Lampa_prozhektora', True)
@item('Fonar')            # палубный фонарь на стойке, плафон смотрит вниз и чуть вперёд, вдоль +X
def _(g):
    g.cyl((0, 0, 0), (0, 0, 3), 15, 'Bort_temnyy', n=20); g.cyl((0, 0, 0), (0, 0, 215), 4.2, 'Belyy', 3.2, n=16); g.pipe([(0, 0, 214), (4, 0, 228), (16, 0, 237), (32, 0, 238), (42, 0, 232)], 2.6, 'Belyy', 10); g.box(-7, 5, -6, 6, 92, 116, 'Metall', 1.5)
    R = Matrix.Translation((46, 0, 224)) @ Matrix.Rotation(math.radians(-14), 4, 'Y'); t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=False, segments=28, radius1=19, radius2=6, depth=16); g.join(t, R, 'Bort_temnyy', True); t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=28, radius1=6.5, radius2=5, depth=7); g.join(t, R @ Matrix.Translation((0, 0, 10)), 'Bort_temnyy', True)
    t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=18, v_segments=12, radius=9); g.join(t, R @ Matrix.Translation((0, 0, -4)), 'Lampa_prozhektora', True)
    for k in range(4): a = math.tau*k/4+.4; g.pipe([tuple(R @ Vector((17*math.cos(a), 17*math.sin(a), -7))), tuple(R @ Vector((11*math.cos(a), 11*math.sin(a), -15))), tuple(R @ Vector((0, 0, -17)))], .8, 'Metall', 6)
@item('Risunok')         # рисунок краской на стене 100x50, лицом к +Y. Картинку берёт материал M_Risunok
def _(g):
    v = [g.bm.verts.new(p) for p in ((-50, 0, 0), (50, 0, 0), (50, 0, 50), (-50, 0, 50))]; g.face(v[::-1], 'Risunok')
@item('Krug')
def _(g):
    for i in range(24):
        a, b = math.tau*i/24, math.tau*(i+1)/24; g.cyl((30*math.cos(a), 0, 30*math.sin(a)), (30*math.cos(b), 0, 30*math.sin(b)), 7.5, 'Belyy' if i % 6 < 2 else 'Oranzhevyy', n=10)
@item('Kontejner')
def _(g):
    g.box(-300, 300, -120, 120, 6, 250, 'Truba_sinyaya', 3)
    for x in range(-280, 281, 35):
        for sg in (1, -1): g.box(x-9, x+9, sg*121-3, sg*121+3, 22, 236, 'Truba_sinyaya', 2)
    for y in (-60, 60): g.box(300, 304, y-55, y+55, 14, 242, 'Truba_sinyaya', 1); g.cyl((307, y, 14), (307, y, 242), 3, 'Metall', n=6)
    for x in (-296, 296):
        for y in (-116, 116): g.box(x-8, x+8, y-8, y+8, 0, 256, 'Bort_temnyy', 2)
@item('Yashchik')
def _(g):
    g.box(-30, 30, -30, 30, 0, 60, 'Derevo', 1)
    for sg in (1, -1):
        for a in (-24, 24): g.box(a-6, a+6, sg*31-2, sg*31+2, 0, 60, 'Derevo_svet', 1); g.box(sg*31-2, sg*31+2, a-6, a+6, 0, 60, 'Derevo_svet', 1)
        g.box(-33, 33, sg*24-6, sg*24+6, 58, 63, 'Derevo_svet', 1)
@item('Bochka')
def _(g):
    g.cyl((0, 0, 0), (0, 0, 88), 28, 'Truba_sinyaya', n=20)
    for z in (2, 30, 58, 86): g.cyl((0, 0, z-2), (0, 0, z+2), 30, 'Metall', n=20)
# ---------------- мебель ----------------
@item('Koyka2')          # двухъярусная кровать, длина по Y, изголовье в -Y
def _(g):
    for x in (-42, 42):
        for y in (-98, 98): g.box(x-3, x+3, y-3, y+3, 0, 165, 'Metall', 1)
    for z in (30, 112):
        g.box(-44, 44, -100, 100, z, z+10, 'Derevo', 2); g.box(-40, 40, -96, 96, z+10, z+24, 'Matras', 5); g.box(-41, 41, -30, 96, z+16, z+29, 'Tkan_sinyaya', 5); g.box(-28, 28, -92, -56, z+23, z+34, 'Polotno', 5)
        g.box(-44, 44, -101, -97, z, z+34, 'Derevo'); g.box(-44, 44, 97, 101, z, z+26, 'Derevo')
    g.box(40, 44, -60, 40, 140, 146, 'Metall', 1); g.box(-40, 40, -90, 90, 3, 28, 'Derevo', 2)
    for x in (43, 49): pass
    for y in (56, 92): g.cyl((48, y, 0), (48, y, 150), 2.4, 'Metall', n=8)
    for z in (25, 55, 85, 115): g.cyl((48, 56, z), (48, 92, z), 2.2, 'Metall', n=8)
@item('Koyka1')
def _(g):
    g.box(-48, 48, -102, 102, 0, 32, 'Derevo', 3); g.box(-45, 45, -98, 98, 32, 48, 'Matras', 5); g.box(-46, 46, -30, 98, 38, 54, 'Tkan_krasnaya', 5); g.box(-30, 30, -94, -56, 47, 60, 'Polotno', 6); g.box(-48, 48, -105, -100, 0, 85, 'Derevo', 3)
@item('Stol_stul')       # письменный стол у стены -Y и стул
def _(g):
    g.box(-55, 55, -30, 30, 71, 76, 'Derevo_svet', 1.5); g.box(-53, -20, -28, 28, 0, 71, 'Derevo', 1)
    for z in (12, 34, 54): g.box(-50, -23, 27, 30, z, z+16, 'Derevo_svet', 1)
    g.box(48, 53, -28, 28, 0, 71, 'Derevo', 1); g.box(-10, 22, -20, 2, 76, 78, 'Belyy'); g.box(28, 42, -22, -6, 76, 82, 'Tkan_krasnaya'); g.cyl((-40, -18, 76), (-40, -18, 80), 8, 'Metall'); g.pipe([(-40, -18, 80), (-40, -22, 108), (-26, -10, 114)], 1.8, 'Metall'); g.cyl((-24, -8, 114), (-20, -4, 104), 4, 'Zelenyy', 10)
    g.box(0, 40, 34, 72, 42, 47, 'Derevo', 2); g.box(0, 40, 69, 73, 47, 88, 'Derevo', 2)
    for x in (3, 37):
        for y in (37, 69): g.box(x-2, x+2, y-2, y+2, 0, 42, 'Derevo')
@item('Shkaf')
def _(g):
    g.box(-40, 40, -27, 27, 0, 118, 'Derevo', 1.5)
    for sg in (1, -1): g.box(sg*19.5-18, sg*19.5+18, 26, 29, 6, 113, 'Derevo_svet', 1); g.cyl((sg*5, 31, 52), (sg*5, 31, 68), 1.6, 'Latun', n=8)
@item('Shkafchik')
def _(g):
    for i in range(3):
        x = -40+i*40; g.box(x-19, x+19, -24, 24, 0, 118, 'Metall_goluboy', 1.5); g.box(x-16, x+16, 23, 26, 6, 113, 'Metall_goluboy', 1); g.cyl((x+10, 28, 55), (x+10, 28, 66), 1.6, 'Chernyy', n=8)
        for z in (92, 98, 104): g.box(x-9, x+9, 26, 27, z, z+2, 'Chernyy')
@item('Stol_skami')      # обеденный стол с лавками, длина по X
def _(g):
    g.box(-95, 95, -38, 38, 70, 76, 'Derevo_svet', 2)
    for x in (-70, 70): g.box(x-5, x+5, -28, 28, 0, 70, 'Metall', 1)
    for sg in (1, -1):
        g.box(-92, 92, sg*66-15, sg*66+15, 40, 46, 'Derevo', 2)
        for x in (-70, 70): g.box(x-4, x+4, sg*66-11, sg*66+11, 0, 40, 'Metall', 1)
        for x in (-55, 0, 55): g.cyl((x, sg*20, 76), (x, sg*20, 78), 12, 'Belyy', n=18); g.cyl((x+18, sg*22, 76), (x+18, sg*22, 86), 4, 'Belyy', n=12)
@item('Plita')
def _(g):
    g.box(-60, 60, -38, 38, 0, 88, 'Nerzhaveyka', 2); g.box(-48, 48, 36, 40, 12, 60, 'Chernyy', 1); g.cyl((-45, 43, 68), (45, 43, 68), 2, 'Metall', n=8)
    for x in (-30, 30):
        for y in (-16, 16): g.cyl((x, y, 88), (x, y, 91), 13, 'Chernyy')
    g.cyl((-30, -16, 91), (-30, -16, 116), 15, 'Nerzhaveyka'); g.cyl((-30, -16, 116), (-30, -16, 118), 16, 'Metall'); g.cyl((30, 16, 91), (30, 16, 98), 15, 'Chernyy'); g.box(44, 80, 14, 18, 94, 97, 'Chernyy', 1)
@item('Stoyka')          # кухонный стол с мойкой
def _(g):
    g.box(-100, 100, -34, 34, 0, 86, 'Belyy', 1.5); g.box(-103, 103, -37, 37, 86, 91, 'Nerzhaveyka', 1.5); g.box(-82, -32, -22, 22, 89, 92, 'Bort_temnyy', 1); g.pipe([(-57, -28, 91), (-57, -28, 112), (-57, -10, 114)], 2, 'Nerzhaveyka')
    for x in (-50, 0, 50): g.box(x-23, x+23, 33, 36, 8, 80, 'Nerzhaveyka', 1)
    g.box(20, 62, -16, 12, 91, 94, 'Derevo_svet', 1); g.cyl((32, 0, 94), (32, 0, 101), 7, 'Tkan_krasnaya'); g.cyl((80, 0, 91), (80, 0, 107), 10, 'Metall')
@item('Kholodilnik')     # белый холодильник, морозилка сверху закрыта, внизу полки с едой. Дверца отдельно, её открывает BP_Kholodilnik
def _(g):
    E = 'Emal'; g.box(-38, 38, -36, -31, 5, 172, E, 2); g.box(-38, -33, -36, 35, 5, 172, E, 2); g.box(33, 38, -36, 35, 5, 172, E, 2); g.box(-37, 37, -35, 35, 5, 13, E, 1); g.box(-37, 37, -35, 35, 116, 121, E, 1); g.box(-38, 38, -36, 35, 168, 173, E, 2)
    for x in (-32, 32):
        for y in (-28, 28): g.cyl((x, y, 0), (x, y, 6), 3, 'Chernyy', n=10)
    g.box(-36, 36, 30, 33, 1.5, 6, 'Chernyy'); g.box(-37.5, 37.5, 35.5, 42, 122, 172, E, 2.2); g.box(-36, 36, 34, 36, 124, 170, 'Rezina_seraya'); g.box(-30, -26, 42, 46, 126, 150, 'Khrom', 1.4); g.box(-10, 10, 41.8, 42.4, 160, 164, 'Khrom', .2)
    for z in (42, 68, 92): g.box(-33, 33, -30, 28, z, z+1, 'Steklo'); g.box(-33, 33, 27, 29, z-.5, z+1.8, 'Emal', .4)
    g.box(-31, 31, -26, 27, 14, 32, 'Steklo'); g.box(-12, 12, -29, -24, 110, 115.5, 'Lampa_kholodilnika', 1)
    for x, y, r in ((-20, 4, 8), (-3, 0, 7), (14, 6, 8.5), (24, -8, 6)): g.ball((x, y, 15+r), (r, r, r*.9), 'Eda_zelen' if r > 7.5 else 'Eda_tomat', 14, 9)      # овощи в ящике
    g.cyl((-20, -4, 43), (-20, -4, 60), 11, 'Khrom', n=24); g.cyl((-20, -4, 60), (-20, -4, 61.5), 11.6, 'Khrom', n=24); g.cyl((-20, -4, 61.5), (-20, -4, 64), 2, 'Chernyy', n=10); g.box(2, 27, -14, 14, 43, 53, 'Eda_myaso', 3)
    for i, c in enumerate(('Eda_moloko', 'Eda_moloko', 'Eda_tomat')): g.box(-29+i*10, -21+i*10, -2, 8, 69, 87, c, .8)
    g.box(4, 28, -12, 12, 69, 76, 'Eda_syr', 1.5)
    for i in range(4): g.cyl((-24+i*13, 2, 93), (-24+i*13, 2, 105), 5, ('Eda_tomat', 'Eda_syr', 'Eda_zelen', 'Eda_myaso')[i], n=16); g.cyl((-24+i*13, 2, 105), (-24+i*13, 2, 107), 5.3, 'Khrom', n=16)
@item('Kholodilnik_dver') # начало координат в петле: слева спереди
def _(g):
    g.box(0, 75, 0, 6.5, 14, 119, 'Emal', 2.2); g.box(1.5, 73.5, -1.5, .5, 15.5, 117.5, 'Rezina_seraya'); g.box(4, 71, -2, .5, 18, 115, 'Emal', .5); g.box(64, 68, 6.5, 11, 84, 114, 'Khrom', 1.4)
    for z in (24, 56, 86): g.box(6, 69, -11, -2, z, z+1.5, 'Emal', .5); g.box(6, 69, -11.5, -10.5, z, z+7, 'Steklo')
    for i in range(5): g.cyl((13+i*12, -6, 25.5), (13+i*12, -6, 45), 3.6, ('Eda_moloko', 'Eda_zelen', 'Eda_tomat')[i % 3], n=14); g.cyl((13+i*12, -6, 45), (13+i*12, -6, 51), 1.6, 'Khrom', n=10)
    for i in range(6): g.ball((14+i*9.5, -6.5, 91), (3.1, 3.1, 4), 'Eda_syr' if i % 2 else 'Eda_moloko', 12, 8)
@item('Kushetka')
def _(g):
    g.box(-44, 44, -98, 98, 42, 50, 'Metall', 2); g.box(-42, 42, -96, 96, 50, 64, 'Polotno', 5); g.box(-43, 43, -20, 96, 56, 68, 'Metall_goluboy', 5); g.box(-28, 28, -92, -58, 63, 74, 'Polotno', 6)
    for x in (-38, 38):
        for y in (-90, 90): g.cyl((x, y, 0), (x, y, 42), 3, 'Metall', n=8)
    g.cyl((52, -88, 0), (52, -88, 165), 2, 'Metall', n=8); g.box(46, 58, -92, -84, 138, 160, 'Belyy', 2)
@item('Medshkaf')
def _(g):
    g.box(-45, 45, -20, 20, 0, 118, 'Belyy', 2); g.box(-40, 40, 19, 22, 55, 112, 'Steklo', 1); g.box(-40, 40, 19, 22, 6, 50, 'Belyy', 1); g.box(-4, 4, 21, 24, 15, 41, 'Korpus_krasnyy'); g.box(-13, 13, 21, 24, 24, 32, 'Korpus_krasnyy')
@item('Umyvalnik')
def _(g):
    lofty(g, [(0, 0, 9, 9, 62), (0, 0, 20, 16, 66), (0, 0, 29, 22, 74), (0, 0, 31.5, 24, 82), (0, 0, 31, 23.5, 84), (0, 2, 25, 17, 83.5), (0, 2, 22, 14.5, 77), (0, 2, 10, 8, 71), (0, 2, .5, .5, 70.5)], 'Keramika'); g.cyl((0, 2, 71), (0, 2, 72), 2.4, 'Khrom', n=14); lofty(g, [(0, 0, 11, 11, 0), (0, 0, 8, 8, 8), (0, 0, 7.5, 7.5, 50), (0, 0, 9.5, 9.5, 63)], 'Keramika'); g.pipe([(0, -20, 84), (0, -20, 100), (0, -6, 100)], 2, 'Nerzhaveyka'); g.box(-26, 26, -26, -23, 105, 119, 'Steklo')
@item('Unitaz')
def _(g):
    K = 'Keramika'; lofty(g, [(0, 2, 12.5, 20, 0), (0, 2, 12.5, 20, 3), (0, 1, 11, 17.5, 8), (0, 2, 11.5, 18, 18), (0, 5, 15, 22, 28), (0, 7, 18.5, 26, 36), (0, 7.5, 19, 26.5, 39), (0, 7.5, 18, 25.5, 40.5), (0, 8, 13.5, 20, 40), (0, 8, 12.5, 18.5, 34), (0, 5, 8, 11, 24), (0, 3, 5, 7, 20)], K)
    lofty(g, [(0, 3, 6.8, 9.4, 22.5), (0, 3, .1, .1, 22.5)], 'Voda_v_unitaze', dno=False); lofty(g, [(0, 8, 13, 19.5, 41), (0, 7.5, 19.5, 27, 41), (0, 7.5, 19.8, 27.3, 42.5), (0, 7.5, 18.5, 26, 44), (0, 8, 14, 20.5, 44), (0, 8, 13, 19.5, 41)], 'Emal', dno=False)
    t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=36, radius1=1, radius2=1, depth=1); g.join(t, Matrix.Translation((0, -14.5, 65)) @ Matrix.Rotation(math.radians(82), 4, 'X') @ Matrix.Diagonal((19, 22, 2.4, 1)), 'Emal', True)
    g.box(-19.5, 19.5, -30, -17.5, 40, 78, K, 4); g.box(-20.5, 20.5, -31, -16.5, 77, 82, K, 2); g.cyl((0, -24, 82), (0, -24, 83.2), 3.2, 'Khrom', n=20); g.box(-14, 14, -20, -8, 36, 41, K, 2); g.pipe([(-17, -28, 45), (-24, -28, 45), (-24, -31, 30)], .9, 'Khrom')
@item('Kabinki')          # две высокие кабинки 220x152, спиной к стене -Y. Проём 78 см, герой проходит. Дверцы отдельно: Kabinka_dver в BP_Kabinka_dver
def _(g):
    P, S = 'Plastik_kabinki', 'Khrom'
    for x in (-108, 0, 108):
        g.box(x-1.4, x+1.4, 0, 150, 14, 202, P, .5)
        for y in (20, 130): g.cyl((x, y, 0), (x, y, 15), 1.8, S, n=12); g.cyl((x, y, 0), (x, y, 1.2), 3.6, S, n=16)
    g.box(-110, 110, 147.5, 151.5, 202, 206, S, .8)
    for x0 in (-107, 1):
        for a, b in ((x0, x0+14), (x0+92, x0+106)): g.box(a, b, 148, 151, 14, 202, P, .4)
        for z in (32, 100, 178): g.cyl((x0+14.5, 149.5, z), (x0+14.5, 149.5, z+9), 1.5, S, n=10)
        x = x0+100; g.box(x+3, x+6.5, 62, 76, 66, 69, S, .5); g.cyl((x-1, 63, 64), (x-1, 75, 64), 5.4, 'Polotno', n=22); g.cyl((x-1, 60, 64), (x-1, 78, 64), 1.2, S, n=8)      # бумага
        g.cyl((x0+11, 14, 0), (x0+11, 14, 14), 4.6, 'Emal', n=18); g.cyl((x0+11, 14, 12), (x0+11, 14, 40), 1, S, n=8)                                  # ёршик
@item('Kabinka_dver')     # дверца кабинки, петля в начале координат, дверца вдоль +X, ручка снаружи (+Y)
def _(g):
    S = 'Khrom'; g.box(.5, 76.5, -1.3, 1.3, 16, 200, 'Plastik_kabinki', .5); g.box(67, 74, 1.3, 3.5, 98, 106, S, .5); g.box(69, 72, 3.5, 8.5, 100, 103, S, .5); g.box(67.5, 73.5, 1.3, 2.5, 110, 116, 'Zelenyy', .3); g.box(36, 40, -5.5, -1.3, 168, 171, S, .6)
@item('Reshetka_trap')    # решётка под трапом, начало координат как у Trap. С торца (+X) дверь на висячем замке, по бокам прутья до самых ступеней
def _(g):
    M, D = 'Metall', 'Zheltyy'; verkh = lambda x: .872*x-6
    for sg in (1, -1):
        y = sg*63
        for i in range(30):
            x = 48+i*11.5
            if x < 384: g.cyl((x, y, 2), (x, y, verkh(x)), 1.1, M, n=8)
        for z in (60, 150, 240): g.box((z+6)/.872+4, 388, y-1.2, y+1.2, z-2, z+2, M, .3)
        g.box(12, 388, y-2.4, y+2.4, 0, 5, M, .6); g.box(384, 390, y-3, y+3, 0, 330, M, .6)
    X = 387                                                                     # торец: рама, прутья над дверью и дверь
    for z in (0, 212, 324): g.box(X-2.5, X+2.5, -63, 63, z, z+6, M, .6)
    for sg in (1, -1): g.box(X-2.5, X+2.5, sg*43-2.5, sg*43+2.5, 0, 214, M, .6)
    for i in range(11): y = -55+i*11; g.cyl((X, y, 216), (X, y, 326), 1.1, M, n=8)
    for sg in (1, -1): g.cyl((X, sg*52, 4), (X, sg*52, 214), 1.1, M, n=8)
    for a, b, z0, z1 in ((-39.5, -34.5, 9, 209), (34.5, 39.5, 9, 209), (-39.5, 39.5, 9, 14), (-39.5, 39.5, 204, 209), (-39.5, 39.5, 98, 112)): g.box(X-1.6, X+2.4, a, b, z0, z1, D, .5)
    for i in range(6): y = -27.5+i*11; g.cyl((X+.4, y, 12), (X+.4, y, 206), 1.1, M, n=8)
    for z in (30, 100, 180): g.cyl((X+2, -41, z), (X+2, -41, z+12), 1.8, M, n=10)
    g.box(X+2, X+3.6, 28, 48, 106, 111, M, .4); g.box(X+3, X+7.5, 33, 44, 91, 103, 'Latun', 1)                                # накладка и висячий замок
    g.pipe([(X+5.2, 35, 102), (X+5.2, 35, 109), (X+5.2, 37, 111.5), (X+5.2, 40, 111.5), (X+5.2, 42, 109), (X+5.2, 42, 102)], .9, 'Khrom', 8); g.cyl((X+7.3, 38.5, 97), (X+7.8, 38.5, 97), 1.3, 'Chernyy', n=12)
@item('Pissuar')          # спиной к стене -Y, рядом перегородка
def _(g):
    K = 'Keramika'; n = 20; H = [(56, 16, 30), (62, 17, 29), (72, 17, 24), (84, 16.5, 19), (96, 15, 15.5), (104, 12, 12)]
    for (z0, a0, d0), (z1, a1, d1) in zip(H, H[1:]):                        # вогнутая спинка
        def ryad(z, a, d, t): return [g.bm.verts.new((-(a+t)*math.cos(math.pi*k/n), max(.2, 3.5-t+(d-3.5)*(1-math.sin(math.pi*k/n))), z)) for k in range(n+1)]
        v0, v1, w0, w1 = ryad(z0, a0, d0, 0), ryad(z1, a1, d1, 0), ryad(z0, a0, d0, 3), ryad(z1, a1, d1, 3)
        for k in range(n): g.face([v0[k+1], v0[k], v1[k], v1[k+1]], K, True); g.face([w0[k], w0[k+1], w1[k+1], w1[k]], K, True)
        for k in (0, n): q = [w0[k], w1[k], v1[k], v0[k]]; g.face(q if k == 0 else q[::-1], K, True)
    g.box(-13, 13, 0, 12, 102, 108, K, 4); lofty(g, [(0, 9, 6, 8, 34), (0, 12, 11, 12, 38), (0, 15, 16.5, 16, 46), (0, 16.5, 19.5, 17.5, 55), (0, 16.8, 20, 18, 60), (0, 16.8, 18.5, 16.5, 61.5), (0, 16.8, 16, 14, 60), (0, 15, 13, 11.5, 52), (0, 13, 7, 6, 45), (0, 13, .5, .5, 44)], K)
    g.cyl((0, 13, 45), (0, 13, 46), 3.6, 'Khrom', n=16); g.cyl((0, 7, 108), (0, 7, 126), 1.4, 'Khrom', n=12); g.cyl((0, 7, 126), (0, 7, 131), 3.4, 'Khrom', n=18); g.cyl((0, 3, 128), (0, 13, 128), 2, 'Khrom', n=14); g.cyl((0, 8, 34), (0, 8, 22), 3.4, 'Khrom', n=14); g.pipe([(0, 8, 24), (0, 1, 24)], 2, 'Khrom')
    g.box(33.6, 36.4, 0, 44, 48, 132, 'Plastik_kabinki', .8); g.box(32.6, 37.4, 0, 3, 46, 134, 'Khrom', .6)
@item('Dush')
def _(g):
    g.box(-45, 45, -45, 45, 0, 10, 'Belyy', 3); g.box(-45, -42, -45, 45, 10, 119, 'Metall_goluboy'); g.box(-45, 45, -45, -42, 10, 119, 'Metall_goluboy'); g.pipe([(-30, -40, 60), (-30, -40, 185), (-30, -22, 188)], 2, 'Nerzhaveyka'); g.cyl((-30, -20, 188), (-30, -18, 182), 9, 'Nerzhaveyka')
@item('Lab_stol')
def _(g):
    g.box(-110, 110, -36, 36, 82, 88, 'Belyy', 1.5)
    for x in (-85, 0, 85): g.box(x-20, x+20, -32, 32, 0, 82, 'Metall_goluboy', 1.5)
    g.box(-90, -62, -12, 14, 88, 92, 'Chernyy', 1); g.box(-86, -78, -10, -2, 92, 116, 'Belyy', 2); g.cyl((-82, 2, 120), (-82, 8, 100), 4, 'Chernyy'); g.box(-88, -66, 0, 14, 98, 100, 'Chernyy')
    for i in range(6): g.cyl((-30+i*9, -10, 88), (-30+i*9, -10, 106), 2.6, 'Steklo', n=10)
    g.box(-36, 22, -14, -6, 90, 96, 'Derevo_svet', 1); g.cyl((40, 6, 88), (40, 6, 104), 12, 'Steklo', 4); g.box(60, 100, -20, 4, 88, 116, 'Bort_temnyy', 2); g.box(63, 97, 4, 6, 92, 113, 'Ekran')
@item('Divan')
def _(g):
    g.box(-100, 100, -42, 42, 8, 42, 'Tkan_zelenaya', 7); g.box(-100, 100, -46, -20, 30, 84, 'Tkan_zelenaya', 9)
    for sg in (1, -1): g.box(sg*98-11, sg*98+11, -44, 42, 8, 60, 'Tkan_zelenaya', 7); g.box(sg*42-40, sg*42+40, -18, 40, 40, 52, 'Tkan_zelenaya', 6)
@item('Zhurnalnyy_stol')
def _(g):
    g.box(-50, 50, -30, 30, 38, 43, 'Derevo_svet', 2)
    for x in (-44, 44):
        for y in (-24, 24): g.box(x-3, x+3, y-3, y+3, 0, 38, 'Derevo')
    g.box(-24, 14, -16, 10, 43, 45, 'Belyy'); g.cyl((32, 8, 43), (32, 8, 53), 5, 'Belyy')
@item('Televizor')
def _(g): g.box(-70, 70, -20, 20, 0, 46, 'Derevo', 2); g.box(-20, 20, -8, 8, 46, 50, 'Chernyy'); g.box(-58, 58, -5, 5, 50, 116, 'Chernyy', 2); g.box(-54, 54, 5, 6.5, 54, 112, 'Ekran_tv')
@item('Stiralka')
def _(g): g.box(-32, 32, -32, 32, 0, 88, 'Belyy', 3); g.cyl((0, 31, 46), (0, 37, 46), 22, 'Metall'); g.cyl((0, 35, 46), (0, 39, 46), 16, 'Steklo'); g.box(-28, 28, 31, 34, 74, 84, 'Metall_goluboy', 1)
@item('Veshalka')        # куртки экспедиции на стене -Y
def _(g):
    g.box(-90, 90, -4, 0, 150, 160, 'Derevo', 1); g.box(-90, 90, -2, 34, 38, 43, 'Derevo_svet', 1.5)
    for i in range(5):
        x = -72+i*36; c = 'Oranzhevyy' if i % 2 == 0 else 'Tkan_sinyaya'; g.cyl((x, 0, 154), (x, 10, 154), 1.5, 'Metall', n=6); g.box(x-15, x+15, 2, 20, 74, 146, c, 7); g.box(x-10, x+10, 4, 22, 138, 156, c, 6)
        for d in (-7, 7): g.box(x+d-5, x+d+5, 4, 28, 0, 22, 'Chernyy', 4)
    for x in (-84, 84): g.box(x-3, x+3, 0, 30, 0, 38, 'Derevo')
@item('Stellazh')        # длина по X
def _(g):
    for x in (-98, 98):
        for y in (-26, 26): g.box(x-3, x+3, y-3, y+3, 0, 118, 'Metall')
    for z in (12, 50, 88): g.box(-100, 100, -29, 29, z, z+4, 'Metall', 1)
    for i, (x, z, w, h, c) in enumerate(((-74, 16, 40, 28, 'Derevo'), (-26, 16, 44, 24, 'Zelenyy'), (34, 16, 60, 30, 'Derevo_svet'), (-70, 54, 46, 26, 'Belyy'), (-10, 54, 50, 28, 'Derevo'), (56, 54, 52, 22, 'Tkan_krasnaya'), (-60, 92, 60, 22, 'Derevo_svet'), (20, 92, 50, 26, 'Truba_sinyaya'))): g.box(x-w/2, x+w/2, -22, 22, z, z+h, c, 2)
    for x in (72, 86): g.cyl((x, 8, 92), (x, 8, 112), 6, 'Korpus_krasnyy', n=12)
@item('Kanaty')
def _(g):
    for k, (x, y, r) in enumerate(((0, 0, 46), (95, 20, 38))):
        for j in range(4):
            for i in range(18): a, b = math.tau*i/18, math.tau*(i+1)/18; g.cyl((x+r*math.cos(a), y+r*math.sin(a), 6+j*11), (x+r*math.cos(b), y+r*math.sin(b), 6+j*11), 6, 'Kanat', n=6)
# ---------------- машины ----------------
@item('Dvigatel')        # главный дизель, вал в сторону кормы (-X)
def _(g):
    g.box(-250, 250, -85, 85, 0, 18, 'Bort_temnyy', 4); g.box(-230, 230, -62, 62, 18, 84, 'Zelenyy', 8); g.box(-215, 215, -44, 44, 84, 122, 'Zelenyy', 6)
    for i in range(6):
        x = -178+i*71; g.box(x-28, x+28, -36, 36, 122, 142, 'Metall', 5); g.cyl((x, -14, 142), (x, -14, 154), 6, 'Latun'); g.cyl((x, 50, 118), (x, 82, 128), 8, 'Metall'); g.box(x-24, x+24, -66, -60, 32, 74, 'Bort_temnyy', 2)
    g.cyl((-215, 88, 130), (235, 88, 130), 17, 'Mednyy'); g.cyl((235, 88, 130), (235, 88, 245), 17, 'Mednyy'); g.cyl((-205, -52, 100), (205, -52, 100), 7, 'Zheltyy')
    g.cyl((-262, 0, 60), (-238, 0, 60), 62, 'Metall', n=28); g.cyl((250, 0, 66), (262, 0, 66), 30, 'Metall'); g.cyl((180, -80, 40), (180, -80, 90), 15, 'Truba_sinyaya'); g.cyl((130, -80, 40), (130, -80, 90), 15, 'Truba_sinyaya')
@item('Val')             # от двигателя до кормовой переборки, 360 см
def _(g):
    g.cyl((-180, 0, 60), (180, 0, 60), 17, 'Nerzhaveyka')
    for x in (-110, 60): g.box(x-20, x+20, -38, 38, 0, 62, 'Bort_temnyy', 4); g.cyl((x-18, 0, 60), (x+18, 0, 60), 31, 'Zelenyy')
    g.cyl((160, 0, 60), (180, 0, 60), 36, 'Metall')
@item('Generator')
def _(g):
    g.box(-125, 125, -52, 52, 0, 14, 'Bort_temnyy', 3); g.box(-115, 10, -40, 40, 14, 92, 'Zheltyy', 6); g.cyl((10, 0, 56), (105, 0, 56), 40, 'Metall', n=24)
    for x in range(20, 100, 14): g.cyl((x, 0, 56), (x+4, 0, 56), 43, 'Bort_temnyy', n=24)
    g.box(-122, -114, -34, 34, 22, 86, 'Chernyy', 1); g.box(35, 85, -22, 22, 94, 118, 'Bort_temnyy', 3); g.box(42, 78, 21, 24, 100, 114, 'Ekran'); g.pipe([(-60, 20, 92), (-60, 20, 150), (-60, 52, 170)], 8, 'Mednyy')
    for i in range(4): g.box(-98+i*26, -80+i*26, -44, -38, 40, 78, 'Bort_temnyy', 1)
@item('Shchit')
def _(g):
    for i in range(3):
        y = -62+i*62; g.box(-18, 18, y-30, y+30, 0, 118, 'Metall_goluboy', 2); g.box(18, 20, y-24, y+24, 62, 84, 'Ekran')
        for k in range(3): g.cyl((18, y-16+k*16, 100), (22, y-16+k*16, 100), 5, ('Korpus_krasnyy', 'Zelenyy', 'Lampa')[k], n=10); g.box(18, 22, y-18+k*16-4, y-18+k*16+4, 30, 48, 'Chernyy', 1)
@item('Nasos')
def _(g):
    g.box(-60, 60, -36, 36, 0, 12, 'Bort_temnyy', 3); g.cyl((-55, 0, 44), (12, 0, 44), 26, 'Truba_sinyaya', n=22); g.cyl((12, 0, 44), (24, 0, 44), 12, 'Metall'); g.cyl((26, 0, 44), (52, 0, 44), 34, 'Zelenyy', n=22)
    for x in range(-48, 8, 11): g.cyl((x, 0, 44), (x+3, 0, 44), 28.5, 'Truba_sinyaya', n=22)
    g.pipe([(39, 0, 74), (39, 0, 128), (39, -60, 128)], 11, 'Metall', 12); g.cyl((39, -20, 128), (39, -20, 150), 3, 'Metall')
    for i in range(12): a, b = math.tau*i/12, math.tau*(i+1)/12; g.cyl((39+17*math.cos(a), -20+17*math.sin(a), 150), (39+17*math.cos(b), -20+17*math.sin(b), 150), 2.4, 'Korpus_krasnyy', n=6)
@item('Truby')           # пучок труб вдоль стены, 300 см по X
def _(g):
    for z, r, c in ((40, 9, 'Zelenyy'), (68, 7, 'Truba_sinyaya'), (92, 10, 'Metall'), (112, 5, 'Korpus_krasnyy')):
        g.cyl((-150, 0, z), (150, 0, z), r, c, n=12)
        for x in (-100, 100): g.cyl((x-4, 0, z), (x+4, 0, z), r+4, 'Metall', n=12)
@item('Bak')
def _(g):
    g.cyl((0, 0, 8), (0, 0, 118), 72, 'Metall', n=28); g.cyl((0, 0, 118), (0, 0, 130), 72, 'Metall', 30, n=28)
    for z in (30, 90): g.cyl((0, 0, z-3), (0, 0, z+3), 74, 'Zheltyy', n=28)
    for x in (-40, 40): g.box(x-6, x+6, -40, 40, 0, 12, 'Bort_temnyy')
    g.pipe([(0, 70, 24), (0, 96, 24), (0, 96, 60)], 5, 'Metall')
@item('Verstak')         # длина по X, у стены -Y
def _(g):
    g.box(-90, 90, -32, 32, 78, 86, 'Derevo', 2)
    for x in (-80, 80): g.box(x-5, x+5, -28, 28, 0, 78, 'Metall', 1)
    g.box(-88, 88, -26, 26, 22, 26, 'Metall', 1); g.box(-70, -36, -8, 24, 86, 104, 'Truba_sinyaya', 3); g.cyl((-53, 24, 96), (-53, 46, 96), 3, 'Metall', n=8); g.box(10, 62, -16, 10, 86, 106, 'Korpus_krasnyy', 3); g.pipe([(20, -3, 106), (24, -3, 116), (48, -3, 116), (52, -3, 106)], 2, 'Metall'); g.box(-90, 90, -34, -30, 86, 118, 'Derevo_svet', 1)
    for i in range(6): g.box(-70+i*24, -64+i*24, -30, -27, 90, 112, 'Metall')
# ---------------- мостик ----------------
@item('Pult')            # главный пульт, смотрит в нос (+X)
def _(g):
    for i, y in enumerate((-220, -110, 0, 110, 220)):
        g.box(-28, 40, y-54, y+54, 0, 82, 'Bort_temnyy', 3); g.box(-34, 38, y-53, y+53, 78, 92, 'Metall_goluboy', 3, rot=('Y', -12)); g.box(18, 26, y-40, y+40, 92, 116, 'Chernyy', 2); g.box(16, 18, y-36, y+36, 95, 113, 'Ekran' if i != 2 else 'Lampa_zel')
        for k in range(6): g.cyl((-14+(k % 2)*12, y-36+k*13, 86), (-14+(k % 2)*12, y-36+k*13, 95), 3, ('Korpus_krasnyy', 'Zheltyy', 'Belyy')[k % 3], n=8)
    g.cyl((-52, 0, 0), (-52, 0, 80), 9, 'Metall')
    for i in range(20): a, b = math.tau*i/20, math.tau*(i+1)/20; g.cyl((-62, 26*math.cos(a), 92+26*math.sin(a)), (-62, 26*math.cos(b), 92+26*math.sin(b)), 3, 'Derevo', n=6)
    for i in range(6): a = math.tau*i/6; g.cyl((-62, 0, 92), (-62, 36*math.cos(a), 92+36*math.sin(a)), 2, 'Derevo', n=6)
    g.cyl((-66, 0, 92), (-50, 0, 92), 5, 'Latun')
@item('Kreslo')
def _(g):
    g.cyl((0, 0, 0), (0, 0, 6), 28, 'Metall'); g.cyl((0, 0, 6), (0, 0, 46), 6, 'Metall'); g.box(-28, 28, -28, 28, 46, 58, 'Tkan_chernaya', 5); g.box(-34, -22, -26, 26, 56, 122, 'Tkan_chernaya', 6); g.box(-32, -22, -16, 16, 122, 144, 'Tkan_chernaya', 5)
    for sg in (1, -1): g.box(-20, 18, sg*31-5, sg*31+5, 74, 80, 'Tkan_chernaya', 2); g.box(-6, 0, sg*31-3, sg*31+3, 56, 74, 'Metall')
# трап: 13 ступеней по 30 см, подъём 340 см, ширина 130. Ноль внизу, подъём к носу (+X)
@item('Trap')
def _(g):
    for i in range(13):
        z = (i+1)*340/14; g.box(i*30-3, i*30+31, -61, 61, z-5, z, 'Metall'); g.box(i*30-5, i*30+3, -61, 61, z-6, z+.6, 'Zheltyy')
    an = math.degrees(math.atan2(340, 390)); L = math.hypot(390, 340)+18
    for sg in (1, -1):
        g.box(195-L/2, 195+L/2, sg*63-2.5, sg*63+2.5, 170, 194, 'Korpus_krasnyy', rot=('Y', -an))
        a, b = Vector((4, sg*63, 106)), Vector((390, sg*63, 436)); g.cyl(a, b, 3, 'Zheltyy', n=10); g.cyl(a-Vector((0, 0, 42)), b-Vector((0, 0, 42)), 1.8, 'Belyy', n=8)
        for t in (0, .25, .5, .75, 1): p = a.lerp(b, t); g.cyl(p-Vector((0, 0, 86)), p, 2.4, 'Belyy', n=8)
@item('Perila_proyoma')   # ограждение проёма вдоль трапа, 390 см по X, видно насквозь
def _(g): rail(g, [(0, 0), (390, 0)], 0, 95, 97.5, 'Zheltyy', 3); g.box(0, 390, -2, 2, 0, 9, 'Zheltyy')
@item('Perila_torets')    # ограждение торца проёма, 130 см по Y
def _(g): rail(g, [(0, 0), (0, 130)], 0, 95, 65, 'Zheltyy', 3); g.box(-2, 2, 0, 130, 0, 9, 'Zheltyy')
def znak(name, text, up):  # надпись на полу: читается вдоль +X, стрелка вверх или вниз по трапу
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.size = 34 if len(text) < 6 else 27; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_line = .95; cu.resolution_u = 3
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); t = bmesh.new(); t.from_mesh(me); bpy.data.objects.remove(ob)
    g = G(); g.box(-92, 92, -34, 34, 0, .5, 'Bort_temnyy'); g.join(t, Matrix.Translation((14, 0, .9)) @ Matrix.Diagonal((1, -1, 1, 1)), 'Zheltyy', False)
    s = 1 if up else -1; f = [g.bm.verts.new((-74+dx, -s*dy, .9)) for dx, dy in ((-13, -2), (0, 20), (13, -2))]; g.face(f, 'Zheltyy'); f = [g.bm.verts.new((-74+dx, -s*dy, .9)) for dx, dy in ((-5, -20), (5, -20), (5, -2), (-5, -2))]; g.face(f, 'Zheltyy')
    g.bm.normal_update()
    for q in g.bm.faces:
        if q.calc_center_median().z > .8 and q.normal.z < 0: q.normal_flip()
    g.save(name, False)
znak('Znak_paluba', 'ПАЛУБА', True); znak('Znak_rubka', 'РУБКА', True); znak('Znak_kayuty_vverh', 'КАЮТЫ', True); znak('Znak_kayuty_vniz', 'КАЮТЫ', False); znak('Znak_mashinnoe', 'МАШИНЫ', False); znak('Znak_paluba_vniz', 'ПАЛУБА', False)
@item('Kapitan')         # фигура капитана, сидит в кресле лицом к носу
def _(g):
    g.box(-16, 14, -20, 20, 56, 74, 'Tkan_chernaya', 6); g.box(-17, 9, -22, 22, 70, 118, 'Tkan_sinyaya', 8); g.cyl((-4, 0, 116), (-4, 0, 126), 6, 'Kozha'); g.ball((-3, 0, 136), (11, 10, 13), 'Kozha')
    g.ball((2, 0, 130), (9, 9, 8), 'Belyy', 12, 8); g.cyl((-3, 0, 141), (-3, 0, 147), 12, 'Chernyy'); g.cyl((-3, 0, 147), (-3, 0, 153), 15, 'Belyy'); g.box(5, 17, -8, 8, 141, 143, 'Chernyy', 1); g.ball((9, 0, 146), (2, 3, 3), 'Latun', 8, 6)
    for sg in (1, -1):
        g.pipe([(4, 11*sg, 64), (46, 12*sg, 62), (50, 12*sg, 8)], 8, 'Tkan_chernaya', 10); g.box(44, 68, 12*sg-6, 12*sg+6, 0, 9, 'Chernyy', 3); g.pipe([(-5, 25*sg, 110), (-2, 30*sg, 86), (22, 26*sg, 84)], 6, 'Tkan_sinyaya', 10); g.ball((27, 26*sg, 84), (6, 5, 5), 'Kozha', 10, 8)
        for z in (82, 92, 102): g.ball((10, 5*sg, z), (1.6, 1.6, 1.6), 'Latun', 8, 6)
@item('Stol_kart')
def _(g):
    g.box(-90, 90, -55, 55, 0, 84, 'Derevo', 2); g.box(-94, 94, -59, 59, 84, 90, 'Derevo_svet', 2); g.box(-70, 60, -42, 40, 90, 91, 'Karta'); g.box(-40, 5, -20, 24, 91, 91.5, 'Metall_goluboy'); g.cyl((74, -30, 90), (74, -30, 96), 9, 'Latun'); g.box(-60, 10, 26, 29, 91, 93, 'Latun')
@item('Ratsiya')
def _(g):
    g.box(-80, 80, -30, 30, 0, 74, 'Bort_temnyy', 2); g.box(-84, 84, -34, 40, 74, 79, 'Derevo_svet', 1.5)
    for x, w, h in ((-52, 46, 36), (4, 52, 30), (56, 36, 38)): g.box(x-w/2, x+w/2, -28, 8, 79, 79+h, 'Bort_temnyy', 2); g.box(x-w/2+4, x+w/2-14, 8, 10, 79+h*.45, 79+h-4, 'Ekran'); g.cyl((x+w/2-8, 8, 79+h*.6), (x+w/2-8, 12, 79+h*.6), 4, 'Metall', n=10)
    g.pipe([(-10, 24, 79), (-10, 24, 96), (-10, 32, 102)], 1.6, 'Chernyy'); g.ball((-10, 34, 103), (4, 4, 4), 'Chernyy', 8, 6)
@item('Dver')            # открытая дверь, петля в нуле, створка вдоль X
def _(g): g.box(0, 112, -3, 3, 4, 119, 'Metall_goluboy', 1.5); g.cyl((98, -7, 62), (98, 7, 62), 3, 'Latun', n=8)
@item('Ognetushitel')
def _(g): g.cyl((0, 0, 40), (0, 0, 84), 9, 'Korpus_krasnyy'); g.cyl((0, 0, 84), (0, 0, 94), 4, 'Chernyy'); g.pipe([(0, 0, 90), (12, 0, 88), (12, 0, 60)], 1.8, 'Chernyy')
@item('Gromkogovoritel')
def _(g): g.box(-12, 12, -4, 10, 0, 30, 'Belyy', 3); g.cyl((0, 9, 15), (0, 13, 15), 9, 'Bort_temnyy', n=16)
@item('Lampa_bort')      # корабельный светильник на стене, стена в X=0, решётка вдоль Z
def _(g):
    g.box(0, 5, -13, 13, -19, 19, 'Metall', 3); g.ball((5, 0, 0), (11, 9, 15), 'Lampa', 20, 12)
    for y in (-6, 0, 6): g.pipe([(4, y, -18), (15-abs(y)*.35, y, -13), (18-abs(y)*.45, y, 0), (15-abs(y)*.35, y, 13), (4, y, 18)], .9, 'Bort_temnyy', 6)
    for z in (-7, 7): g.pipe([(4, -11, z), (13, -8, z), (17, 0, z), (13, 8, z), (4, 11, z)], .9, 'Bort_temnyy', 6)
    g.box(0, 17, -14, 14, 19, 22, 'Bort_temnyy', 1)
@item('Lampa_perenoska') # рабочий прожектор на треноге, светит вдоль +X
def _(g):
    for k in range(3):
        a = math.radians(120*k+60); g.cyl((0, 0, 62), (34*math.cos(a), 34*math.sin(a), 0), 1.8, 'Zheltyy', n=8)
    g.cyl((0, 0, 50), (0, 0, 128), 2, 'Metall', n=10); g.box(-7, 7, -20, 20, 118, 146, 'Zheltyy', 2); g.box(6, 9, -17, 17, 121, 143, 'Lampa', 1); g.pipe([(-3, -20, 132), (-3, -24, 150), (-3, 24, 150), (-3, 20, 132)], 1.2, 'Chernyy')
    g.pipe([(-6, 0, 120), (-22, 6, 40), (-46, 10, 2), (-90, -14, 1.5)], 1, 'Chernyy', 6)
@item('Lampa_potolok')  # плафон на потолке каюты и луч под ним. Ноль там, где стоит источник света
def _(g):
    g.cyl((0, 0, 18), (0, 0, 24), 7, 'Bort_temnyy', n=16); g.cyl((0, 0, 8), (0, 0, 20), 1.6, 'Metall', n=8); g.cyl((0, 0, 9), (0, 0, 3), 5, 'Bort_temnyy', 13, n=20); g.ball((0, 0, 1), (9, 9, 7), 'Lampa', 16, 10)
    for k in range(4): a = math.tau*k/4; g.pipe([(12*math.cos(a), 12*math.sin(a), 3), (10*math.cos(a), 10*math.sin(a), -6), (0, 0, -10)], .6, 'Bort_temnyy', 5)
    n, m = 40, 10; rr = [[g.bm.verts.new(((13+137*j/m)*math.cos(math.tau*i/n), (13+137*j/m)*math.sin(math.tau*i/n), -2-270*j/m)) for i in range(n)] for j in range(m+1)]
    for j in range(m):
        for i in range(n): k = (i+1) % n; g.face([rr[j][i], rr[j+1][i], rr[j+1][k], rr[j][k]], 'Luch', True)
@item('Stena_okno')     # кусок стены 100x238 с круглым окном насквозь, стена в Y -8..8, центр окна на высоте 92
def _(g):
    R, c = 33, 92; U = sorted([math.tau*k/48 for k in range(48)]+[math.atan2(b, a) % math.tau for a, b in ((50, 146), (-50, 146), (-50, -92), (50, -92))]); n = len(U)   # углы куска входят в веер, поэтому щелей нет
    def kr(r, y): return [g.bm.verts.new((r*math.cos(u), y, c+r*math.sin(u))) for u in U]
    def ram(y):
        o = []
        for u in U: a, b = math.cos(u), math.sin(u); t = min(50/abs(a) if abs(a) > 1e-6 else 1e9, (146 if b > 0 else c)/abs(b) if abs(b) > 1e-6 else 1e9); o.append(g.bm.verts.new((a*t, y, c+b*t)))
        return o
    v, z = kr(R, 8), kr(R, -8); V1, Z1 = ram(8), ram(-8)
    for k in range(n):
        m = (k+1) % n; g.face([V1[k], V1[m], v[m], v[k]], 'Stena'); g.face([Z1[m], Z1[k], z[k], z[m]], 'Stena'); g.face([v[k], v[m], z[m], z[k]], 'Stena', True)
    g.box(-50, 50, -8, 8, 236, 238, 'Stena')
    a = [kr(R+7, 11), kr(R-2, 11), kr(R-2, -9), kr(R+7, 7.5)]
    for q, w in ((a[1], a[0]), (a[2], a[1]), (a[0], a[3])):
        for k in range(n): m = (k+1) % n; g.face([q[k], q[m], w[m], w[k]], 'Latun', True)
    for k in range(8): b = math.tau*k/8; g.cyl(((R+3)*math.cos(b), 9, c+(R+3)*math.sin(b)), ((R+3)*math.cos(b), 13, c+(R+3)*math.sin(b)), 1.8, 'Metall', n=8)
    g.face(kr(R-2, 0), 'Steklo_okna')
@item('Luch_okna')      # свет из окна: столб вдоль +X
def _(g):
    n, m = 32, 8; rr = [[g.bm.verts.new((300*j/m, (29+22*j/m)*math.cos(math.tau*i/n), (29+22*j/m)*math.sin(math.tau*i/n))) for i in range(n)] for j in range(m+1)]
    for j in range(m):
        for i in range(n): k = (i+1) % n; g.face([rr[j][i], rr[j+1][i], rr[j+1][k], rr[j][k]], 'Luch_okna', True)
@item('Vyklyuchatel')     # выключатель на стойке с кабелем, спиной к стене -Y
def _(g):
    g.cyl((0, 1.6, 0), (0, 1.6, 104), 1.2, 'Metall', n=10); g.box(-5, 5, 0, 1.2, 98, 124, 'Metall', .3); g.box(-4.6, 4.6, 1, 4.6, 102, 118, 'Emal', 1); g.box(-2.4, 2.4, 4.2, 6, 106, 114, 'Emal', .7); g.box(-.7, .7, 5.6, 6.3, 111.5, 113, 'Korpus_krasnyy', .2)
    for z in (20, 60): g.box(-2.6, 2.6, 0, 3.2, z, z+2.4, 'Metall', .3)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'korabl.blend'))
print('GOTOVO')
