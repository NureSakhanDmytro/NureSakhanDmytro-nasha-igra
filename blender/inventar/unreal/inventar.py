# Собирает инвентарь: BPC_Inventar на герое, окно WBP_Inventar с BP_Inventar, тарелку пирожков BP_Pirozhki и то, как герой ест стоя.
# Порядок: resursy.py (один раз), klavishi.py, этот скрипт, nastroyki.py. Можно запускать сколько угодно раз
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender'))
exec(open(os.path.join(KOR, 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
V = '/Game/NashaIgra/'; R = V+'Resursy/'; I = R+'Inventar/'; UM = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem); u = unreal
GER, INV, VYZ, KRK, VOL, KV, TAB = V+'Personazh/BP_Personazh', R+'BPC_Inventar', V+'Vyzhivanie/BPC_Vyzhivanie', V+'Vyzhivanie/BP_Kurtka_na_kryuchke', V+'Vyzhivanie/BP_Volna', V+'Nastroyki/Klavishi', V+'Obshchee/DT_Vyzhivanie'
RAZ, GOL, OBD = V+'Razgovory/BP_Razgovory', V+'Vyzhivanie/Golod/BP_Golod_korablya', V+'Vyzhivanie/Golod/BP_Obed'
for f, t in (('Obshchee/DT_Vyzhivanie', 'vyzhivanie'), ('Razgovory/DT_Dialogi', 'dialogi')):
    print(t, u.DataTableFunctionLibrary.fill_data_table_from_csv_file(u.load_asset(V+f), os.path.join(KOR, '..', 'dannye', t+'.csv'))); EAL.save_asset(V+f)
def est_graf(p, f):
    if f not in [str(x) for x in B.list_graph_names(u.load_asset(p))]: B.add_function_graph(u.load_asset(p), f)
def pravka(put, *zameny):
    "Меняет куски текста в готовом Blueprint. Если новый кусок уже есть, ничего не трогает"
    t = lambda n, **a: u.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', n, json.dumps(dict(assetPath=ob(put), **a)))
    v = json.loads(str(t('Read').get_editor_property('value'))); v = v.get('returnValue', v); s = v['dsl']
    nado = [(a, b) for a, b, znak in zameny if znak not in s]; net = [a[:90] for a, b in nado if a not in s]
    if net: return print('NE NASHYOL', put, net)
    if not nado: return print('uzhe', put)
    e = str(t('Edit', revision=v['revision'], edits=[dict(oldString=a, newString=b) for a, b in nado]).get_editor_property('error') or '')
    print('OSHIBKA '+e[:1500] if e else 'GOTOV', put, len(nado)); B.compile_blueprint(u.load_asset(put)); EAL.save_asset(put)

YARKOST, SVET_GEROYA = 1.3, 60.0  # портрет героя: общая яркость и сила его лампы

# --- что несёт герой ---
var(u.load_asset(INV), 'Predmety', 'Map of Name to Integer', 'Что герой несёт с собой и сколько. Куртки здесь нет, о ней знает BP_Kurtka_na_kryuchke'); B.compile_blueprint(u.load_asset(INV))
zapisat(INV, """(fn `Skolko` (params (Predmet :type Name)) (returns (Kolichestvo :type Integer))
  (bind (_n _est) (`BlueprintMapLibrary.Map_Find` (`self.Predmety`) Predmet))
  (if _est (return _n) (else (return 0))))""", 'Skolko')
zapisat(INV, """(fn `Dobavit` (params (Predmet :type Name) (Kolichestvo :type Integer))
  (bind _bylo (`self.Skolko` Predmet))
  (`BlueprintMapLibrary.Map_Add` (`self.Predmety`) Predmet (+ _bylo Kolichestvo))
  (`self.Izmenilsya`))""", 'Dobavit')
zapisat(INV, """(fn `Potratit` (params (Predmet :type Name) (Kolichestvo :type Integer)) (returns (Khvatilo :type Boolean))
  ; Не хватает: ничего не тратит и отвечает «нет»
  (bind _bylo (`self.Skolko` Predmet))
  (if (>= _bylo Kolichestvo)
    (`BlueprintMapLibrary.Map_Add` (`self.Predmety`) Predmet (- _bylo Kolichestvo))
    (`self.Izmenilsya`)
    (return true)
    (else (return false))))""", 'Potratit')

# --- герой: куртка одной функцией для клавиши и для окна, пирожок стоя ---
for f in ('SmenitKurtku', 'Kushat'): est_graf(GER, f)
zapisat(GER, """(fn `SmenitKurtku`
  ; Снять или надеть куртку: клавиша P и кнопка в инвентаре. Можно ли это сейчас, решает BP_Kurtka_na_kryuchke
  ; В прыжке руки заняты равновесием. Повторный вызов на полпути ведёт молнию обратно
  (if (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))
    (set `self.Kurtka_rasstegnuta` (not (`self.Kurtka_rasstegnuta`)))
    (set `self.Podskazka_sek` 4.0)
    (`self.PodskazkaKurtki`)))""", 'SmenitKurtku')
zapisat(GER, f"""(fn `Kushat`
  ; Герой стоя ест пирожок из инвентаря, 3,6 секунды. Пошёл или взялся за другое: пирожок остаётся. Доел: его убирает и прибавляет сытость ZhestGeroya
  (bind _est (`{INV}.Skolko` (`self.Inventar`) "Pirozhok"))
  (if (and (and (> _est 0) (== (`self.Zhest`) "")) (and (not (`self.Ruki_zanyaty`)) (`NavMovementComponent.IsMovingOnGround` (`self.CharacterMovement`))))
    (`MovementComponent.StopMovementImmediately` (`self.CharacterMovement`))
    (set `self.Zhest` "Kushaet")
    (set `self.Zhest_sek` 3.6)
    (`StaticMeshComponent.SetStaticMesh` (`self.V_ruke`) "{ob(I+'SM_Pirozhok')}")
    (`SceneComponent.K2_AttachToComponent` (`self.V_ruke`) (`self.Mesh`) "hand_r" "KeepRelative" "KeepRelative" "KeepWorld" false)
    (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.V_ruke`) (`KismetMathLibrary.MakeVector` 4.3 -8.5 0.0) (`KismetMathLibrary.MakeRotFromXZ` (`KismetMathLibrary.MakeVector` 0.0 -0.3401 -0.9404) (`KismetMathLibrary.MakeVector` -1.0 0.0 0.0)) false false)
    (`AnimInstance.PlaySlotAnimationAsDynamicMontage` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) "{V}Personazh/Geroy/Dvizheniya/A_Kushaet.A_Kushaet" "DefaultSlot" 0.25 0.3 1.0 1 -1.0 0.0)))""", 'Kushat')
pravka(GER,
  ("""    ; В прыжке руки заняты равновесием. Повторное нажатие на полпути ведёт молнию обратно
    (if (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))
      (set `self.Kurtka_rasstegnuta` (not (`self.Kurtka_rasstegnuta`)))
      (set `self.Podskazka_sek` 4.0)
      (`self.PodskazkaKurtki`))))""", "    (`self.SmenitKurtku`)))", "    (`self.SmenitKurtku`)))"),
  ("""SM_Klyuch.SM_Klyuch")
""", """SM_Klyuch.SM_Klyuch")
      (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.V_ruke`) (`KismetMathLibrary.MakeVector` 0.0 -8.5 0.0) (`KismetMathLibrary.MakeRotator` -180.0 -36.87 -90.0) false false)
""", "-36.87"),
  ("""    (elif (and (== (`self.Zhest`) "Beret") (<= (`self.Zhest_sek`) 0.0))
      (set `self.Zhest` "None")))""", f"""    (elif (and (== (`self.Zhest`) "Beret") (<= (`self.Zhest_sek`) 0.0))
      (set `self.Zhest` "None")
      (elif (== (`self.Zhest`) "Kushaet")
        ; После первого укуса пирожок надкушен
        (if (< (`self.Zhest_sek`) 2.1)
          (`StaticMeshComponent.SetStaticMesh` (`self.V_ruke`) "{ob(I+'SM_Pirozhok_nadkushen')}"))
        (if (<= (`self.Zhest_sek`) 0.0)
          (set `self.Zhest` "None")
          (bind _khvatilo (`{INV}.Potratit` (`self.Inventar`) "Pirozhok" 1))
          (bind _stroka (`|GetDataTableRow` "{ob(TAB)}" "Pirozhok_sytost"))
          (if _khvatilo
            (`{VYZ}.DobavitSytost` (`self.Vyzhivanie`) (break `{V}Obshchee/S_Chislo` _stroka)))))))""", "SM_Pirozhok_nadkushen"),
  ("(`KismetMathLibrary.SelectFloat` 1.0 0.0 (or (or (== (`self.Zhest`) \"Chinit\")", "(`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.55 0.0 (== (`self.Zhest`) \"Kushaet\")) (or (or (== (`self.Zhest`) \"Chinit\")", "0.55 0.0 (== (`self.Zhest`)"),
  ("""(`SceneComponent.SetVisibility` (`self.V_ruke`) (and (== (`self.Zhest`) "Chinit") (> (`self.Khvat`) 0.6)) false)""",
   """(`SceneComponent.SetVisibility` (`self.V_ruke`) (or (and (== (`self.Zhest`) "Chinit") (> (`self.Khvat`) 0.6)) (and (== (`self.Zhest`) "Kushaet") (and (< (`self.Zhest_sek`) 3.05) (> (`self.Zhest_sek`) 0.85)))) false)""", "3.05"))

pravka(GER, ("пропадает вместе с капюшоном. Инвентаря пока нет", "пропадает вместе с капюшоном. Она лежит в инвентаре", "Она лежит в инвентаре"))
pravka(KRK, ("она лежит в инвентаре, которого пока не видно. Надевает её игрок клавишей P,", "она лежит в инвентаре. Надевает её игрок клавишей P или кнопкой в инвентаре,", "или кнопкой в инвентаре"))

# --- тарелка пирожков у повара. Сделана из BP_Proverka_Predmet: у него уже есть BPI_Vzaimodeystvie ---
P = I+'BP_Pirozhki'
if not EAL.does_asset_exist(P): EAL.duplicate_asset(V+'Personazh/BP_Proverka_Predmet', P); EAL.save_asset(P, False)
b = u.load_asset(P); [chast(b, u.StaticMeshComponent, f'Pirozhok_{i}') for i in (1, 2, 3)]; chast(b, u.BoxComponent, 'Zona')
for a in (('Ostalos', 'i', 'Сколько пирожков на тарелке'), ('Beret_sek', 'r', 'Через сколько секунд рука дойдёт до пирожка'), ('Igrok', GER+' Object Reference', 'Кто берёт'), ('Obed_byl', 'b', 'Обед был налит в прошлом кадре'), ('Skazal', 'b', 'Повар уже сказал, что пирожки можно брать')): var(b, *a)
B.compile_blueprint(b)
def setk(n, s, xyz, yaw=0):
    k = shablon(b, n); k.set_editor_property('static_mesh', u.load_asset(I+'SM_'+s)); k.set_editor_property('override_materials', []); k.set_editor_property('relative_location', u.Vector(*xyz)); k.set_editor_property('relative_rotation', u.Rotator(0, 0, yaw)); k.set_editor_property('relative_scale3d', u.Vector(1, 1, 1)); k.set_collision_profile_name('NoCollision'); k.set_editor_property('can_ever_affect_navigation', False)
setk('Kubik', 'Tarelka', (0, 0, 0)); setk('Pirozhok_1', 'Pirozhok', (0, -3.3, 1.1), 4); setk('Pirozhok_2', 'Pirozhok', (0, 3.3, 1.1), -7); setk('Pirozhok_3', 'Pirozhok', (0, 0, 4.0), 74)
k = shablon(b, 'Zona'); k.set_editor_property('box_extent', u.Vector(13, 13, 8)); k.set_editor_property('relative_location', u.Vector(0, 0, 8)); k.set_collision_profile_name('OverlapAllDynamic'); k.set_editor_property('can_ever_affect_navigation', False)
for f in ('Polozhit', 'Pokazat', 'Obed_gotov'): est_graf(P, f)
zapisat(P, """(fn `Pokazat`
"""+'\n'.join(f'  (`SceneComponent.SetVisibility` (`self.Pirozhok_{i}`) (>= (`self.Ostalos`) {i}) false)' for i in (1, 2, 3))+')', 'Pokazat')
zapisat(P, f"""(fn `Polozhit`
  ; Повар кладёт свежие пирожки: в начале игры и каждый раз, когда наливает обед. Больше трёх на тарелку не помещается
  (bind _stroka (`|GetDataTableRow` "{ob(TAB)}" "Pirozhki_na_tarelke"))
  (set `self.Ostalos` (`KismetMathLibrary.Clamp` (`KismetMathLibrary.Round` (break `{V}Obshchee/S_Chislo` _stroka)) 0 3))
  (`self.Pokazat`))""", 'Polozhit')
zapisat(P, """(fn `Obed_gotov` (params (Nalit :type Boolean))
  ; Каждый кадр зовёт BP_Golod_korablya. Миску только что налили: на тарелке снова полно пирожков
  (if (and Nalit (not (`self.Obed_byl`))) (`self.Polozhit`))
  (set `self.Obed_byl` Nalit))""", 'Obed_gotov')
zapisat(P, """(fn `TekstPodskazki` (params (Igrok :type "Actor Object Reference")) (returns (Tekst :type Text))
  (if (and (> (`self.Ostalos`) 0) (<= (`self.Beret_sek`) 0.0)) (return "Взять пирожок с собой") (else (return ""))))""", 'TekstPodskazki')
zapisat(P, """(fn `VremyaUderzhaniya` (params (Igrok :type "Actor Object Reference")) (returns (Sekundy :type "Float (double-precision)"))
  (return 0.0))""", 'VremyaUderzhaniya')
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (`self.Polozhit`))

(event `self.Ispolzovat` (params (Igrok :type "Actor Object Reference"))
  (bind (_g _ok) (cast `{GER}` Igrok :!pure true))
  (if (and _ok (and (> (`self.Ostalos`) 0) (<= (`self.Beret_sek`) 0.0)))
    (if (and (== (`{GER}.Zhest` _g) "") (and (not (`{GER}.Ruki_zanyaty` _g)) (`NavMovementComponent.IsMovingOnGround` (`Character.CharacterMovement` _g))))
      (set `self.Igrok` _g)
      (set `self.Beret_sek` 0.9)
      (`{GER}.Vzyat` _g))))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (and (> (`self.Beret_sek`) 0.0) (`KismetSystemLibrary.IsValid` (`self.Igrok`)))
    ; Герой поворачивается к тарелке. Пирожок пропадает, когда рука дошла или герой пошёл дальше
    (`self.K2_SetActorRotation` (`self.Igrok`) (`KismetMathLibrary.RInterpTo` (`self.K2_GetActorRotation` (`self.Igrok`)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`KismetMathLibrary.FindLookAtRotation` (`self.K2_GetActorLocation` (`self.Igrok`)) (`self.K2_GetActorLocation`)))) DeltaSeconds 10.0) false)
    (set `self.Beret_sek` (`KismetMathLibrary.SelectFloat` 0.0 (- (`self.Beret_sek`) DeltaSeconds) (> (`KismetMathLibrary.VSizeXY` (`self.GetVelocity` (`self.Igrok`))) 30.0)))
    (if (<= (`self.Beret_sek`) 0.0)
      (set `self.Ostalos` (- (`self.Ostalos`) 1))
      (`self.Pokazat`)
      (`{INV}.Dobavit` (`{GER}.Inventar` (`self.Igrok`)) "Pirozhok" 1)
      (if (not (`self.Skazal`))
        (bind (_r _rok) (cast `{RAZ}` (`GameplayStatics.GetActorOfClass` "{ob(RAZ)}_C") :!pure true))
        (if _rok
          (if (not (or (`{RAZ}.Idet` _r) (or (`{RAZ}.Obyavlenie` _r) (`{RAZ}.Kurtka_mokraya` _r))))
            (set `self.Skazal` true)
            (`{RAZ}.Nachat` _r "Povar_pirozhok" null)))))))
""")

# --- голод: BP_Golod_korablya ставит тарелку и просит повара положить свежие. Первый обед обязательный, пирожки его не отменяют ---
var(u.load_asset(GOL), 'Pirozhki', P+' Object Reference', 'Тарелка пирожков на камбузе'); B.compile_blueprint(u.load_asset(GOL))
pravka(GOL, ("""  (set `self.Obed` _returnvalue_3))""", f"""  (set `self.Obed` _returnvalue_3)
  ; Пирожки с собой: тарелка на камбузе, на стойке Stoyka_1 между мойкой и доской
  (bind _tarelka (`|SpawnActorFromClass` "{ob(P)}_C" (`KismetMathLibrary.MakeTransform` (-1232.0 499.0 -249.0) (`KismetMathLibrary.MakeRotator` 0.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))
  (set `self.Pirozhki` _tarelka))""", "BP_Pirozhki_C"),
  ("""    (`self.Zov` DeltaSeconds)
""", f"""    (`self.Zov` DeltaSeconds)
    (if (`KismetSystemLibrary.IsValid` (`self.Pirozhki`))
      (`{P}.Obed_gotov` (`self.Pirozhki`) (`{OBD}.Polno` (`self.Obed`))))
""", "BP_Pirozhki.Obed_gotov"))
pravka(OBD, (f"(select `bool` (< (`{VYZ}.Golod`", f"(select `bool` (or (== (`self.Poel`) 0) (< (`{VYZ}.Golod`", "(or (== (`self.Poel`) 0)"),
  (f"(* 0.9 (`{VYZ}.Golod_max` (`{GER}.Vyzhivanie` _asbp_personazh))))", f"(* 0.9 (`{VYZ}.Golod_max` (`{GER}.Vyzhivanie` _asbp_personazh)))))", "(or (== (`self.Poel`) 0)"))

# --- портрет: камера в BP_Inventar снимает самого героя в RT_Geroy, M_Portret убирает фон ---
if not EAL.does_asset_exist(I+'RT_Geroy'): AT.create_asset('RT_Geroy', I[:-1], u.TextureRenderTarget2D, u.TextureRenderTargetFactoryNew())
t = u.load_asset(I+'RT_Geroy'); [t.set_editor_property(k, v) for k, v in dict(render_target_format=u.TextureRenderTargetFormat.RTF_RGBA16F, size_x=720, size_y=1200, clear_color=u.LinearColor(0, 0, 0, 1)).items()]; EAL.save_asset(I+'RT_Geroy', False)
ME = u.MaterialEditingLibrary; MP = u.MaterialProperty
m = u.load_asset(I+'M_Portret') if EAL.does_asset_exist(I+'M_Portret') else AT.create_asset('M_Portret', I[:-1], u.Material, u.MaterialFactoryNew())
ME.delete_all_material_expressions(m); m.set_editor_property('material_domain', u.MaterialDomain.MD_UI); m.set_editor_property('blend_mode', u.BlendMode.BLEND_TRANSLUCENT)
e = ME.create_material_expression(m, u.MaterialExpressionTextureSample, -700, 0); e.set_editor_property('texture', t); e.set_editor_property('sampler_type', u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
f = ME.create_material_expression(m, u.MaterialExpressionCustom, -350, 0); f.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT3); vh = [u.CustomInput(), u.CustomInput()]; [x.set_editor_property('input_name', y) for x, y in zip(vh, 'CK')]; f.set_editor_property('inputs', vh); f.set_editor_property('code', 'return 1 - exp(-C * K);')  # яркое не выгорает в белое
k = ME.create_material_expression(m, u.MaterialExpressionScalarParameter, -700, 300); k.set_editor_property('parameter_name', 'Yarkost'); k.set_editor_property('default_value', YARKOST)
n = ME.create_material_expression(m, u.MaterialExpressionOneMinus, -350, 250); ME.connect_material_expressions(e, 'RGB', f, 'C'); ME.connect_material_expressions(k, '', f, 'K'); ME.connect_material_expressions(e, 'A', n, '')
ME.connect_material_property(f, '', MP.MP_EMISSIVE_COLOR); ME.connect_material_property(n, '', MP.MP_OPACITY); ME.recompile_material(m); EAL.save_asset(I+'M_Portret', False)

# --- окно ---
W = I+'WBP_Inventar'  # если меняете раскладку, удалите WBP_Inventar и BP_Inventar, после этого скрипта запустите nastroyki.py
if not EAL.does_asset_exist(W): UM.create_widget_blueprint(I[:-1], 'WBP_Inventar', u.UserWidget)
w = u.load_asset(W); HA = u.HorizontalAlignment; VA = u.VerticalAlignment; TR = ob(W)+':WidgetTree.'
def vid(cls, n, kuda=None, peremennaya=False, **slot):
    o = u.find_object(None, TR+n)
    if not o: UM.create_and_add_widget(w, cls, n, kuda); o = u.load_object(None, TR+n)
    UM.toggle_widget_as_variable(w, o, peremennaya)
    for k, v in slot.items(): o.slot.set_editor_property(k, v)
    return o
SHR = u.load_object(None, V+'Obshchee/Zadachi/WBP_Zadacha.WBP_Zadacha:WidgetTree.Nadpis').get_editor_property('font')
def tekst(n, kuda, t, razmer=17, zhirnyy=False, cvet=(1, 1, 1), **kw):
    o = vid(u.TextBlock, n, kuda, **kw); f = SHR.copy(); f.set_editor_property('size', razmer); f.set_editor_property('typeface_font_name', 'Bold' if zhirnyy else 'Regular')
    o.set_editor_property('font', f); o.set_editor_property('text', t); o.set_editor_property('color_and_opacity', u.SlateColor(specified_color=u.LinearColor(*cvet, 1))); return o
def razmer(o, **k): [(o.set_editor_property('override_'+a+'_override', True), o.set_editor_property(a+'_override', x)) for a, x in k.items()]
FILL = u.SlateChildSize(value=1.0, size_rule=u.SlateSizeRule.FILL); SERYY = (.6, .68, .78)
koren = vid(u.Overlay, 'Koren'); koren.set_editor_property('visibility', u.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
# Подсказка про новую вещь: внизу посередине, без заливки, шрифт узкий жирный Roboto с наклоном (решение Димы). Читается за счёт тёмного контура и тени
f = vid(u.Border, 'Fon_podskazki', koren, True, horizontal_alignment=HA.H_ALIGN_CENTER, vertical_alignment=VA.V_ALIGN_BOTTOM, padding=u.Margin(0, 0, 0, 120)); f.set_editor_property('brush_color', u.LinearColor(0, 0, 0, 0)); f.set_editor_property('padding', u.Margin(24, 12, 24, 13)); f.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE); f.set_editor_property('render_opacity', 0.0)
c = tekst('Podskazka', f, '', 30, peremennaya=True); q = u.SlateFontInfo(); k = u.FontOutlineSettings()
[k.set_editor_property(x, y) for x, y in dict(outline_size=2, outline_color=u.LinearColor(.01, .02, .04, .9)).items()]
[q.set_editor_property(x, y) for x, y in dict(font_object=u.load_asset(V+'Obshchee/Shrifty/F_Roboto_uzkiy'), typeface_font_name='Regular', size=30, outline_settings=k).items()]
c.set_editor_property('font', q); c.set_editor_property('shadow_offset', u.Vector2D(0, 3)); c.set_editor_property('shadow_color_and_opacity', u.LinearColor(0, 0, 0, .55))
# Окно почти на весь экран (решение Димы): игра позади размыта и притемнена, лист полупрозрачный, поэтому её видно не до конца
MUTNO, TEMNO, LIST = 3.0, .45, .6
VES = dict(horizontal_alignment=HA.H_ALIGN_FILL, vertical_alignment=VA.V_ALIGN_FILL)
okno = vid(u.Overlay, 'Okno', koren, True, **VES); okno.set_editor_property('visibility', u.SlateVisibility.COLLAPSED)
o = vid(u.BackgroundBlur, 'Razmytie', okno, **VES); o.set_editor_property('blur_strength', MUTNO)
o = vid(u.Border, 'Temnota', okno, **VES); o.set_editor_property('brush_color', u.LinearColor(0, .004, .01, TEMNO))
l = vid(u.Border, 'List', okno, padding=u.Margin(80, 56, 80, 56), **VES); l.set_editor_property('brush_color', u.LinearColor(.012, .02, .032, LIST)); l.set_editor_property('padding', u.Margin(44, 30, 44, 36)); st = vid(u.VerticalBox, 'Stolbik', l)
h = vid(u.HorizontalBox, 'Shapka', st, padding=u.Margin(0, 0, 0, 26))
tekst('Zagolovok', h, 'Инвентарь', 36, True, size=FILL, vertical_alignment=VA.V_ALIGN_CENTER)
tekst('Kak_zakryt', h, '', 18, cvet=SERYY, peremennaya=True, vertical_alignment=VA.V_ALIGN_CENTER)
telo = vid(u.HorizontalBox, 'Telo', st, size=FILL)
# Слева герой на полный рост, такой, какой он сейчас. Справа вещи
b = vid(u.SizeBox, 'Mesto_geroya', telo, padding=u.Margin(0, 0, 40, 0), vertical_alignment=VA.V_ALIGN_FILL); razmer(b, width=490.0)
f = vid(u.Border, 'Fon_geroya', b); f.set_editor_property('brush_color', u.LinearColor(.03, .05, .08, .55)); f.set_editor_property('padding', u.Margin(8, 8, 8, 8)); f.set_editor_property('horizontal_alignment', HA.H_ALIGN_CENTER); f.set_editor_property('vertical_alignment', VA.V_ALIGN_CENTER)
b = vid(u.SizeBox, 'Ramka_geroya', f); razmer(b, width=474.0, height=790.0)
o = vid(u.Image, 'Vid_geroya', b); o.set_brush_from_material(u.load_asset(I+'M_Portret'))
veshchi = vid(u.VerticalBox, 'Veshchi', telo, size=FILL)
tekst('Pusto', veshchi, 'Пока ничего нет', 22, cvet=SERYY, peremennaya=True)
polka = vid(u.HorizontalBox, 'Polka', veshchi)
def ryad(n, imya, knopka):
    "Карточка вещи: картинка, имя, что с ней сейчас и кнопка"
    r = vid(u.SizeBox, 'Ryad_'+n, polka, True, padding=u.Margin(0, 0, 14, 0), vertical_alignment=VA.V_ALIGN_TOP); razmer(r, width=190.0)
    f = vid(u.Border, 'Karta_'+n, r); f.set_editor_property('brush_color', u.LinearColor(.03, .05, .08, .88)); f.set_editor_property('padding', u.Margin(12, 10, 12, 12)); v = vid(u.VerticalBox, 'Vstolb_'+n, f)
    b = vid(u.SizeBox, 'Mesto_'+n, v, horizontal_alignment=HA.H_ALIGN_CENTER); razmer(b, width=92.0, height=92.0); k = vid(u.Image, 'Znak_'+n, b); k.set_brush_from_texture(u.load_asset(I+'T_Znak_'+n))
    tekst('Imya_'+n, v, imya, 17, True, peremennaya=True, padding=u.Margin(0, 6, 0, 1))
    b = vid(u.SizeBox, 'Mesto_pro_'+n, v, padding=u.Margin(0, 0, 0, 8)); razmer(b, height=38.0); tekst('Pro_'+n, b, '', 13, cvet=SERYY, peremennaya=True).set_editor_property('auto_wrap_text', True)
    k = vid(u.Button, 'Knopka_'+n, v, True, horizontal_alignment=HA.H_ALIGN_FILL); k.set_editor_property('is_focusable', False); k.set_editor_property('background_color', u.LinearColor(.16, .24, .34, 1)); tekst('Slovo_'+n, k, knopka, 15, True, peremennaya=True, horizontal_alignment=HA.H_ALIGN_CENTER, padding=u.Margin(8, 3, 8, 4))
ryad('Kurtka', 'Куртка', 'Надеть'); ryad('Pirozhok', 'Пирожок', 'Съесть')
for a in (('Otkryto', 'b', 'Окно открыто. Игра при этом идёт дальше'), ('Geroy', GER+' Object Reference', 'Герой'), ('Kurtka', KRK+' Object Reference', 'Знает, есть ли у героя куртка. Вне корабля пусто'), ('Volna', VOL+' Object Reference', 'Знает, мокрая ли куртка'),
          ('Bylo_kurtka', 'b', 'Была ли куртка у героя в прошлом кадре'), ('Bylo_pirozhkov', 'i', 'Сколько пирожков было в прошлом кадре'), ('Podskazka_sek', 'r', 'Сколько секунд ещё видно подсказку про новую вещь')): var(w, *a)
UM.compile_widget_blueprint(w)
graf = str(u.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(W), scope='EventGraph'))).get_editor_property('value'))
for n in ('Kurtka', 'Pirozhok'):
    if f'Knopka_{n}.OnClicked' not in graf: UM.bind_to_event_property(w, 'OnClicked', 'Knopka_'+n, u.Button)
UM.compile_widget_blueprint(w)
TXT = lambda x: f'(`KismetTextLibrary.Conv_StringToText` {x})'; SKL = lambda *a: a[0] if len(a) == 1 else f'(`KismetStringLibrary.Concat_StrStr` {a[0]} {SKL(*a[1:])})'; VYB = lambda c, a, b: f'(`KismetMathLibrary.SelectString` {a} {b} {c})'
VIDNO = lambda o, c, da='SelfHitTestInvisible': f'(`Widget.SetVisibility` (`self.{o}`) (select `bool` {c} :`true` (enumliteral `ESlateVisibility` "{da}") :`false` (enumliteral `ESlateVisibility` "Collapsed")))'
NOVOE = lambda chto: f"""(`TextBlock.SetText` (`self.Podskazka`) {TXT(SKL(f'"{chto} в инвентаре. Нажмите "', f'(`{KV}.Podpis` "Inventar")', '", чтобы открыть инвентарь"'))})
      (set `self.Podskazka_sek` 8.0)"""
zapisat(W, f"""; Вызывает BP_Inventar один раз в начале игры
(event `Nachat`
  (bind (_k _kok) (cast `{KRK}` (`GameplayStatics.GetActorOfClass` "{ob(KRK)}_C") :!pure true))
  (if _kok (set `self.Kurtka` _k))
  (bind (_v _vok) (cast `{VOL}` (`GameplayStatics.GetActorOfClass` "{ob(VOL)}_C") :!pure true))
  (if _vok (set `self.Volna` _v)))

; Открыть или закрыть. Игра не останавливается, герой может идти
(event `Pereklyuchit`
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (set `self.Otkryto` (not (`self.Otkryto`)))
  {VIDNO('Okno', '(`self.Otkryto`)')}
  (set `PlayerController.bShowMouseCursor` _pc (`self.Otkryto`))
  (if (`self.Otkryto`)
    (set `self.Podskazka_sek` 0.0)
    (`TextBlock.SetText` (`self.Kak_zakryt`) {TXT(SKL('"Закрыть: "', f'(`{KV}.Podpis` "Inventar")'))})
    (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` _pc null "DoNotLock" false false)
    (else (`WidgetBlueprintLibrary.SetInputMode_GameOnly` _pc false))))

; Каждый кадр: что показать и что сейчас можно
(event `Obnovit` (params (Dt :type "Float (double-precision)"))
  (bind (_g _ok) (cast `{GER}` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if _ok
    (set `self.Geroy` _g)
    (bind _pir (`{INV}.Skolko` (`{GER}.Inventar` _g) "Pirozhok"))
    (bind _est_k (and (`KismetSystemLibrary.IsValid` (`self.Kurtka`)) (`{KRK}.U_geroya` (`self.Kurtka`))))
    ; Появилась новая вещь: подсказка внизу говорит, какой клавишей открыть инвентарь (просьба Димы)
    (if (and _est_k (not (`self.Bylo_kurtka`)))
      {NOVOE('Куртка')})
    (if (> _pir (`self.Bylo_pirozhkov`))
      {NOVOE('Пирожок')})
    (set `self.Bylo_kurtka` _est_k)
    (set `self.Bylo_pirozhkov` _pir)
    (set `self.Podskazka_sek` (`KismetMathLibrary.FMax` 0.0 (- (`self.Podskazka_sek`) Dt)))
    (`Widget.SetRenderOpacity` (`self.Fon_podskazki`) (`KismetMathLibrary.FClamp` (`self.Podskazka_sek`) 0.0 1.0))
    (if (`self.Otkryto`)
      {VIDNO('Ryad_Kurtka', '_est_k')}
      {VIDNO('Ryad_Pirozhok', '(> _pir 0)')}
      {VIDNO('Pusto', '(not (or _est_k (> _pir 0)))')}
      (if _est_k
        ; Правила те же, что у клавиши: внутри корабля куртку не надевают, мокрую вешают сушиться
        (bind _mokr (and (`KismetSystemLibrary.IsValid` (`self.Volna`)) (`{VOL}.Geroy_mokryy` (`self.Volna`))))
        (bind _snyata (`{GER}.Kurtka_rasstegnuta` _g))
        (bind _mozhno (`{KRK}.P_mozhno` (`self.Kurtka`)))
        (`TextBlock.SetText` (`self.Slovo_Kurtka`) {TXT(VYB('_snyata', '"Надеть"', '"Снять"'))})
        (`TextBlock.SetText` (`self.Pro_Kurtka`) {TXT(VYB('(and _mokr (not _mozhno))', '"Мокрая, повесьте её сушиться"', VYB('_snyata', VYB('_mozhno', VYB('_mokr', '"Мокрая, лежит с собой"', '"Лежит с собой"'), '"Надеть можно на палубе"'), VYB('_mokr', '"Надета, мокрая"', '"Надета"'))))})
        (`Widget.SetIsEnabled` (`self.Knopka_Kurtka`) (and _mozhno (not (`{GER}.Ruki_zanyaty` _g)))))
      (if (> _pir 0)
        (bind _syt (>= (`{VYZ}.Golod` (`{GER}.Vyzhivanie` _g)) (* 0.9 (`{VYZ}.Golod_max` (`{GER}.Vyzhivanie` _g)))))
        (bind _est (== (`{GER}.Zhest` _g) "Kushaet"))
        (`TextBlock.SetText` (`self.Imya_Pirozhok`) {TXT(VYB('(> _pir 1)', SKL('"Пирожок, "', '(`KismetStringLibrary.Conv_IntToString` _pir)', '" шт."'), '"Пирожок"'))})
        (`TextBlock.SetText` (`self.Pro_Pirozhok`) {TXT(VYB('_est', '"Герой ест"', VYB('_syt', '"Герой пока сыт"', '"Утоляет голод"')))})
        (`Widget.SetIsEnabled` (`self.Knopka_Pirozhok`) (and (not _syt) (and (== (`{GER}.Zhest` _g) "") (not (`{GER}.Ruki_zanyaty` _g)))))))))

(event `self.Knopka_Kurtka.OnClicked`
  (if (`KismetSystemLibrary.IsValid` (`self.Geroy`)) (`{GER}.SmenitKurtku` (`self.Geroy`))))

(event `self.Knopka_Pirozhok.OnClicked`
  (if (`KismetSystemLibrary.IsValid` (`self.Geroy`)) (`{GER}.Kushat` (`self.Geroy`))))
""")

# --- BP_Inventar: создаёт окно и слушает клавишу. Его ставит BP_IgraGameMode, строка в nastroyki.py ---
P = I+'BP_Inventar'; b = bpnew(P, u.Actor); var(b, 'Okno', W+' Object Reference', 'Окно инвентаря WBP_Inventar'); var(b, 'Snimaet', 'b', 'Окно открыто, камера снимает героя')
chast(b, u.SceneCaptureComponent2D, 'Kamera_geroya'); chast(b, u.SpotLightComponent, 'Svet_geroya'); B.compile_blueprint(b); est_graf(P, 'Zakryt'); est_graf(P, 'Portret')
k = shablon(b, 'Kamera_geroya'); [k.set_editor_property(x, y) for x, y in dict(texture_target=u.load_asset(I+'RT_Geroy'), capture_source=u.SceneCaptureSource.SCS_SCENE_COLOR_HDR, primitive_render_mode=u.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True, fov_angle=15.6).items()]
q = k.get_editor_property('post_process_settings'); [q.set_editor_property(x, y) for x, y in dict(override_dynamic_global_illumination_method=True, dynamic_global_illumination_method=u.DynamicGlobalIlluminationMethod.NONE, override_reflection_method=True, reflection_method=u.ReflectionMethod.NONE).items()]; k.set_editor_property('post_process_settings', q); k.set_editor_property('post_process_blend_weight', 1.0)
# Лампа светит только на героя: она на втором канале света, а на нём один герой. Горит, пока окно открыто
k = shablon(b, 'Svet_geroya'); [k.set_editor_property(x, y) for x, y in dict(intensity_units=u.LightUnits.CANDELAS, intensity=SVET_GEROYA, attenuation_radius=900.0, outer_cone_angle=40.0, inner_cone_angle=20.0, cast_shadows=False, visible=False, light_color=u.Color(r=255, g=240, b=222, a=255), lighting_channels=u.LightingChannels(channel0=False, channel1=True, channel2=False)).items()]
zapisat(P, f"""(fn `Zakryt`
  ; Закрыть, если открыто. Зовёт меню настроек, чтобы два окна не спорили за курсор
  (if (`KismetSystemLibrary.IsValid` (`self.Okno`))
    (if (`{W}.Otkryto` (`self.Okno`)) (`{W}.Pereklyuchit` (`self.Okno`)))
    ; Подсказка про новую вещь не должна висеть поверх меню
    (set `{W}.Podskazka_sek` (`self.Okno`) 0.0)
    (`Widget.SetRenderOpacity` (`{W}.Fon_podskazki` (`self.Okno`)) 0.0)))""", 'Zakryt')
zapisat(P, f"""(fn `Portret`
  ; Пока окно открыто, камера стоит перед героем и каждый кадр снимает только его: куртка, еда и дрожь видны сразу
  (bind _h (`GameplayStatics.GetPlayerPawn` 0))
  (bind _vid (and (`{W}.Otkryto` (`self.Okno`)) (`KismetSystemLibrary.IsValid` _h)))
  (if (!= _vid (`self.Snimaet`))
    (set `self.Snimaet` _vid)
    (`SceneComponent.SetVisibility` (`self.Svet_geroya`) _vid false)
    (if _vid
      (`SceneCaptureComponent.ClearShowOnlyComponents` (`self.Kamera_geroya`))
      (`SceneCaptureComponent.ShowOnlyActorComponents` (`self.Kamera_geroya`) _h true)
      (bind _chasti (`Actor.K2_GetComponentsByClass` _h "/Script/Engine.PrimitiveComponent"))
      (for _c _chasti
        (bind (_p _ok) (cast `PrimitiveComponent` _c :!pure true))
        (if _ok (`PrimitiveComponent.SetLightingChannels` _p true true false)))))
  (if _vid
    (bind _dir (`KismetMathLibrary.RotateAngleAxis` (`self.GetActorForwardVector` _h) 20.0 (`KismetMathLibrary.MakeVector` 0.0 0.0 1.0)))
    (bind _centr (+ (`self.K2_GetActorLocation` _h) (`KismetMathLibrary.MakeVector` 0.0 0.0 -6.0)))
    (bind _kam (+ _centr (`KismetMathLibrary.Multiply_VectorFloat` _dir 430.0)))
    (bind _pov (`KismetMathLibrary.FindLookAtRotation` _kam _centr))
    (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Kamera_geroya`) _kam _pov false false)
    (`SceneComponent.K2_SetWorldLocationAndRotation` (`self.Svet_geroya`) (+ _kam (`KismetMathLibrary.MakeVector` 0.0 0.0 120.0)) (`KismetMathLibrary.FindLookAtRotation` (+ _kam (`KismetMathLibrary.MakeVector` 0.0 0.0 120.0)) _centr) false false)
    (`SceneCaptureComponent2D.CaptureScene` (`self.Kamera_geroya`))))""", 'Portret')
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (bind _w (`|CreateWidget` "{ob(W)}_C" (`GameplayStatics.GetPlayerController` 0)))
  (set `self.Okno` _w)
  (`UserWidget.AddToViewport` _w 60)
  (`{W}.Nachat` _w))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (`KismetSystemLibrary.IsValid` (`self.Okno`))
    (if (`PlayerController.WasInputKeyJustPressed` (`GameplayStatics.GetPlayerController` 0) (`{KV}.Klavisha` "Inventar"))
      (`{W}.Pereklyuchit` (`self.Okno`)))
    (`{W}.Obnovit` (`self.Okno`) DeltaSeconds)
    (`self.Portret`)))
""")
print('gotovo', bad)
