# Комнаты корабля: внутри видно весь ярус, стены везде в полный рост, комната героя светлая, соседние в полумраке. Запуск из редактора при открытом L_Korabl, можно повторять после любых правок стен и мебели.
# Ставит все стены яруса в полный рост, каждую один раз. Полупрозрачными те, что закрывают героя, делает материал M_Korabl_stena. Ставит прозрачные окна со светом и перекрытие, раскладывает вещи по комнатам и отдаёт списки BP_Komnaty.
import unreal
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V, Rot = unreal.Vector, unreal.Rotator; MO = '/Game/NashaIgra/Korabl/Modeli/SM_'; MI = '/Game/NashaIgra/Urovni/Materialy/MI_Korabl_'
POL = [-680, -340, 0, 340]; NIZ = [-590, -265, 80, 420]   # пол яруса и верх низких стен
K = [('mashinnoe', 0, -2000, -560, -900, 560), ('generatornaya', 0, -900, 85, -200, 560), ('nasosnaya', 0, -200, 85, 400, 560), ('gruz', 0, 400, 85, 1200, 560), ('sklad', 0, 0, -560, 700, -85), ('proviziya', 0, 700, -560, 1200, -85), ('koridor_niz', 0, -900, -85, 1200, 85), ('holl_niz', 0, -900, -435, 0, -85),
     ('sanuzel', 1, -2000, -560, -1660, -85), ('kubrik', 1, -1660, -560, -1200, -85), ('kayuta_5', 1, -1200, -560, -900, -85), ('kayuta_1', 1, 0, -560, 300, -85), ('kayuta_2', 1, 300, -560, 600, -85), ('kayuta_3', 1, 600, -560, 900, -85), ('kayuta_4', 1, 900, -560, 1200, -85), ('medpunkt', 1, -2000, 85, -1500, 560), ('kambuz', 1, -1500, 85, -1100, 560), ('stolovaya', 1, -1100, 85, -100, 560), ('laboratoriya', 1, -100, 85, 500, 560), ('kayut_kompaniya', 1, 500, 85, 1200, 560), ('koridor', 1, -2000, -85, 1200, 85), ('holl_seredina', 1, -900, -435, 0, -85),
     ('nadstroyka', 2, -890, -430, 300, -60), ('ekipirovka', 2, -890, -60, 300, 430), ('shtab', 2, 300, -430, 890, 430), ('rubka', 3, -730, -430, 300, -60), ('kayuta_kapitana', 3, -730, -60, -100, 430), ('radio', 3, -100, -60, 300, 430), ('mostik', 3, 300, -430, 890, 430),
     ('pustota_niz', 0, -900, -560, 0, -435), ('pustota_seredina', 1, -900, -560, 0, -435)]   # сюда входа нет, только перекрытие
PROHOD = {'koridor_niz': 'holl_niz', 'holl_niz': 'koridor_niz', 'koridor': 'holl_seredina', 'holl_seredina': 'koridor', 'nadstroyka': '', 'rubka': ''}   # видны всегда, пока герой на этом ярусе
NOM = {k[0]: i for i, k in enumerate(K)}
for a in AS.get_all_level_actors():
    if a.get_actor_label().startswith('Komnata_') or a.get_class().get_name() == 'BP_Komnaty_C': AS.destroy_actor(a)
A = AS.get_all_level_actors(); lab = lambda a: a.get_actor_label(); tags = lambda a: [str(t) for t in a.tags]
def yarus(z): return 0 if z < -345 else 1 if z < -5 else 2 if z < 335 else 3
def gde(p, zapas=0):
    for i, (n, e, x0, y0, x1, y1) in enumerate(K):
        if e == yarus(p.z) and x0-zapas <= p.x <= x1+zapas and y0-zapas <= p.y <= y1+zapas: return i
    return -1
G = {l: a.get_actor_bounds(False) for a in A for l in [lab(a)] if l.startswith('Stena_') and '_verkh' not in l}; veshchi, kom1, kom2, vid = [], [], [], []
def dobavit(a, k, k2=-1, v=0):
    "v: 0 низкая вещь, 1 видна только из самой комнаты, 2 лампа"
    veshchi.append(a); kom1.append(k); kom2.append(k2); vid.append(v)
def predmet(mesh, name, p, yaw=0, sc=None, mat=None, k=None, v=1):
    a = AS.spawn_actor_from_object(unreal.load_asset(mesh), p, Rot(0, 0, yaw)); a.set_actor_label('Komnata_'+name); a.set_folder_path('Korabl/Komnaty'); c = a.static_mesh_component; c.set_editor_property('use_default_collision', False); c.set_collision_profile_name('NoCollision'); c.set_editor_property('can_ever_affect_navigation', False); c.set_editor_property('cast_shadow', False)
    if sc: a.set_actor_scale3d(V(*sc))
    if mat: c.set_material(0, unreal.load_asset(mat))
    if k is not None: dobavit(a, k, NOM.get('koridor' if K[k][0] == 'holl_seredina' else 'koridor_niz', -1) if K[k][0] in ('holl_seredina', 'holl_niz') else -1, v)
    return a
def kub(name, x0, y0, z0, x1, y1, z1, mat, k=None, v=1): return predmet('/Engine/BasicShapes/Cube', name, V((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), sc=((x1-x0)/100, (y1-y0)/100, (z1-z0)/100), mat=mat, k=k, v=v)
dveri = [(a.get_actor_location(), lab(a)) for a in A if lab(a).startswith('Vykhod_') and abs(a.get_actor_location().y) < 700]
OSI = {}
def dymka(a, os_=0, mat='Dymka'):
    "Полупрозрачная стена поверх спрятанной. os_: 'x' стена вдоль X, 'y' вдоль Y"
    OSI[a.get_name()] = os_; c = a.static_mesh_component; c.set_editor_property('overlay_material', unreal.load_asset(MI+mat)); c.set_default_custom_primitive_data_float(0, {'x': 1, 'y': 2}.get(os_, 0))
kryshki, STENY, STOIT = [], {}, {}      # STOIT: где на каждой линии стена уже есть, чтобы у соседних комнат не было двух одинаковых
for i, (n, e, x0, y0, x1, y1) in enumerate(K):
    if n.startswith('pustota'): kryshki.append(None); continue
    z0, z1 = NIZ[e], POL[e]+318; m = MI+('Stena' if e < 2 else 'Stena_belaya'); j = 0
    for os_, at, a0, a1, luna in (('x', y0, x0, x1, 1), ('y', x1, y0, y1, 1), ('x', y1, x0, x1, 0), ('y', x0, y0, y1, 0)):       # luna: с этой стороны в окна светит луна
        otr = []
        for l, (o, b) in G.items():
            if yarus(o.z) != e: continue
            t, w, s, d = (o.y, b.y, o.x, b.x) if os_ == 'x' else (o.x, b.x, o.y, b.y)
            if w < 9 and abs(t-at) < 22 and min(s+d, a1)-max(s-d, a0) > 2: otr.append((max(s-d, a0), min(s+d, a1), t))
        naruzhu = e >= 2 and ((os_ == 'x' and abs(at) == 430) or (os_ == 'y' and at in (890, -890, -730)))
        if naruzhu:
            p = sorted((u, 60) for q, _ in dveri for u, w in [(q.x, q.y) if os_ == 'x' else (q.y, q.x)] if yarus(q.z) == e and abs(w-at) < 40 and a0 < u < a1); s = a0; otr = []
            for q, w in p: otr.append((s, q-w, at)); s = q+w
            otr.append((s, a1, at))
        snaruzhi = (os_ == 'x' and abs(at) == 560) or naruzhu; est = STOIT.setdefault((e, os_, at), []); okon = max(1, round((a1-a0)/300)) if snaruzhi and e and n != 'mostik' else 0
        otr.sort(); t = otr[0][2] if otr else at; s = a0
        if luna: STENY[n, os_] = t
        svobodno = lambda u: not any(p-1 < u < q+1 for p, q in est)
        def stena(p, q, za, zb):
            global j
            kr = sorted({p, q, *[u for w in est for u in w if p < u < q]})
            for p, q in zip(kr, kr[1:]):
                if q-p < 3 or not svobodno((p+q)/2): continue
                j += 1; dymka(kub(f'{n}_stena_{j}', *((p, t-8, za, q, t+8, zb) if os_ == 'x' else (t-8, p, za, t+8, q, zb)), m, i, 0), os_)
        for p, q, _ in otr+[(a1, a1, 0)]:
            if 3 < p-s <= 190: stena(s, p, POL[e]+230, z1)                 # перемычка над дверью
            if q <= p: break
            if n == 'mostik':                                              # рубка капитана: окна во всю стену
                stena(p, q, POL[e]+232, z1); k = max(1, round((q-p)/110))
                for r in range(k+1): u = p+(q-p)*r/k; stena(max(p, u-4), min(q, u+4), z0, POL[e]+232)
            else:
                u0 = p
                for u in ([-1947] if n == 'sanuzel' and os_ == 'x' else [a0+(a1-a0)*(h+.5)/okon for h in range(okon)]):      # в санузле окно над душем, иначе его закроют кабинки
                    if not p+52 < u < q-52 or not svobodno(u): continue
                    stena(u0, u-50, z0, z1); u0 = u+50; ug = {('x', 1): 0, ('y', 1): 90, ('x', 0): 180, ('y', 0): -90}[os_, luna]; c = V(u, t, z0) if os_ == 'x' else V(t, u, z0)
                    w = predmet(MO+'Stena_okno', f'{n}_okno_{os_}{round(u)}', c, ug, (1, 1, (z1-z0)/238), k=i, v=0); sl = [str(x) for x in w.static_mesh_component.get_material_slot_names()]; w.static_mesh_component.set_material(sl.index('Stena'), unreal.load_asset(m)); [w.static_mesh_component.set_material(sl.index(x), unreal.load_asset(MI+'Latun_okna')) for x in ('Latun', 'Metall')]; dymka(w, os_)
                    if not luna: continue
                    naklon = Rot(0, -48, 108);      # тот же угол, что у луны и солнца в svet.py
                    c = c+V(0, 0, 92*(z1-z0)/238); L = predmet(MO+'Luch_okna', f'{n}_luch_{os_}{round(u)}', c if os_ == 'x' else c-V(26, 0, 0), k=i); L.set_actor_rotation(naklon, False)
                    P = AS.spawn_actor_from_class(unreal.SpotLight, c+unreal.MathLibrary.get_forward_vector(naklon)*18, naklon); P.set_actor_label(f'Komnata_{n}_svet_okna_{os_}{round(u)}'); P.set_folder_path('Korabl/Komnaty'); P.tags = ['Svet_okna']; q1 = P.spot_light_component; q1.set_mobility(unreal.ComponentMobility.MOVABLE); P.set_actor_rotation(naklon, False)
                    [q1.set_editor_property(x, y) for x, y in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=45, use_temperature=True, temperature=8200, attenuation_radius=480, inner_cone_angle=11, outer_cone_angle=16, cast_shadows=True).items()]; dobavit(P, i, -1, 1)
                stena(u0, q, z0, z1)
            s = max(s, q)
        est.append((a0, a1))
    kryshki.append(None)
# рисунки и надписи команды краской и фломастером: комната, стена (x дальняя, y правая), место вдоль стены от угла, высота низа над полом, размер, картинка из blender/risunki
D, N_ = 1.7, 62     # флаги городов: размер и высота на низкой стене между каютами
for n, os_, u, z, s, kart in (('kayuta_1', 'x', 52, 180, .98, 'Flag_kraska'), ('kayuta_1', 'x', 250, 178, .96, 'Slava'), ('kayuta_1', 'y', 180, N_, D, 'Kharkiv'), ('kayuta_1', 'y', 320, 72, 1.25, 'Dni'),
        ('kayuta_2', 'x', 52, 180, .98, 'Vdoma'), ('kayuta_2', 'x', 250, 178, .96, 'Flag_flomaster'), ('kayuta_2', 'y', 180, N_, D, 'Kyiv'), ('kayuta_2', 'y', 320, N_, D, 'Dnipro'),
        ('kayuta_3', 'x', 52, 180, .98, 'Razom'), ('kayuta_3', 'x', 250, 178, .96, 'Flag_kraska'), ('kayuta_3', 'y', 180, N_, D, 'Zakarpattya'), ('kayuta_3', 'y', 320, N_, D, 'Kherson'),
        ('kayuta_4', 'x', 52, 180, .98, 'Mamo'), ('kayuta_4', 'x', 250, 178, .96, 'Nadiya'), ('kayuta_4', 'y', 180, N_, D, 'Krym'), ('kayuta_4', 'y', 320, N_, D, 'Odesa'),
        ('kayuta_5', 'x', 52, 180, .98, 'Vesna'), ('kayuta_5', 'x', 250, 178, .96, 'Flag_kraska'), ('kayuta_5', 'y', 180, N_, D, 'Lviv'), ('kayuta_5', 'y', 320, 72, 1.25, 'Dim'),
        ('kubrik', 'x', 230, 128, 1.2, 'Flag_kraska'), ('kubrik', 'x', 230, 215, 1.15, 'Slava'), ('kubrik', 'y', 250, N_, D, 'Mykolaiv'), ('kubrik', 'y', 380, N_, D, 'Mariupol')):
    i = NOM[n]; _, e, x0, y0, x1, y1 = K[i]; t = STENY[n, os_]; predmet(MO+'Risunok', f'{n}_risunok_{kart}', V(x0+u, t+8.4, POL[e]+z) if os_ == 'x' else V(t-8.4, y0+u, POL[e]+z), 0 if os_ == 'x' else 90, (s, 1, s), MI+'Risunok_'+kart, i)
# перекрытия: у каждой комнаты своё
for i, (n, e, x0, y0, x1, y1) in enumerate(K):
    z0 = NIZ[e]; kryshki[i] = kub(f'{n}_krysha', x0+1, y0+1, z0-8, x1-1, y1-1, z0-5, '/Game/NashaIgra/Korabl/Materialy/M_Krysha'); kryshki[i].static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); kan = unreal.LightingChannels(); kan.set_editor_property('channel0', False); kan.set_editor_property('channel1', True); kryshki[i].static_mesh_component.set_editor_property('lighting_channels', kan)   # лампы комнаты не светят на перекрытие
# луна светит и на перекрытия, иначе они почти чёрные
for a in A:
    if isinstance(a, unreal.DirectionalLight):
        kan = unreal.LightingChannels(); kan.set_editor_property('channel0', True); kan.set_editor_property('channel1', True); a.light_component.set_editor_property('lighting_channels', kan); print('luna', a.get_actor_label())
for a in A:                                                                # низкие стены надстройки из той же белой стали
    if isinstance(a, unreal.StaticMeshActor) and lab(a).startswith(('Stena_', 'Nadstroyka', 'Rubka')) and yarus(a.get_actor_bounds(False)[0].z) > 1:
        for q, x in enumerate(a.static_mesh_component.get_materials()):
            if x and x.get_name() == 'MI_Korabl_Belyy': a.static_mesh_component.set_material(q, unreal.load_asset(MI+'Stena_belaya')); print('stal', lab(a))
for a in A:                                                                # низ стен, надстройка и кабинки в туалете
    if isinstance(a, unreal.StaticMeshActor) and lab(a).startswith(('Stena_', 'Nadstroyka_niz', 'Rubka_niz', 'Kabinki_')) and '_verkh' not in lab(a): b = a.get_actor_bounds(False)[1]; dymka(a, 0 if not lab(a).startswith('Stena_') else 'x' if b.y < 9 else 'y', 'Dymka_kabinok' if lab(a).startswith('Kabinki_') else 'Dymka')
def kraya():
    "Сообщает дымке, где стена начинается и кончается: у дверей и углов она тает, на стыках кусков нет"
    linii = {}
    for a in AS.get_all_level_actors():
        c = a.static_mesh_component if isinstance(a, unreal.StaticMeshActor) else None; o_ = c and c.get_editor_property('overlay_material')
        if not o_ or o_.get_name() != 'MI_Korabl_Dymka': continue
        o, b = a.get_actor_bounds(False); w = OSI.get(a.get_name())
        if not w: continue
        t, s, r = (o.y, o.x, b.x) if w == 'x' else (o.x, o.y, b.y); linii.setdefault((yarus(o.z), w, round(t/24), (o.z-b.z)-POL[yarus(o.z)] > 200), []).append([s-r, s+r, c])
    for v in linii.values():
        v.sort(key=lambda q: q[0]); g = []
        for q in v:
            if g and q[0] < g[-1][1]+12: g[-1][1] = max(g[-1][1], q[1]); g[-1][2].append(q[2])
            else: g.append([q[0], q[1], [q[2]]])
        for p, q, cs in g:
            for c in cs: c.set_default_custom_primitive_data_float(1, p); c.set_default_custom_primitive_data_float(2, q)
    print('linii sten', len(linii))
kraya()
# плафоны и лучи под потолочными лампами
for a in A:
    l = lab(a)
    if not l.startswith('Lampa_') or abs(a.get_actor_location().y) > 700: continue
    p = a.get_actor_location(); i = gde(p)
    if i < 0: print('lampa vne komnat', l, p.to_tuple()); continue
    n, e, x0, y0, x1, y1 = K[i]; r = min(p.x-x0, x1-p.x, p.y-y0, y1-p.y); s = max(.45, min(1, (r-6)/150)); q = predmet(MO+'Lampa_potolok', 'plafon_'+l, p, sc=(s, s, 1)); dobavit(q, i, NOM.get(PROHOD.get(n, ''), -1), 1); q.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE); q.attach_to_actor(a, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)
# вещи уровня по комнатам
NE = ('Stena_', 'Pol_', 'Peremychka', 'Pregrada', 'Korpus', 'Nadstroyka', 'Rubka', 'Paluba', 'Potolok', 'More', 'Komnata_', 'Truba_niz', 'Truba_verkh', 'Krug_', 'Falshbort', 'Leera', 'Perila_mostika', 'Mostovaya'); dvizh = []; TR = {'Trap_niz': ('holl_niz', 'holl_seredina'), 'Trap_seredina': ('holl_seredina', 'nadstroyka'), 'Trap_rubka': ('nadstroyka', 'rubka')}
for a in A:
    l, c = lab(a), a.get_class().get_name(); o, b = a.get_actor_bounds(False); p = a.get_actor_location() if isinstance(a, unreal.Light) or c.startswith('BP_') else o
    if l in TR: dobavit(a, NOM[TR[l][0]], NOM[TR[l][1]]); continue
    if l.startswith(NE) or l.startswith('Svet_Vykhod'): continue
    if c in ('BP_Kholodilnik_C', 'BP_Kabinka_dver_C'): dobavit(a, gde(p), -1, 0); continue
    if c.startswith('BP_'):
        if (c.endswith('_vid_C') or c in ('BP_Batareya_C', 'BP_Yashchik_mekhanika_C', 'BP_Filtr_C', 'BP_Generator_zadanie_C', 'BP_Kurtka_na_kryuchke_C')): dvizh.append(a)
        continue
    if not isinstance(a, (unreal.StaticMeshActor, unreal.Light, unreal.TextRenderActor, unreal.DecalActor)) or isinstance(a, unreal.DirectionalLight): continue
    i = gde(V(p.x, p.y, p.z))
    if i >= 0: dobavit(a, i, -1, 2 if isinstance(a, unreal.Light) else 0)
# выключатели: внутри комнаты у двери, гасят все лампы комнаты
lampy = {}
for a, k, q in zip(veshchi, kom1, vid):
    if q == 2 or 'Svet_okna' in tags(a): lampy.setdefault(k, []).append(a)
dv = {}
for vx in (1, 0):
    lin = {}
    for l, (o, b) in G.items():
        if (b.y if vx else b.x) < 9: lin.setdefault((yarus(o.z), round(o.y if vx else o.x)), []).append((o.x-b.x, o.x+b.x) if vx else (o.y-b.y, o.y+b.y))
    for (e, t), q in lin.items():
        q.sort()
        for (_, p1), (p2, _) in zip(q, q[1:]):
            if not 60 < p2-p1 < 190: continue
            for h in (-1, 1):
                k = gde(V((p1+p2)/2, t+40*h, POL[e]+50) if vx else V(t+40*h, (p1+p2)/2, POL[e]+50)); dv.setdefault(k, []).append((vx, t, p1, p2, h))
zan = [(o, b) for a in A if isinstance(a, unreal.StaticMeshActor) and not lab(a).startswith(NE) for o, b in [a.get_actor_bounds(False)]]
for k, (n, e, *_) in enumerate(K):
    if e == 0 or n in PROHOD or k not in dv or k not in lampy: continue
    best = None
    for vx, t, p1, p2, h in dv[k]:
        for u in (p2+20, p1-20, p2+38, p1-38):
            c = V(u, t+8.5*h, POL[e]) if vx else V(t+8.5*h, u, POL[e])
            if gde(V(c.x, c.y, POL[e]+50)) != k: continue
            m = sum(abs(c.x-o.x) < b.x+8 and abs(c.y-o.y) < b.y+8 and abs(c.z+100-o.z) < b.z+20 for o, b in zan)
            if best is None or m < best[0]: best = (m, c, (0 if h > 0 else 180) if vx else (-90 if h > 0 else 90))
    if best is None: print('net mesta dlya vyklyuchatelya', n); continue
    s = AS.spawn_actor_from_class(unreal.load_object(None, '/Game/NashaIgra/Korabl/BP_Vyklyuchatel.BP_Vyklyuchatel_C'), best[1], Rot(0, 0, best[2])); s.set_actor_label('Komnata_vyklyuchatel_'+n); s.set_folder_path('Korabl/Komnaty'); s.set_editor_property('Lampy', lampy[k]); dobavit(s, k, -1, 0); print('vyklyuchatel', n, len(lampy[k]), best[0], best[1].to_tuple())
u = AS.spawn_actor_from_class(unreal.load_object(None, '/Game/NashaIgra/Korabl/BP_Komnaty.BP_Komnaty_C'), V(0, 0, 0)); u.set_actor_label('Komnata_upravlenie'); u.set_folder_path('Korabl/Komnaty')
for k, x in dict(Ot=[V(x0, y0, e) for _, e, x0, y0, x1, y1 in K], Do=[V(x1, y1, e) for _, e, x0, y0, x1, y1 in K], Kryshki=kryshki, Veshchi=veshchi, Komnata_1=kom1, Komnata_2=kom2, Vid=vid, Dvizh=dvizh, Prohod=[k[0] in PROHOD for k in K], Zapert=[k[0].startswith('pustota') for k in K]).items(): u.set_editor_property(k, x)
print('komnat', len(K), 'veshchey', len(veshchi), 'dvizhutsya', [lab(a) for a in dvizh])
