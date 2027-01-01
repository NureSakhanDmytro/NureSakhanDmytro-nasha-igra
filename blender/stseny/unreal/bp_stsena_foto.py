# Собирает первую сцену Г-7: BP_Stsena_foto (фотография, потом громкоговоритель) и учит BP_Razgovory её запускать. Можно запускать повторно. Нужны плагины ToolsetRegistry, EditorToolset, BlueprintToolsets
import unreal, os, json
KOREN = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..'))
exec(open(os.path.join(KOREN, 'blender', 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
D = '/Game/NashaIgra/Stseny/'; P = D+'BP_Stsena_foto'; R = '/Game/NashaIgra/Razgovory/BP_Razgovory'; V = unreal.Vector; MEL = unreal.MaterialEditingLibrary

# --- Фотография: картинка без сглаживания и два материала
t = unreal.AssetImportTask()
for k, v in dict(filename=os.path.join(KOREN, 'blender', 'stseny', 'foto.png'), destination_path=D[:-1], destination_name='T_Foto', automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
AT.import_asset_tasks([t]); tx = unreal.load_asset(D+'T_Foto')
for k, v in dict(filter=unreal.TextureFilter.TF_NEAREST, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, srgb=True, never_stream=True).items(): tx.set_editor_property(k, v)
EAL.save_asset(D+'T_Foto')
def material(n, kartinka):
    if EAL.does_asset_exist(D+n): return unreal.load_asset(D+n)
    m = AT.create_asset(n, D[:-1], unreal.Material, unreal.MaterialFactoryNew()); MP = unreal.MaterialProperty
    if kartinka: c = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, 0); c.set_editor_property('texture', tx); vyh = 'RGB'
    else: c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(.72, .7, .65, 1)); vyh = ''
    MEL.connect_material_property(c, vyh, MP.MP_BASE_COLOR)
    # Чуть светится сама, чтобы её было видно и в тёмной каюте
    s = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 300); s.set_editor_property('parameter_name', 'Svechenie'); s.set_editor_property('default_value', .04)
    u = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, 200); MEL.connect_material_expressions(c, vyh, u, 'A'); MEL.connect_material_expressions(s, '', u, 'B'); MEL.connect_material_property(u, '', MP.MP_EMISSIVE_COLOR)
    g = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450); g.set_editor_property('r', .55); MEL.connect_material_property(g, '', MP.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(D+n); return m
m_foto = material('M_Foto', True); m_bumaga = material('M_Foto_bumaga', False)

# --- Актёр сцены: стоит в точке Mesto_Krovat, все места считаются от неё
b = bpnew(P, unreal.Actor)
for c, n in ((unreal.CineCameraComponent, 'Kamera'), (unreal.SceneComponent, 'Mesto_geroya'), (unreal.SceneComponent, 'Ruki')): chast(b, c, n)
B.compile_blueprint(b)
def rebyonok(cls, n, roditel):
    hs = SS.k2_gather_subobject_data_for_blueprint(b); im = lambda h: str(SL.get_variable_name(SL.get_data(h)))
    if n in [im(h) for h in hs]: return
    h, _ = SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=[x for x in hs if im(x) == roditel][0], new_class=cls, blueprint_context=b)); SS.rename_subobject(h, unreal.Text(n))
for n in ('Bumaga', 'Foto'): rebyonok(unreal.StaticMeshComponent, n, 'Ruki')
for a in (('Razgovory', '/Game/NashaIgra/Razgovory/BP_Razgovory Object Reference', 'Кто показывает тексты'), ('Shag', 'i', '0 темнота, 1 фотография, 2 громкоговоритель, 3 темнеет, 4 темно и игра уже включена, 5 светлеет, 6 игра идёт, видна подсказка про настройки'), ('Sek', 'r', 'Сколько секунд идёт этот шаг'), ('Vsego', 'r', 'Сколько секунд идёт сцена'), ('Povorot', 'r', '0 смотрит на фотографию, 1 на громкоговоритель'),
          ('Tochka_foto', 'v', 'Где фотография'), ('Tochka_golosa', 'v', 'Где громкоговоритель'), ('Ruki_mesto', 'v', 'Где руки с фотографией в начале'), ('Okna', 'Array of UserWidget Object Reference', 'Надписи, которые спрятала сцена'), ('Nashyol', 'b', 'Громкоговоритель найден на уровне'), ('Menyu', '/Game/NashaIgra/Nastroyki/WBP_Nastroyki Object Reference', 'Меню настроек. Его подсказку сцена прячет и показывает после себя'), ('Kachka', 'CameraShakeBase Object Reference', 'Качка камеры из BP_More. В сцене её сила 0: она рассчитана на камеру игры')): var(b, *a)
CHISLA = dict(Temno_s=(1.0, 'Сколько секунд в начале темно'), Povorot_s=(1.3, 'За сколько секунд взгляд переходит на громкоговоритель'), Do_povorota_s=(.25, 'Через сколько после начала объявления герой поворачивается'), Zatemnenie_s=(.5, 'За сколько секунд темнеет в конце'), Diafragma_foto=(1.4, 'Чем меньше, тем сильнее размыто за фотографией'), Diafragma_potom=(16.0, 'Диафрагма после поворота: всё резко'), Podskazka_s=(10.0, 'Сколько секунд после сцены видна подсказка про настройки'), Dyhanie=(1.0, 'Как сильно дышат камера и руки. 0: неподвижны'))
for k, (_, tip) in CHISLA.items(): var(b, k, 'r', tip, True)
var(b, 'Golos_zapas', 'v', 'Где громкоговоритель от Mesto_Krovat, если на уровне его модели нет', True); B.compile_blueprint(b)
cdo = unreal.get_default_object(gen(P)); [cdo.set_editor_property(k, v) for k, (v, _) in CHISLA.items()]; cdo.set_editor_property('Golos_zapas', V(131, 50, 195))
tg = cdo.get_editor_property('primary_actor_tick'); tg.set_editor_property('tick_group', unreal.TickingGroup.TG_POST_PHYSICS); cdo.set_editor_property('primary_actor_tick', tg)     # после остальных: надписи, которые они показали, сцена прячет в том же кадре
GLAZA = V(-35, 10, 108); FOTO = V(1, 8, 90)     # глаза героя, сидящего на краю нижней койки, и фотография в его руках
k = shablon(b, 'Kamera'); k.set_editor_property('relative_location', GLAZA); k.set_editor_property('constrain_aspect_ratio', False)
fb = k.get_editor_property('filmback'); fb.set_editor_property('sensor_width', 23.76); fb.set_editor_property('sensor_height', 13.365); k.set_editor_property('filmback', fb)
ls = k.get_editor_property('lens_settings')
for a, v in dict(min_f_stop=1.2, max_f_stop=22.0, min_focal_length=12.0, max_focal_length=120.0, minimum_focus_distance=10.0).items(): ls.set_editor_property(a, v)
k.set_editor_property('lens_settings', ls); k.set_editor_property('current_focal_length', 26.0); k.set_editor_property('current_aperture', 1.4)
napr = unreal.MathLibrary.find_look_at_rotation(FOTO, GLAZA)     # ось X рук смотрит на глаза
k.set_editor_property('relative_rotation', unreal.MathLibrary.find_look_at_rotation(GLAZA, FOTO))
r = shablon(b, 'Ruki'); r.set_editor_property('relative_location', FOTO); r.set_editor_property('relative_rotation', napr)
shablon(b, 'Mesto_geroya').set_editor_property('relative_location', V(-60, 10, -10))     # сюда потом сядет герой: край койки, пол, лицом к +X
for n, sm, mat, loc, rot, sc in (('Bumaga', '/Engine/BasicShapes/Cube', m_bumaga, V(-.06, 0, 0), unreal.Rotator(0, 0, 0), V(.0008, .145, .145)), ('Foto', '/Engine/BasicShapes/Plane', m_foto, V(.02, 0, 0), None, V(.13, .13, 1))):
    c = shablon(b, n); c.set_editor_property('static_mesh', unreal.load_asset(sm)); c.set_editor_property('override_materials', [mat]); c.set_editor_property('relative_location', loc); c.set_editor_property('relative_scale3d', sc); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    # Плоскость смотрит на глаза, верх картинки вверх
    c.set_editor_property('relative_rotation', rot if rot is not None else unreal.MathLibrary.make_rot_from_zy(V(1, 0, 0), V(0, 0, -1)))
B.compile_blueprint(b); EAL.save_asset(P)

# --- BP_Razgovory: сцена ведёт первую мысль и объявление, текст тогда внизу экрана
rb = unreal.load_asset(R)
var(rb, 'So_stsenoy', 'b', 'Начинать игру сценой с фотографией. Нет: мысль и объявление идут поверх игры, как раньше', True); var(rb, 'Stsena_vedet', 'b', 'Идёт сцена: текст внизу экрана, следующую фразу включает она'); var(rb, 'Fraza_proshla', 'b', 'Фразу показали и выждали. Ставится, только когда ведёт сцена')
B.compile_blueprint(rb); unreal.get_default_object(gen(R)).set_editor_property('So_stsenoy', True)
def chitat(p, graf): return json.loads(str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(p), scope=graf))).get_editor_property('value')))['returnValue']['dsl']
def pravka(graf, *zameny):
    s = chitat(R, graf)
    if 'Stsena_vedet' in s or 'Fraza_proshla' in s: print('uzhe est', graf); return
    for a, n, skolko in zameny: assert s.count(a) == skolko, (graf, a, s.count(a)); s = s.replace(a, n)
    zapisat(R, s, graf)
pravka('Kadr', ("            (`self.Dalee`))\n", "            (if (`self.Stsena_vedet`) (set `self.Fraza_proshla` true) (else (`self.Dalee`))))\n", 1))
pravka('PokazatFrazu', ("(set `self.Pokazano` 0)", "(set `self.Fraza_proshla` false)\n          (set `self.Pokazano` 0)", 1))
pravka('PostavitVidzhet', ("(select `bool` _returnvalue :`false`", "(select `bool` (and _returnvalue (not (`self.Stsena_vedet`))) :`false`", 2))
pravka('EventGraph', ("    (`KismetSystemLibrary.Delay` 1.0)\n    (`self.Nachat` (`self.PervayaFraza`))", """    (bind _krovati (`GameplayStatics.GetAllActorsWithTag` "Mesto_Krovat"))
    ; Игра начинается сценой BP_Stsena_foto, она сама включает мысль и объявление
    (if (and (and (`self.So_stsenoy`) (== (`self.PervayaFraza`) "Foto")) (> (`KismetArrayLibrary.Array_Length` _krovati) 0))
      (set `self.Stsena_vedet` true)
      (`|SpawnActorFromClass` "/Game/NashaIgra/Stseny/BP_Stsena_foto.BP_Stsena_foto_C" (`self.GetTransform` (`KismetArrayLibrary.Array_Get` _krovati)) "AlwaysSpawn" "MultiplyWithRoot" null null)
      (else
        (`KismetSystemLibrary.Delay` 1.0)
        (`self.Nachat` (`self.PervayaFraza`))))""", 1))

# --- Сама сцена
PC = '(`GameplayStatics.GetPlayerController` 0)'; CM = '(`GameplayStatics.GetPlayerCameraManager` 0)'; G = '(`GameplayStatics.GetPlayerPawn` 0)'; RZ = '/Game/NashaIgra/Razgovory/BP_Razgovory'; YA = '/Game/NashaIgra/Urovni/BP_Yarusy'; KO = '/Game/NashaIgra/Korabl/BP_Komnaty'
rz = lambda x: f'(`{RZ}.{x}` (`self.Razgovory`))'; kl = lambda p: f'"{p}.{p.rsplit("/", 1)[1]}_C"'
GASNUT = ('/Game/NashaIgra/Vyzhivanie/BP_Teplo_korablya', '/Game/NashaIgra/Vyzhivanie/Golod/BP_Golod_korablya', '/Game/NashaIgra/Obshchee/Zadachi/BP_Zadachi')     # тепло, голод и задания на время сцены стоят
tik = lambda p, i, da: f"""  (bind _a{i} (`GameplayStatics.GetActorOfClass` {kl(p)}))
  (if (`KismetSystemLibrary.IsValid` _a{i}) (`self.SetActorTickEnabled` _a{i} {da}))
"""
ZATEM = lambda a, z, s: f'(`PlayerCameraManager.StartCameraFade` {CM} {a} {z} {s} (`KismetMathLibrary.MakeColor` 0.0 0.0 0.0 1.0) false true)'
DSL = f"""; Игра на время сцены замирает: герой не мёрзнет и не голодает, заданий, стрелок и шкал не видно, ярусы и стены не прячутся. Зовётся каждый кадр: часть актёров появляется позже сцены
(event `Ostanovit`
{''.join(tik(p, i, 'false') for i, p in enumerate(GASNUT))}  (bind _yaa (`GameplayStatics.GetActorOfClass` {kl(YA)}))
  (bind (_ya _yaok) (cast `{YA}` _yaa :!pure true))
  (if _yaok
    (`self.SetActorTickEnabled` _ya false)
    (for _v (`{YA}.Verkh` _ya)
      (if (`KismetSystemLibrary.IsValid` _v) (`self.SetActorHiddenInGame` _v false)))
    (`KismetArrayLibrary.Array_Clear` (`{YA}.Verkh` _ya)))
  ; BP_Komnaty сначала открывает каюту, пока темно, и только потом замирает. После этого стены сплошные, как с палубы
  (if (> (`self.Vsego`) (- (`self.Temno_s`) 0.1))
    (bind _koa (`GameplayStatics.GetActorOfClass` {kl(KO)}))
    (if (`KismetSystemLibrary.IsValid` _koa)
      (`self.SetActorTickEnabled` _koa false)
      (`KismetMaterialLibrary.SetVectorParameterValue` "/Game/NashaIgra/Korabl/Materialy/MPC_Steny.MPC_Steny" "Kamera" (`KismetMathLibrary.MakeColor` 1.0 0.0 1.0 0.0))))
  ; Все надписи, кроме текста самой сцены и меню настроек. Чужие беседы экипажа тоже прячем. Видимость и прозрачность надписей меняет сама игра, поэтому сцена их не трогает, а сдвигает надписи за край экрана
  (bind _okna (`WidgetBlueprintLibrary.GetAllWidgetsOfClass` "/Script/UMG.UserWidget" true))
  (for _o _okna
    (bind (_o2 _eto_menyu) (cast `/Game/NashaIgra/Nastroyki/WBP_Nastroyki` _o :!pure true))
    (if _eto_menyu
      (set `self.Menyu` _o2)
      (`Widget.SetRenderTranslation` (`/Game/NashaIgra/Nastroyki/WBP_Nastroyki.Podskazka` _o2) (`KismetMathLibrary.MakeVector2D` 0.0 -20000.0)))
    (if (not (or (== _o {rz('Vidzhet')}) _eto_menyu))
      (`Widget.SetRenderTranslation` _o (`KismetMathLibrary.MakeVector2D` 0.0 -20000.0))
      (`KismetArrayLibrary.Array_AddUnique` (`self.Okna`) _o))))

; Сцена кончилась: пока темно, всё возвращается на место
(event `Vernut_igru`
{''.join(tik(p, i, 'true') for i, p in enumerate(GASNUT+(YA, KO)))}  (for _o (`self.Okna`)
    (if (`KismetSystemLibrary.IsValid` _o) (`Widget.SetRenderTranslation` _o (`KismetMathLibrary.MakeVector2D` 0.0 0.0))))
  ; BP_Nastroyki гасит подсказку через 12 секунд, то есть ещё во время сцены. Поэтому показываем её здесь заново
  (if (`KismetSystemLibrary.IsValid` (`self.Menyu`))
    (`Widget.SetRenderTranslation` (`/Game/NashaIgra/Nastroyki/WBP_Nastroyki.Podskazka` (`self.Menyu`)) (`KismetMathLibrary.MakeVector2D` 0.0 0.0))
    (`Widget.SetVisibility` (`/Game/NashaIgra/Nastroyki/WBP_Nastroyki.Podskazka` (`self.Menyu`)) "HitTestInvisible"))
  (if (`KismetSystemLibrary.IsValid` (`self.Kachka`)) (set `CameraShakeBase.ShakeScale` (`self.Kachka`) 1.0))
  (`self.SetActorHiddenInGame` {G} false)
  (`self.EnableInput` {G} {PC})
  (`PlayerController.SetViewTargetWithBlend` :self {PC} :NewViewTarget {G}))

; Куда смотрит герой, где его руки и что в фокусе
(event `Vzglyad`
  (bind _k (`KismetMathLibrary.FInterpEaseInOut` 0.0 1.0 (`self.Povorot`) 2.2))
  (bind _d (`self.Dyhanie`))
  (bind _t (`self.Vsego`))
  (bind _gl (`SceneComponent.K2_GetComponentLocation` (`self.Kamera`)))
  ; Фотография стоит чуть выше середины кадра, внизу текст. Когда герой отворачивается, руки опускаются
  (bind _ot (`KismetMathLibrary.FindLookAtRotation` _gl (+ (`self.Tochka_foto`) (`KismetMathLibrary.MakeVector` 0.0 0.0 -2.0))))
  (bind _do (`KismetMathLibrary.FindLookAtRotation` _gl (`self.Tochka_golosa`)))
  (bind _v (`KismetMathLibrary.RLerp` _ot _do _k true))
  (`SceneComponent.K2_SetWorldRotation` (`self.Kamera`) (`KismetMathLibrary.MakeRotator` (* _d (* 0.5 (`KismetMathLibrary.Sin` (* _t 0.55)))) (+ (.pitch _v) (* _d (* 0.35 (`KismetMathLibrary.Sin` (* _t 1.3))))) (+ (.yaw _v) (* _d (* 0.3 (`KismetMathLibrary.Sin` (* _t 0.7)))))) false false)
  (`SceneComponent.K2_SetWorldLocation` (`self.Ruki`) (+ (`self.Ruki_mesto`) (`KismetMathLibrary.MakeVector` 0.0 (* _d (* 0.15 (`KismetMathLibrary.Sin` (* _t 0.9)))) (- (* _d (* 0.2 (`KismetMathLibrary.Sin` (* _t 1.6)))) (* 14.0 _k)))) false false)
  ; Фокус едет по 1/расстояние, так переход выглядит ровным
  (bind _rf (/ 1.0 (`KismetMathLibrary.FMax` (`KismetMathLibrary.Vector_Distance` _gl (`self.Tochka_foto`)) 5.0)))
  (bind _rg (/ 1.0 (`KismetMathLibrary.FMax` (`KismetMathLibrary.Vector_Distance` _gl (`self.Tochka_golosa`)) 5.0)))
  (set `CineCameraComponent.FocusSettings` (`self.Kamera`) (make `CameraFocusSettings` :`FocusMethod` "Manual" :`ManualFocusDistance` (/ 1.0 (`KismetMathLibrary.Lerp` _rf _rg _k))))
  (set `CineCameraComponent.CurrentAperture` (`self.Kamera`) (`KismetMathLibrary.Lerp` (`self.Diafragma_foto`) (`self.Diafragma_potom`) (* _k _k))))

(event `Sleduyushchiy` (params (Kakoy :type Integer))
  (set `self.Shag` Kakoy)
  (set `self.Sek` 0.0))

(event `self.ReceiveBeginPlay`
  (bind _ra (`GameplayStatics.GetActorOfClass` {kl(RZ)}))
  (set `self.Razgovory` (cast `{RZ}` _ra :!pure true))
  (`PlayerCameraManager.SetManualCameraFade` {CM} 1.0 (`KismetMathLibrary.MakeColor` 0.0 0.0 0.0 1.0) false)
  (set `self.Ruki_mesto` (`SceneComponent.K2_GetComponentLocation` (`self.Ruki`)))
  (set `self.Tochka_foto` (`self.Ruki_mesto`))
  (set `self.Tochka_golosa` (+ (`self.K2_GetActorLocation`) (`self.Golos_zapas`)))
  ; Громкоговоритель ищем по модели рядом с кроватью: переставят его на уровне, и взгляд пойдёт туда же
  (bind _vse (`GameplayStatics.GetAllActorsOfClass` "/Script/Engine.StaticMeshActor"))
  (for _a _vse
    (bind _c (`self.GetComponentByClass` _a "/Script/Engine.StaticMeshComponent"))
    (bind _sm (cast `StaticMeshComponent` _c :!pure true))
    (if (and (not (`self.Nashyol`)) (and (== (`StaticMeshComponent.StaticMesh` _sm) "/Game/NashaIgra/Korabl/Modeli/SM_Gromkogovoritel.SM_Gromkogovoritel") (< (`self.GetDistanceTo` _a) 450.0)))
      (bind (_seredina _razmer) (`self.GetActorBounds` _a false false))
      (set `self.Tochka_golosa` _seredina)
      (set `self.Nashyol` true)))
  (`self.Vzglyad`))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Sek` (+ (`self.Sek`) DeltaSeconds))
  (set `self.Vsego` (+ (`self.Vsego`) DeltaSeconds))
  ; Клавишу инвентаря слушает BP_Inventar в своём тике. Пока сцена не кончилась и экран не посветлел, он стоит: окно не откроется, какую бы клавишу игрок ни выбрал
  (bind _inv (`GameplayStatics.GetActorOfClass` {kl('/Game/NashaIgra/Resursy/Inventar/BP_Inventar')}))
  (if (`KismetSystemLibrary.IsValid` _inv) (`self.SetActorTickEnabled` _inv (== (`self.Shag`) 6)))
  (if (< (`self.Shag`) 4)
    (`self.Ostanovit`)
    (`self.SetActorHiddenInGame` {G} true)
    (`self.DisableInput` {G} {PC})
    (if (!= (`Controller.GetViewTarget` {PC}) self) (`PlayerController.SetViewTargetWithBlend` :self {PC} :NewViewTarget self))
    (`self.Vzglyad`))
  (if (not (`KismetSystemLibrary.IsValid` (`self.Kachka`)))
    ; Качка уже запущена в BP_More, здесь она начинается заново с силой 0. Идёт она в такт с морем, поэтому её не останавливаем
    (set `self.Kachka` (`PlayerCameraManager.StartCameraShake` :self {CM} :ShakeClass "/Game/NashaIgra/Korabl/More/BP_Kachka.BP_Kachka_C" :Scale 0.0)))
  (if (== (`self.Shag`) 0)
    (if (> (`self.Sek`) (`self.Temno_s`))
      (`self.Sleduyushchiy` 1)
      {ZATEM('1.0', '0.0', '1.2')}
      (`{RZ}.Nachat` (`self.Razgovory`) "Foto" null))
    (elif (or (== (`self.Shag`) 1) (== (`self.Shag`) 2))
      (if (== (`self.Shag`) 2)
        (set `self.Povorot` (`KismetMathLibrary.FClamp` (/ (- (`self.Sek`) (`self.Do_povorota_s`)) (`self.Povorot_s`)) 0.0 1.0)))
      (bind (_nad _imya _tekst _golos _dalshe) (break `/Game/NashaIgra/Razgovory/S_Fraza` {rz('Fraza')}))
      (if (not {rz('Idet')})
        ; Фразы в таблице нет: сцена не зависает, а сразу кончается
        (`self.Sleduyushchiy` 3)
        {ZATEM('0.0', '1.0', '(`self.Zatemnenie_s`)')}
        (elif {rz('Fraza_proshla')}
          (if (== _dalshe "None")
            (`self.Sleduyushchiy` 3)
            {ZATEM('0.0', '1.0', '(`self.Zatemnenie_s`)')}
            (else
              (`{RZ}.Dalee` (`self.Razgovory`))
              (if (== (`self.Shag`) 1) (`self.Sleduyushchiy` 2))))))
      (elif (== (`self.Shag`) 3)
        (bind _vid {rz('Vidzhet')})
        (`Widget.SetRenderOpacity` _vid (`KismetMathLibrary.FClamp` (- 1.0 (/ (`self.Sek`) (`self.Zatemnenie_s`))) 0.0 1.0))
        (if (> (`self.Sek`) (+ (`self.Zatemnenie_s`) 0.1))
          (`self.Sleduyushchiy` 4)
          (if {rz('Idet')} (`{RZ}.Zakonchit` (`self.Razgovory`)))
          (set `{RZ}.Stsena_vedet` (`self.Razgovory`) false)
          (`self.Vernut_igru`))
        (elif (== (`self.Shag`) 4)
          ; Ещё темно: за это время стены и потолок каюты снова становятся прозрачными
          (if (> (`self.Sek`) 0.9)
            (`Widget.SetRenderOpacity` {rz('Vidzhet')} 1.0)
            (`self.Sleduyushchiy` 5)
            {ZATEM('1.0', '0.0', '0.7')})
          (elif (== (`self.Shag`) 5)
            (if (> (`self.Sek`) 0.9)
              (`PlayerCameraManager.StopCameraFade` {CM})
              (`self.Sleduyushchiy` 6))
            (elif (> (`self.Sek`) (`self.Podskazka_s`))
              (if (`KismetSystemLibrary.IsValid` (`self.Menyu`)) (`Widget.SetVisibility` (`/Game/NashaIgra/Nastroyki/WBP_Nastroyki.Podskazka` (`self.Menyu`)) "Collapsed"))
              (`self.K2_DestroyActor`))))))))
"""
if 'Vernut_igru' not in chitat(P, 'EventGraph'): zapisat(P, DSL[:DSL.index('(event `self.ReceiveBeginPlay`')])     # сначала события, которые зовут остальные
zapisat(P, DSL); B.compile_blueprint(b)
unreal.get_default_object(gen(R)).set_editor_property('SdvigGromkogovoritelya', V(86, 50, 150))     # текст у громкоговорителя на стене, место самой модели задаёт gromkogovoritel.py
EAL.save_asset(P); EAL.save_asset(R); print('STSENA GOTOVA' if not bad else bad)
