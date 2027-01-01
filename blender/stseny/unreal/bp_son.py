# Собирает сон и календарь (Г-7, #60): кровать с вопросом BP_Krovat, сцену BP_Stsena_son, задание «Ложитесь спать» в BP_Zadachi.
# Запускать внутри редактора Unreal после bp_administrator_foto.py, можно повторно. Нужны плагины ToolsetRegistry, EditorToolset, BlueprintToolsets
# Звуки делает zvuki_sna.py. Если они изменились, впишите папку с ними в переменную окружения ZVUKI_SNA, иначе скрипт берёт уже загруженные
import unreal, os, json
KOREN = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..'))
exec(open(os.path.join(KOREN, 'blender', 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
D = '/Game/NashaIgra/Stseny/'; S = D+'BP_Stsena_son'; K = D+'BP_Krovat'; R = '/Game/NashaIgra/Razgovory/BP_Razgovory'; Z = '/Game/NashaIgra/Obshchee/Zadachi/BP_Zadachi'; DT = '/Game/NashaIgra/Razgovory/DT_Dialogi'
GG = '/Game/NashaIgra/Personazh/BP_Personazh'; GOL = '/Game/NashaIgra/Vyzhivanie/Golod/BP_Golod_korablya'; BPI = '/Game/NashaIgra/Obshchee/BPI_Vzaimodeystvie'; MI = '/Game/NashaIgra/Urovni/Materialy/MI_Korabl_'
V = unreal.Vector; Rot = unreal.Rotator; MEL = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty; kl = lambda p: f'"{p}.{p.rsplit("/", 1)[1]}_C"'
def chitat(p, graf): return json.loads(str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(p), scope=graf))).get_editor_property('value')))['returnValue']['dsl']
def funktsiya(p, n, dsl):
    b = unreal.load_asset(p)
    if n not in [str(g.get_name()) for g in B.list_graphs(b)]: B.add_function_graph(b, n)
    zapisat(p, dsl, n)
def pravka(p, graf, metka, *zameny):
    s = chitat(p, graf)
    if metka in s: print('uzhe est', graf); return
    for a, n in zameny: assert s.count(a) == 1, (graf, a, s.count(a)); s = s.replace(a, n)
    zapisat(p, s, graf)
if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_file(unreal.load_asset(DT), os.path.join(KOREN, 'dannye', 'dialogi.csv')): raise Exception('dialogi.csv ne prochitan')
EAL.save_asset(DT)

# --- Картинки календаря без сглаживания и звуки
fayly = [(os.path.join(KOREN, 'blender', 'stseny', f+'.png'), n) for f, n in (('kalendar', 'T_Kalendar'), ('kalendar_zacherknut', 'T_Kalendar_zacherknut'))]
if os.environ.get('ZVUKI_SNA'): fayly += [(os.path.join(os.environ['ZVUKI_SNA'], n+'.wav'), n) for n in ('S_Karandash_1', 'S_Karandash_2', 'S_Karandash_3', 'S_Gudok')]
ts = []
for f, n in fayly:
    t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f, destination_path=D[:-1], destination_name=n, automated=True, replace_existing=True, save=False).items()]; ts.append(t)
AT.import_asset_tasks(ts)
for n in ('T_Kalendar', 'T_Kalendar_zacherknut'):
    tx = unreal.load_asset(D+n); [tx.set_editor_property(k, v) for k, v in dict(filter=unreal.TextureFilter.TF_NEAREST, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, srgb=True, never_stream=True).items()]
for _, n in fayly: EAL.save_asset(D+n)

# --- Материалы. Оба целиком считает код, числа в них пишет сцена
def material(n, kod, chisla, tekstury, svetitsya):
    m = unreal.load_asset(D+n) if EAL.does_asset_exist(D+n) else AT.create_asset(n, D[:-1], unreal.Material, unreal.MaterialFactoryNew())
    MEL.delete_all_material_expressions(m); ins = []; e = lambda c, y: MEL.create_material_expression(m, c, -700, y)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0); c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); c.set_editor_property('code', kod)
    uz = [('UV', e(unreal.MaterialExpressionTextureCoordinate, -200))]
    for i, (x, v) in enumerate(chisla.items()): u = e(unreal.MaterialExpressionScalarParameter, i*90); u.set_editor_property('parameter_name', x); u.set_editor_property('default_value', v); uz.append((x, u))
    for i, (x, p) in enumerate(tekstury.items()): u = e(unreal.MaterialExpressionTextureObject, 800+i*150); tx = unreal.load_asset(p); u.set_editor_property('texture', tx); u.set_editor_property('sampler_type', MEL.get_default_sampler_type(tx) if hasattr(MEL, 'get_default_sampler_type') else (unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if tx.get_editor_property('srgb') else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)); uz.append((x, u))
    for x, _ in uz: q = unreal.CustomInput(); q.set_editor_property('input_name', x); ins.append(q)
    c.set_editor_property('inputs', ins)
    for x, u in uz: assert MEL.connect_material_expressions(u, '', c, x), (n, x)
    if svetitsya: m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); MEL.connect_material_property(c, '', MP.MP_EMISSIVE_COLOR)
    else:
        MEL.connect_material_property(c, '', MP.MP_BASE_COLOR); g = e(unreal.MaterialExpressionConstant, 1200); g.set_editor_property('r', .8); MEL.connect_material_property(g, '', MP.MP_ROUGHNESS)
        g = e(unreal.MaterialExpressionConstant, 1300); g.set_editor_property('r', .15); MEL.connect_material_property(g, '', MP.MP_SPECULAR)
    MEL.recompile_material(m); EAL.save_asset(D+n); return m
# Календарь: сколько дней прошло, столько клеток берём из второй картинки. Днём клетка пустая, вечером в ней рисуются два штриха, один за другим
m_kal = material('M_Kalendar', """float2 px = floor(UV*float2(112, 144)); float2 uv = (px+.5)/float2(112, 144);
float2 q = px-float2(6, 58); float2 kl = floor(q/float2(17, 16)); float2 v = q-kl*float2(17, 16);
float nomer = kl.y*6+kl.x; float vnutri = step(0, q.x)*step(0, q.y)*step(kl.x, 5.5)*step(kl.y, 4.5);
float d = nomer < floor(Dney) ? 1 : (nomer > floor(Dney) ? 0 : frac(Dney)); float c = saturate((d-.5)/.42);
float a = (v.x-3)/9, b = (v.y-3)/8; float pervyy = step(abs(a-b), .3);     // первый штрих идёт слева направо вниз, второй справа налево вниз
float vidno = pervyy > .5 ? step(a, c*2*1.5-.3) : step(b, (c*2-1)*1.5-.3);
float3 pusto = Texture2DSampleLevel(Pusto, PustoSampler, uv, 0).rgb, zach = Texture2DSampleLevel(Zach, ZachSampler, uv, 0).rgb;
return lerp(pusto, zach, vidno*vnutri*step(.001, c));""", dict(Dney=0.0), dict(Pusto=D+'T_Kalendar', Zach=D+'T_Kalendar_zacherknut'), False)
# Вид из иллюминатора: небо, солнце, море, льдины и иней на стекле. Настоящие море и часы корабля не участвуют
m_vid = material('M_Son_okno', """struct F { float h(float2 p) { uint2 q = asuint(int2(floor(p+.5)))*uint2(1597334677u, 3812015801u); uint n = (q.x^q.y)*1597334677u; n ^= n>>15; n *= 2246822519u; n ^= n>>13; return float(n & 0xffffffu)/16777216.0; }
  float2 h2(float2 p) { float n = h(p); return float2(n, h(p+float2(37, 91))); }
  float n(float2 p) { float2 i = floor(p), f = frac(p); f = f*f*(3-2*f); return lerp(lerp(h(i), h(i+float2(1, 0)), f.x), lerp(h(i+float2(0, 1)), h(i+1), f.x), f.y); }
  float fbm(float2 p) { return n(p)*.55+n(p*2.1+7.7)*.3+n(p*4.3+3.1)*.15; } } f;
float2 p = (UV-.5)*2; p.y = -p.y; float2 st = p-float2(.06, -.035); float r = length(st)/Radius;     // st от середины того, что видно сквозь обод
float pr = saturate(Den/30), fr = frac(Den), sol = -cos(fr*6.28318);                       // sol: -1 полночь, 1 полдень
float d = lerp(lerp(.6, .5, pr), smoothstep(-.35, .45, sol), Razmakh), zar = (1-smoothstep(0, .6, abs(sol-.05)))*Razmakh*(1-.8*pr);
float gor = -.02+Kren*p.x; float y = p.y-gor;
float3 nn = float3(.004, .009, .026), gn = float3(.014, .026, .06), nd = lerp(float3(.13, .33, .62), float3(.40, .48, .55), pr), gd = lerp(float3(.52, .72, .84), float3(.66, .71, .74), pr);
float k = pow(saturate(1-y/1.1), 2.4); float3 nebo = lerp(lerp(nn, nd, d), lerp(gn, gd, d), k);
float obl = smoothstep(.45, .8, f.fbm(float2(p.x*1.3+Vremya*.03+Den*.35, y*4.5+Den*.1)));
nebo = lerp(nebo, lerp(float3(.01, .016, .035), lerp(float3(.85, .88, .9), float3(.62, .66, .69), pr), d), obl*lerp(.45, .8, pr)*saturate(y*5));
nebo += zar*float3(.85, .33, .10)*pow(saturate(1-abs(y)/.9), 4);
float2 zk = floor(p*38); nebo += step(.985, f.h(zk))*smoothstep(.45, .1, length(frac(p*38)-.5))*(1-d)*Razmakh*(1-obl)*.5*f.h(zk+3);
float2 sp = float2((fr-.5)*2.3, gor+lerp(.62, .36, pr)*sol); float ds = length(p-sp), vis = smoothstep(-.12, .12, sol)*lerp(.12, 1, Razmakh);
float3 sc = lerp(float3(1, .70, .30), float3(.80, .86, .92), smoothstep(0, .85, pr)); sc = lerp(sc, float3(1, .45, .15), zar*.7);
nebo = lerp(nebo, sc*lerp(1.5, .95, pr), smoothstep(.105, .085, ds)*vis*lerp(1, .55, pr)); nebo += sc*vis*(exp(-ds*lerp(4.2, 3, pr))*lerp(.45, .10, pr));
float3 itog = nebo;
if (y < 0) {
  float z = 1/(.05-y); float2 g = float2(p.x*z, z)*1.15+float2(Vremya*.16, 0); float dal = saturate((z-2.2)/15);
  float vol = f.fbm(float2(g.x*1.6, g.y*3.2+Vremya*.5)); float3 vd = lerp(float3(.03, .15, .24), float3(.09, .17, .22), pr);
  float3 more = lerp(float3(.003, .008, .02), vd, d)*(.55+.9*vol); more += sc*vis*exp(-abs(p.x-sp.x)*5)*pow(vol, 4)*lerp(1.6, .4, pr);
  // Льдины: неправильные многоугольники, с каждым днём их больше, а воды между ними меньше
  float2 w = g*1.25, iw = floor(w); float f1 = 9, f2 = 9; float2 id = 0;
  [loop] for (int i = -1; i <= 1; i++) [loop] for (int j = -1; j <= 1; j++) { float2 c = iw+float2(i, j); float2 o = f.h2(c)*.8+.1; float s = length((c+o-w)*float2(1, 1.15)); if (s < f1) { f2 = f1; f1 = s; id = c; } else if (s < f2) f2 = s; }
  float mnogo = smoothstep(.16, .95, pr); float est = step(f.h(id+53), mnogo*.97)*step(.001, mnogo), shchel = lerp(.34, .07, mnogo)+.1*(f.n(w*5)-.5), kr = f2-f1;
  float led = est*smoothstep(shchel, shchel+.05, kr); float3 lts = lerp(float3(.03, .05, .09), lerp(float3(.74, .84, .90), float3(.68, .74, .78), pr), d)*(.8+.2*f.h(id+2))*(.88+.2*f.n(w*7));
  lts = lerp(lts*float3(.45, .68, .8), lts, smoothstep(shchel+.02, shchel+.16, kr)); more = lerp(more, lts, led);
  itog = lerp(more, lerp(gn, gd, d)*.92+zar*float3(.4, .15, .05), dal*dal*.85); }
// Иней растёт от края иллюминатора к середине. Рисунок взят из T_Iney: R узор, G когда лёд сюда дорастает, B толщина
float u = abs(frac(atan2(st.y, st.x)/6.28318+.5)*2-1); float2 iuv = float2(.02+.96*u, 1-saturate(1-r)*.55-.004); float3 x = Texture2DSampleLevel(Uzor, UzorSampler, iuv, 0).rgb;
float ros = Iney*1.05, est_led = smoothstep(0, .14, ros-x.g); float kray = smoothstep(1-.42*Iney, 1.02, r+.10*(f.fbm(p*7)-.5)*Iney)*saturate(Iney*3);
float gust = saturate(max(est_led*(.25*x.b+.75*x.r), kray*(.62+.38*x.r)));
itog = lerp(itog, lerp(float3(.03, .045, .08), float3(.74, .84, .90), d)*(.72+.45*x.r), gust);
float blik = st.x*.72+st.y*.7; itog += (smoothstep(.07, .05, abs(blik-.13))+.6*smoothstep(.02, .01, abs(blik-.25)))*lerp(.006, .035, d)*(1-gust);     // блик на стекле
return itog*Yarkost;""", dict(Den=0.0, Razmakh=1.0, Vremya=0.0, Iney=0.0, Kren=0.0, Radius=.65, Yarkost=1.0), dict(Uzor='/Game/NashaIgra/Vyzhivanie/Iney/T_Iney'), True)

# Своё стекло у иллюминатора корабля уже с инеем. Здесь иней нарастает на глазах и нарисован в M_Son_okno, поэтому стекло модели прозрачное
m = unreal.load_asset(D+'M_Son_steklo') or unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Son_steklo', D[:-1], unreal.Material, unreal.MaterialFactoryNew())
unreal.MaterialEditingLibrary.delete_all_material_expressions(m); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
x = unreal.MaterialEditingLibrary.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 0); x.set_editor_property('r', 0.0)
unreal.MaterialEditingLibrary.connect_material_property(x, '', unreal.MaterialProperty.MP_OPACITY_MASK); unreal.MaterialEditingLibrary.recompile_material(m); EAL.save_asset(D+'M_Son_steklo')

# --- Числа, которые кровать спрашивает у BP_Zadachi. Сами задания собираются в конце
b = unreal.load_asset(Z)
for a in (('Pora_spat', 'b', 'Обязательных заданий не осталось. Читает BP_Krovat'), ('Pusto_s', 'r', 'Когда обязательное задание было в последний раз, секунды игры'), ('Mesto_krovati', 'v', 'Где кровать героя'), ('Est_krovat', 'b', 'Кровать на уровне найдена')): var(b, *a)
B.compile_blueprint(b)
# --- Кровать: невидимая зона у нижней койки, вопрос показывает BP_Razgovory
b = bpnew(K, unreal.Actor)
for c, n in ((unreal.BoxComponent, 'Zona'), (unreal.SceneComponent, 'Mesto_geroya')): chast(b, c, n)
r = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintToolset', 'AddInterface', json.dumps(dict(blueprint=dict(refPath=ob(K)), interfaceClass=dict(refPath=ob(BPI)+'_C')))); e = str(r.get_editor_property('error') or '')
if e: bad.append(('interfeys', e[:300]))
for a in (('Razgovory', R+' Object Reference', 'Кто задаёт вопрос'), ('Zadachi', Z+' Object Reference', 'Знает, остались ли обязательные задания'), ('Mozhno', 'b', 'Сейчас можно лечь или уже задан вопрос')): var(b, *a)
B.compile_blueprint(b)
k = shablon(b, 'Zona'); k.set_editor_property('box_extent', V(8, 62, 30)); k.set_editor_property('relative_location', V(-36, 0, 62)); k.set_collision_profile_name('OverlapAllDynamic'); k.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
for x in (unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionChannel.ECC_CAMERA): k.set_collision_response_to_channel(x, unreal.CollisionResponseType.ECR_IGNORE)
k.set_editor_property('can_ever_affect_navigation', False); k.set_editor_property('hidden_in_game', True)
shablon(b, 'Mesto_geroya').set_editor_property('relative_location', V(-94, -10, 38))     # середина нижней койки: сюда ba3ilick положит героя
unreal.get_default_object(gen(K)).set_editor_property('tags', ['Krovat'])
RK = lambda x: f'(`{R}.{x}` (`self.Razgovory`))'
zapisat(K, f"""(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (not (`KismetSystemLibrary.IsValid` (`self.Razgovory`))) (set `self.Razgovory` (cast `{R}` (`GameplayStatics.GetActorOfClass` {kl(R)}) :!pure true)))
  (if (not (`KismetSystemLibrary.IsValid` (`self.Zadachi`))) (set `self.Zadachi` (cast `{Z}` (`GameplayStatics.GetActorOfClass` {kl(Z)}) :!pure true)))
  (bind (_g _ok) (cast `{GG}` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  ; Лечь можно после сцены с фотографией и разговора с администратором, который идёт за ней. Пока говорят другие или руки заняты, зоны нет: она не мешает E у человека и у куртки
  (if (and _ok (`KismetSystemLibrary.IsValid` (`self.Razgovory`)))
    (set `self.Mozhno` (or (== {RK('SKem')} self) (and (not (or (or {RK('Idet')} {RK('Obyavlenie')}) (or {RK('Stsena_vedet')} {RK('Administrator_zhdet')}))) (and (== (`{GG}.Zhest` _g) "None") (not (`{GG}.Ruki_zanyaty` _g))))))
    (`PrimitiveComponent.SetCollisionEnabled` (`self.Zona`) (select `bool` (`self.Mozhno`) :`false` (enumliteral `ECollisionEnabled` "NoCollision") :`true` (enumliteral `ECollisionEnabled` "QueryOnly")))))

(event `{BPI}.Ispolzovat` (params (Igrok :type "Actor Object Reference"))
  (if (`self.Mozhno`)
    (if {RK('Idet')}
      ; Вопрос ещё печатается: E показывает его сразу целиком
      (`{R}.NazhatE` (`self.Razgovory`) null)
      (elif (`KismetSystemLibrary.IsValid` (`self.Zadachi`))
        (`{R}.Nachat` (`self.Razgovory`) (select `bool` (`{Z}.Pora_spat` (`self.Zadachi`)) :`false` "Krovat_rano" :`true` "Krovat_pora" :!type "Name") self)))))
""")
zapisat(K, f"""(fn `TekstPodskazki` (params (Igrok :type "Actor Object Reference")) (returns (Tekst :type Text))
  (if (not (`self.Mozhno`))
    (return "")
    (elif (not {RK('Idet')})
      (return "Лечь спать")
      (elif (< {RK('Pokazano')} (`KismetStringLibrary.Len` {RK('Polnyy')}))
        (return "Дальше")
        (else (return ""))))))""", 'TekstPodskazki')
zapisat(K, """(fn `VremyaUderzhaniya` (params (Igrok :type "Actor Object Reference")) (returns (Sekundy :type "Float (double-precision)")) (return 0.0))""", 'VremyaUderzhaniya')

# --- Сцена: кусок каюты с иллюминатором и календарём, стоит высоко над кораблём, её никто больше не видит
b = bpnew(S, unreal.Actor); SM = unreal.StaticMeshComponent
STENY = {'Stena_sleva': (V(-125, 0, 121.5), V(2.6, .16, 2.43)), 'Stena_sprava': (V(235, 0, 121.5), V(2.6, .16, 2.43)), 'Stena_szadi': (V(55, 330, 121.5), V(6.4, .16, 2.43)), 'Potolok': (V(55, 160, 247), V(6.4, 3.6, .08)), 'Pol': (V(55, 160, -4), V(6.4, 3.6, .08)), 'Bok_1': (V(-250, 160, 121.5), V(.16, 3.6, 2.43)), 'Bok_2': (V(360, 160, 121.5), V(.16, 3.6, 2.43))}
for c, n in [(unreal.CineCameraComponent, 'Kamera'), (unreal.SceneComponent, 'Mesto_geroya'), (SM, 'Okno'), (SM, 'Vid'), (SM, 'Kalendar'), (unreal.PointLightComponent, 'Svet_dnya'), (unreal.SpotLightComponent, 'Svet_lampy')]+[(SM, n) for n in STENY]: chast(b, c, n)
for a in (('Shag', 'i', '0 темнеет, 1 темно, 2 идут дни, 3 гудок, 4 темнеет, 5 надпись и выбор'), ('Sek', 'r', 'Сколько секунд идёт этот шаг'), ('Vsego', 'r', 'Сколько секунд идёт сцена'), ('Dney', 'r', 'Сколько дней прошло, с долями: 2.5 это полдень третьего дня'), ('Den_s', 'r', 'Сколько секунд длится день сейчас'), ('Razmakh', 'r', 'Насколько ночь темнее дня. Дни мелькают быстро: разница почти пропадает, чтобы экран не мигал'), ('Zacherknuto', 'i', 'Сколько дней уже озвучено карандашом'),
          ('M_vid', 'MaterialInstanceDynamic Object Reference', 'Вид из иллюминатора'), ('M_kalendar', 'MaterialInstanceDynamic Object Reference', 'Календарь'), ('Povorot_kamery', 'Rotator Structure', 'Куда камера смотрит без покачивания'), ('Nadpis', '/Game/NashaIgra/Vyzhivanie/WBP_Holod Object Reference', '«Продолжение следует» и выбор'), ('Kachka', 'CameraShakeBase Object Reference', 'Качка камеры из BP_More. В сцене её сила 0: она рассчитана на камеру игры')): var(b, *a)
CHISLA = dict(Zatemnenie_s=(1.2, 'За сколько секунд темнеет и светлеет'), Temno_s=(.7, 'Сколько секунд темно перед календарём'), Pervyy_den_s=(1.12, 'Сколько секунд длится первый день'), Uskorenie=(.92, 'Во сколько раз каждый следующий день короче. 1 нельзя'), Pauza_s=(.5, 'Остановка перед последним днём'), Posledniy_den_s=(1.5, 'Сколько секунд длится последний, обведённый день'), Gudok_s=(2.8, 'Сколько секунд после начала гудка ещё видно календарь'), Gromko_karandash=(.3, 'Громкость карандаша'), Gromko_gudok=(.55, 'Громкость гудка'), Dyhanie=(1.0, 'Как сильно качается камера. 0: неподвижна'), Svet_dnya_kd=(9.0, 'Свет из окна днём, канделы'), Svet_lampy_kd=(16.0, 'Свет лампы на календарь, канделы'))
for k, (_, tip) in CHISLA.items(): var(b, k, 'r', tip, True)
B.compile_blueprint(b); cdo = unreal.get_default_object(gen(S)); [cdo.set_editor_property(k, v) for k, (v, _) in CHISLA.items()]
tg = cdo.get_editor_property('primary_actor_tick'); tg.set_editor_property('tick_group', unreal.TickingGroup.TG_POST_PHYSICS); cdo.set_editor_property('primary_actor_tick', tg)     # после остальных: надписи, которые они показали, сцена прячет в том же кадре
k = shablon(b, 'Kamera'); [k.set_editor_property(x, v) for x, v in dict(relative_location=V(10, 212, 98), relative_rotation=Rot(0, 0, -90), constrain_aspect_ratio=False).items()]
fb = k.get_editor_property('filmback'); fb.set_editor_property('sensor_width', 23.76); fb.set_editor_property('sensor_height', 13.365); k.set_editor_property('filmback', fb)
ls = k.get_editor_property('lens_settings'); [ls.set_editor_property(a, v) for a, v in dict(min_f_stop=1.2, max_f_stop=22.0, min_focal_length=12.0, max_focal_length=120.0).items()]; k.set_editor_property('lens_settings', ls); k.set_editor_property('current_focal_length', 29.0); k.set_editor_property('current_aperture', 16.0)
fs = k.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE); k.set_editor_property('focus_settings', fs)
pp = k.get_editor_property('post_process_settings'); [pp.set_editor_property(x, v) for x, v in dict(override_motion_blur_amount=True, motion_blur_amount=0.0).items()]; k.set_editor_property('post_process_settings', pp)
shablon(b, 'Mesto_geroya').set_editor_property('relative_location', V(10, 250, 60))     # отсюда герой смотрит на календарь. Если ba3ilick захочет показать его самого, место здесь
KUB = '/Engine/BasicShapes/Cube'; PL = '/Engine/BasicShapes/Plane'; k_nam = unreal.MathLibrary.make_rot_from_zy(V(0, 1, 0), V(0, 0, -1))     # плоскость смотрит в каюту, верх картинки вверх
def veshch(n, sm, mat, loc, sc, rot=None):
    c = shablon(b, n); c.set_editor_property('static_mesh', unreal.load_asset(sm)); c.set_editor_property('override_materials', [unreal.load_asset(x) if x else None for x in mat]); c.set_editor_property('relative_location', loc); c.set_editor_property('relative_scale3d', sc); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('can_ever_affect_navigation', False)
    if rot is not None: c.set_editor_property('relative_rotation', rot)
    # Свой канал света: солнце и лампы корабля сюда не достают
    lc = unreal.LightingChannels(); lc.set_editor_property('channel0', False); lc.set_editor_property('channel2', True); c.set_editor_property('lighting_channels', lc); return c
for n, (loc, sc) in STENY.items(): veshch(n, KUB, [MI+'Stena'], loc, sc)
veshch('Okno', '/Game/NashaIgra/Korabl/Modeli/SM_Stena_okno', [MI+'Stena', MI+'Latun_okna', MI+'Latun_okna', D+'M_Son_steklo'], V(55, 0, 0), V(1, 1, 1.021))
veshch('Vid', PL, [D+'M_Son_okno'], V(55, -12, 96), V(1, 1, 1), k_nam); veshch('Kalendar', PL, [D+'M_Kalendar'], V(-36, 8.8, 97), V(.56, .72, 1), k_nam)
for n, x in (('Svet_dnya', dict(relative_location=V(70, 190, 130), attenuation_radius=700, source_radius=40, cast_shadows=False, use_temperature=False)), ('Svet_lampy', dict(relative_location=V(-95, 150, 225), relative_rotation=unreal.MathLibrary.find_look_at_rotation(V(-95, 150, 225), V(-30, 8, 95)), attenuation_radius=500, source_radius=5, inner_cone_angle=14, outer_cone_angle=44, use_temperature=True, temperature=3000))):
    k = shablon(b, n); [k.set_editor_property(q, w) for q, w in dict(x, intensity_units=unreal.LightUnits.CANDELAS, intensity=0, mobility=unreal.ComponentMobility.MOVABLE).items()]; lc = unreal.LightingChannels(); lc.set_editor_property('channel0', False); lc.set_editor_property('channel2', True); k.set_editor_property('lighting_channels', lc)
B.compile_blueprint(b); EAL.save_asset(S)

PC = '(`GameplayStatics.GetPlayerController` 0)'; CM = '(`GameplayStatics.GetPlayerCameraManager` 0)'; G = '(`GameplayStatics.GetPlayerPawn` 0)'; ML = 'KismetMathLibrary'; HO = '/Game/NashaIgra/Vyzhivanie/WBP_Holod'; INV = '/Game/NashaIgra/Resursy/Inventar/BP_Inventar'; NAS = '/Game/NashaIgra/Nastroyki/WBP_Nastroyki'
STOYAT = (INV, R, '/Game/NashaIgra/Vyzhivanie/BP_Teplo_korablya', GOL, Z, '/Game/NashaIgra/Resursy/Gruz/BP_Gruz')     # инвентарь, разговоры, тепло, голод, задания и груз на время сцены стоят
POTOM = ('/Game/NashaIgra/Urovni/BP_Yarusy', '/Game/NashaIgra/Korabl/BP_Komnaty')     # эти останавливаем, только когда корабля уже не видно
tik = lambda p, i: f"""(bind _a{i} (`GameplayStatics.GetActorOfClass` {kl(p)}))
  (if (`KismetSystemLibrary.IsValid` _a{i}) (`self.SetActorTickEnabled` _a{i} false))
  """
ZATEM = lambda a, z: f'(`PlayerCameraManager.StartCameraFade` {CM} {a} {z} (`self.Zatemnenie_s`) (`{ML}.MakeColor` 0.0 0.0 0.0 1.0) false true)'
chislo = lambda m, n, z: f'(`MaterialInstanceDynamic.SetScalarParameterValue` (`self.{m}`) "{n}" {z})'
DSL = f"""; Игра на время сцены замирает. Зовётся каждый кадр. После сцены ничего не возвращается: дальше либо игра сначала, либо следующая сцена
(event `Ostanovit`
  {''.join(tik(p, i) for i, p in enumerate(STOYAT))}(`self.DisableInput` {G} {PC})
  (if (> (`self.Shag`) 0)
    {''.join(tik(p, 10+i) for i, p in enumerate(POTOM))}(`self.SetActorHiddenInGame` {G} true)
    (if (!= (`Controller.GetViewTarget` {PC}) self) (`PlayerController.SetViewTargetWithBlend` :self {PC} :NewViewTarget self))
    ; BP_Komnaty остановлен: стены сплошные, как с палубы
    (`KismetMaterialLibrary.SetVectorParameterValue` "/Game/NashaIgra/Korabl/Materialy/MPC_Steny.MPC_Steny" "Kamera" (`{ML}.MakeColor` 1.0 0.0 1.0 0.0))
    (if (not (`KismetSystemLibrary.IsValid` (`self.Kachka`)))
      (set `self.Kachka` (`PlayerCameraManager.StartCameraShake` :self {CM} :ShakeClass "/Game/NashaIgra/Korabl/More/BP_Kachka.BP_Kachka_C" :Scale 0.0))))
  ; Все надписи, кроме своей и меню настроек, уходят за край экрана. Меню по Tab работает и ставит сцену на паузу
  (bind _okna (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` "/Script/UMG.UserWidget" true))
  (for _o _okna
    (bind (_m _eto_menyu) (cast `{NAS}` _o :!pure true))
    (if _eto_menyu (`Widget.SetRenderTranslation` (`{NAS}.Podskazka` _m) (`{ML}.MakeVector2D` 0.0 -20000.0)))
    (if (not (or (== _o (`self.Nadpis`)) _eto_menyu))
      (`Widget.SetRenderTranslation` _o (`{ML}.MakeVector2D` 0.0 -20000.0)))))

; Место для следующей сцены: сон кончился, экран чёрный, гудок отзвучал. Когда будет сцена на льду, вместо надписи и выбора создавайте здесь её BP.
; Корабль к этому времени остановлен: что остановлено, написано в Ostanovit. Перед сценой на льду вызовите ItogYashchika в BP_Razgovory
(event `SonZakonchilsya`
  (bind _n (`|CreateWidget` {kl(HO)} {PC}))
  (set `self.Nadpis` _n)
  (`UserWidget.AddToViewport` _n 20)
  (`UserWidget.SetAnchorsInViewport` _n (struct :`Minimum` (0.5 0.5) :`Maximum` (0.5 0.5)))
  (`UserWidget.SetAlignmentInViewport` _n (0.5 0.5))
  (`Widget.SetVisibility` _n "HitTestInvisible")
  (`Widget.SetRenderOpacity` _n 0.0)
  (`TextBlock.SetText` (`{HO}.Zagolovok` _n) (`KismetTextLibrary.Conv_StringToText` "Продолжение следует"))
  (`TextBlock.SetText` (`{HO}.Nadpis` _n) (`KismetTextLibrary.Conv_StringToText` "[1] Начать сначала
[2] Выйти")))

(event `Sleduyushchiy` (params (Kakoy :type Integer))
  (set `self.Shag` Kakoy)
  (set `self.Sek` 0.0))

; Картинка по числу дней Dney: календарь, вид из окна, свет в каюте
(event `Kadr_dnya` (params (Dt :type "Float (double-precision)"))
  (set `self.Razmakh` (`{ML}.FInterpTo` (`self.Razmakh`) (`{ML}.MapRangeClamped` (`self.Den_s`) 0.3 0.75 0.1 1.0) Dt 5.0))
  (bind _pr (`{ML}.FClamp` (/ (`self.Dney`) 30.0) 0.0 1.0))
  (bind _sol (* -1.0 (`{ML}.Cos` (* 6.28318 (`self.Dney`)))))
  (bind _den (`{ML}.Lerp` 0.55 (`{ML}.FClamp` (/ (+ _sol 0.35) 0.8) 0.0 1.0) (`self.Razmakh`)))
  (bind _d (`self.Dyhanie`))
  (bind _t (`self.Vsego`))
  {chislo('M_kalendar', 'Dney', f'(`{ML}.FMin` (`self.Dney`) 30.0)')}
  {chislo('M_vid', 'Den', '(`self.Dney`)')}
  {chislo('M_vid', 'Razmakh', '(`self.Razmakh`)')}
  {chislo('M_vid', 'Vremya', '_t')}
  {chislo('M_vid', 'Iney', f'(`{ML}.FClamp` (/ (- _pr 0.12) 0.88) 0.0 1.0)')}
  {chislo('M_vid', 'Kren', f'(* _d (* 0.035 (`{ML}.Sin` (* _t 0.6))))')}
  ; Лампа в каюте горит всегда, вечером чуть сильнее. Свет из окна к концу месяца холоднее и слабее
  (`LightComponent.SetIntensity` (`self.Svet_dnya`) (* (`self.Svet_dnya_kd`) (* (`{ML}.Lerp` 0.06 1.0 _den) (`{ML}.Lerp` 1.0 0.7 _pr))))
  (`LightComponent.SetLightColor` (`self.Svet_dnya`) (`{ML}.LinearColorLerp` (`{ML}.MakeColor` 1.0 0.9 0.76 1.0) (`{ML}.MakeColor` 0.66 0.82 1.0 1.0) _pr) true)
  (`LightComponent.SetIntensity` (`self.Svet_lampy`) (* (`self.Svet_lampy_kd`) (`{ML}.Lerp` 1.0 0.75 _den)))
  (`SceneComponent.K2_SetRelativeRotation` (`self.Kamera`) (`{ML}.MakeRotator` (* _d (* 0.45 (`{ML}.Sin` (* _t 0.6)))) (+ (.pitch (`self.Povorot_kamery`)) (* _d (* 0.25 (`{ML}.Sin` (* _t 0.9))))) (+ (.yaw (`self.Povorot_kamery`)) (* _d (* 0.25 (`{ML}.Sin` (* _t 0.5)))))) false false))

; Дни идут сами: первый длится Pervyy_den_s, каждый следующий короче в Uskorenie раз, последний снова медленный
(event `Dni`
  (bind _q (`self.Uskorenie`))
  (bind _a (/ (`self.Pervyy_den_s`) (- 1.0 _q)))
  (bind _t29 (* _a (- 1.0 (`{ML}.MultiplyMultiply_FloatFloat` _q 29.0))))
  (if (< (`self.Sek`) _t29)
    (set `self.Dney` (/ (`{ML}.Loge` (- 1.0 (/ (`self.Sek`) _a))) (`{ML}.Loge` _q)))
    (set `self.Den_s` (* (`self.Pervyy_den_s`) (`{ML}.MultiplyMultiply_FloatFloat` _q (`self.Dney`))))
    (else
      (set `self.Dney` (+ 29.0 (`{ML}.FMax` 0.0 (/ (- (- (`self.Sek`) _t29) (`self.Pauza_s`)) (`self.Posledniy_den_s`)))))
      (set `self.Den_s` (`self.Posledniy_den_s`))))
  ; Карандаш слышно вечером каждого дня, а когда дни летят, через один
  (bind _n (`{ML}.FFloor` (+ (`self.Dney`) 0.5)))
  (if (and (> _n (`self.Zacherknuto`)) (<= _n 30))
    (set `self.Zacherknuto` _n)
    (if (or (> (`self.Den_s`) 0.2) (== (mod _n 2) 0))
      (`GameplayStatics.PlaySound2D` (select `int` (mod _n 3) :`0` "{ob(D+'S_Karandash_1')}" :`1` "{ob(D+'S_Karandash_2')}" :`2` "{ob(D+'S_Karandash_3')}" :!type "SoundBase Object Reference") (* (`self.Gromko_karandash`) (`{ML}.RandomFloatInRange` 0.8 1.0)) (`{ML}.FClamp` (/ 0.8 (`self.Den_s`)) 0.8 1.6) 0.0))))

(event `self.ReceiveBeginPlay`
  (set `self.M_vid` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Vid`) 0 null "None"))
  (set `self.M_kalendar` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Kalendar`) 0 null "None"))
  (set `self.Povorot_kamery` (`SceneComponent.RelativeRotation` (`self.Kamera`)))
  (set `self.Den_s` (`self.Pervyy_den_s`))
  (set `self.Razmakh` 1.0)
  ; Первая сцена после себя ещё десять секунд держит подсказку про настройки и включает инвентарь. Здесь это уже не нужно
  (bind _foto (`GameplayStatics.GetActorOfClass` {kl(D+'BP_Stsena_foto')}))
  (if (`KismetSystemLibrary.IsValid` _foto) (`self.K2_DestroyActor` _foto))
  ; Инвентарь мог быть открыт: закрываем, чтобы не остался курсор
  (bind (_inv _est) (cast `{INV}` (`GameplayStatics.GetActorOfClass` {kl(INV)}) :!pure true))
  (if _est (`{INV}.Zakryt` _inv))
  {ZATEM('0.0', '1.0')})

(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Sek` (+ (`self.Sek`) DeltaSeconds))
  (set `self.Vsego` (+ (`self.Vsego`) DeltaSeconds))
  (`self.Ostanovit`)
  (`self.Kadr_dnya` DeltaSeconds)
  (if (== (`self.Shag`) 0)
    (if (> (`self.Sek`) (+ (`self.Zatemnenie_s`) 0.1)) (`self.Sleduyushchiy` 1))
    (elif (== (`self.Shag`) 1)
      (if (> (`self.Sek`) (`self.Temno_s`))
        (`self.Sleduyushchiy` 2)
        {ZATEM('1.0', '0.0')})
      (elif (== (`self.Shag`) 2)
        (`self.Dni`)
        ; Календарь зачёркнут, за окном бледное утро и сплошной лёд: корабль даёт гудок
        (if (>= (`self.Dney`) 30.4)
          (`self.Sleduyushchiy` 3)
          (`GameplayStatics.PlaySound2D` "{ob(D+'S_Gudok')}" (`self.Gromko_gudok`) 1.0 0.0))
        (elif (== (`self.Shag`) 3)
          (if (> (`self.Sek`) (`self.Gudok_s`))
            (`self.Sleduyushchiy` 4)
            {ZATEM('0.0', '1.0')})
          (elif (== (`self.Shag`) 4)
            (if (> (`self.Sek`) (+ (`self.Zatemnenie_s`) 1.0))
              (`self.Sleduyushchiy` 5)
              (`self.SonZakonchilsya`))
            (elif (`KismetSystemLibrary.IsValid` (`self.Nadpis`))
              (`Widget.SetRenderOpacity` (`self.Nadpis`) (`{ML}.FClamp` (/ (`self.Sek`) 0.8) 0.0 1.0))
              (if (`PlayerController.WasInputKeyJustPressed` {PC} (struct :`KeyName` One))
                (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` (`GameplayStatics.GetCurrentLevelName` true)))
                (elif (`PlayerController.WasInputKeyJustPressed` {PC} (struct :`KeyName` Two))
                  (`KismetSystemLibrary.QuitGame` {PC} "Quit" false))))))))))
"""
if 'Kadr_dnya' not in chitat(S, 'EventGraph'): zapisat(S, DSL[:DSL.index('(event `self.ReceiveBeginPlay`')])     # сначала события, которые зовут остальные
zapisat(S, DSL)

# --- BP_Razgovory: ставит кровать и по ответу «Спать» включает сцену
funktsiya(R, 'LechSpat', f"""(fn `LechSpat`
  ; Зовёт ответ Krovat_spat. Сцена дальше ведёт всё сама, а разговоры, объявления и слова про свет молчат
  (set `self.Obyavlenie` true)
  (set `self.Stsena_vedet` true)
  (`Widget.SetVisibility` (`self.Vidzhet`) "Collapsed")
  (`|SpawnActorFromClass` {kl(S)} (`KismetMathLibrary.MakeTransform` (0.0 0.0 20000.0) (`KismetMathLibrary.MakeRotator` 0.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))""")
pravka(R, 'RasstavitEkipazh', 'BP_Krovat', ('  (if (> (`KismetArrayLibrary.Array_Length` _outactors_2) 0)\n', f'  (if (> (`KismetArrayLibrary.Array_Length` _outactors_2) 0)\n    ; Кровать героя: лечь спать. Ставим отсюда, чтобы не трогать уровень\n    (`|SpawnActorFromClass` {kl(K)} (`self.GetTransform` (`KismetArrayLibrary.Array_Get` _outactors_2)) "AlwaysSpawn" "MultiplyWithRoot" null null)\n'))
s = chitat(R, 'PokazatFrazu')
if 'Krovat_spat' not in s:
    a = '  (if (== Stroka "")\n    (`self.Zakonchit`)\n    (else\n'; assert s.count(a) == 1
    zapisat(R, s.replace(a, '  (if (== Stroka "")\n    (`self.Zakonchit`)\n    (elif (== Stroka "Krovat_spat")\n      ; Это не фраза, а ответ «Спать» у кровати\n      (`self.Zakonchit`)\n      (`self.LechSpat`)\n    (else\n').rstrip()+')', 'PokazatFrazu')
# Голос 0 в таблице: строка без «блаблабла»
pravka(R, 'Bla', '(> _golos 0.0)', ('  (if (> (`KismetArrayLibrary.Array_Length` (`self.Zvuki`)) 0)', '  (if (and (> _golos 0.0) (> (`KismetArrayLibrary.Array_Length` (`self.Zvuki`)) 0))'))

# --- BP_Zadachi: «Ложитесь спать», когда обязательных заданий не осталось

funktsiya(Z, 'ZhdyotObyazatelnoe', f"""(fn `ZhdyotObyazatelnoe` (returns (Da :type Boolean))
  ; Список пуст, но обязательное задание ещё появится. Таких пауз две: капитан ещё не знает, что герой познакомился с командой, и повар ещё не накормил первым обедом.
  ; Появилось новое обязательное дело с паузой перед ним: допишите его сюда. Стало дело необязательным: уберите
  (if (`KismetSystemLibrary.IsValid` (`self.Golod`))
    (return (or (not (`{R}.Kapitan_znaet` (`self.Razgovory`))) (== (`{GOL}.Videl` (`self.Golod`)) 0)))
    (else
      (return (not (`{R}.Kapitan_znaet` (`self.Razgovory`)))))))""")
funktsiya(Z, 'ZadanieSpat', f"""(fn `ZadanieSpat`
  (bind _zhdyot (`self.ZhdyotObyazatelnoe`))
  (bind _seychas (`GameplayStatics.GetTimeSeconds`))
  ; Смотрит не на отдельное дело, а на то, что главных заданий в списке нет две секунды подряд. Раздел «По желанию» не мешает. Разговор время не считает: после него может появиться новое дело
  (if (or _zhdyot (!= (`self.Glavnoe`) ""))
    (set `self.Pora_spat` false)
    (set `self.Pusto_s` _seychas)
    (elif (`{R}.Idet` (`self.Razgovory`))
      (set `self.Pusto_s` _seychas)
      (elif (> (- _seychas (`self.Pusto_s`)) 2.0)
        (set `self.Pora_spat` true))))
  (if (`self.Pora_spat`)
    (if (not (`self.Est_krovat`))
      (bind _krovati (`GameplayStatics.GetAllActorsWithTag` "Mesto_Krovat"))
      (if (> (`KismetArrayLibrary.Array_Length` _krovati) 0)
        (set `self.Mesto_krovati` (`self.K2_GetActorLocation` (`KismetArrayLibrary.Array_Get` _krovati)))
        (set `self.Est_krovat` true)))
    (`self.Dobavit` "Ложитесь спать" (`self.Mesto_krovati`) (`self.Est_krovat`))))""")
s = chitat(Z, 'Vybrat')
if 'ZadanieSpat' not in s: zapisat(Z, s.rstrip()[:-1]+'\n  ; Последним: ничего обязательного не осталось\n  (`self.ZadanieSpat`))', 'Vybrat')
for p in (K, S, R, Z): B.compile_blueprint(unreal.load_asset(p)); EAL.save_asset(p)
print('SON GOTOV' if not bad else bad)
