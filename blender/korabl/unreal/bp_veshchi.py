# Собирает BP_Kholodilnik (повар открывает дверцу, изнутри падает свет), BP_Vyklyuchatel (E гасит и зажигает свет в комнате) и BP_Sutki (часы, луна и солнце).
import unreal, os
KU = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'unreal'))
exec(open(os.path.join(KU, 'bp_obshchee.py'), encoding='utf8').read())
KO, MOD, ZV = '/Game/NashaIgra/Korabl/', '/Game/NashaIgra/Korabl/Modeli/SM_', '/Game/NashaIgra/Zvuki/S_'; V, Rot = unreal.Vector, unreal.Rotator
SV = KO+'BP_Svet_korablya'; EK = '/Game/NashaIgra/Personazh/Ekipazh/BP_Ekipazh_vid'
def zvuk(n, g): return f'(`GameplayStatics.PlaySound2D` "{ZV}{n}.S_{n}" {g} 1.0 0.0)'
P = KO+'BP_Kholodilnik'; b = bpnew(P, unreal.Actor)
for c, n in ((unreal.StaticMeshComponent, 'Korpus'), (unreal.StaticMeshComponent, 'Dver'), (unreal.PointLightComponent, 'Svet_vnutri'), (unreal.SpotLightComponent, 'Svet_naruzhu')): chast(b, c, n)
for a in (('Povar', 'Actor Object Reference', 'Повар, он открывает дверцу'), ('Otkryt', 'b', 'Дверца открывается или открыта'), ('Otkryto', 'r', 'Насколько открыта: 0 закрыта, 1 открыта'), ('M_lampa', 'MaterialInstanceDynamic Object Reference', 'Лампочка внутри')): var(b, *a)
for a in (('Sila_vnutri', 'r', 'Свет внутри, канделы'), ('Sila_naruzhu', 'r', 'Свет, который падает на пол и повара, канделы')): var(b, *a, True)
B.compile_blueprint(b); d = unreal.get_default_object(gen(P)); d.set_editor_property('Sila_vnutri', 3.0); d.set_editor_property('Sila_naruzhu', 60.0)
k = shablon(b, 'Korpus'); k.set_editor_property('static_mesh', unreal.load_asset(MOD+'Kholodilnik')); k.set_collision_profile_name('BlockAll')
k = shablon(b, 'Dver'); k.set_editor_property('static_mesh', unreal.load_asset(MOD+'Kholodilnik_dver')); k.set_editor_property('relative_location', V(37.5, 35.5, 0)); k.set_editor_property('relative_scale3d', V(-1, 1, 1)); k.set_collision_profile_name('NoCollision'); k.set_editor_property('can_ever_affect_navigation', False)
for n, x in (('Svet_vnutri', dict(relative_location=V(0, 6, 106), attenuation_radius=130, source_radius=6)), ('Svet_naruzhu', dict(relative_location=V(0, -18, 98), relative_rotation=Rot(0, -22, 90), attenuation_radius=330, inner_cone_angle=26, outer_cone_angle=48))):
    k = shablon(b, n); [k.set_editor_property(q, w) for q, w in dict(x, intensity_units=unreal.LightUnits.CANDELAS, intensity=0, use_temperature=True, temperature=6600, cast_shadows=n == 'Svet_naruzhu', mobility=unreal.ComponentMobility.MOVABLE, visible=False).items()]
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (set `self.M_lampa` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Korpus`) (`PrimitiveComponent.GetMaterialIndex` (`self.Korpus`) "Lampa_kholodilnika") null "None")))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (not (`KismetSystemLibrary.IsValid` (`self.Povar`))) (set `self.Povar` (`GameplayStatics.GetActorOfClass` "{EK[:-14]}Povar/BP_Povar_vid.BP_Povar_vid_C")))
  (bind (_p _ok) (cast `{EK}` (`self.Povar`) :!pure true))
  (if _ok
    (bind _d (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` :self _p) (+ (`Actor.K2_GetActorLocation` :self self) (* (`Actor.GetActorRightVector` :self self) 60.0))))
    (bind _delo (`{EK}.Delo` _p))
    ; Открывает, когда подошёл за продуктами. Закрывает, когда отошёл
    (bind _nado (`KismetMathLibrary.BooleanOR` (`KismetMathLibrary.BooleanAND` (< _d 85.0) (== _delo "Dostayot")) (`KismetMathLibrary.BooleanAND` (`self.Otkryt`) (< _d 100.0))))
    (if (!= _nado (`self.Otkryt`))
      (set `self.Otkryt` _nado)
      (bind _gr (* 0.5 (`KismetMathLibrary.FClamp` (- 1.0 (/ (`Actor.GetDistanceTo` :self self :OtherActor (`GameplayStatics.GetPlayerPawn` 0)) 1100.0)) 0.0 1.0)))
      (if _nado {zvuk('Kholodilnik_otkryt', '_gr')} (else {zvuk('Kholodilnik_zakryt', '_gr')}))))
  (bind _cel (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.Otkryt`)))
  (if (!= _cel (`self.Otkryto`))
    (set `self.Otkryto` (`KismetMathLibrary.FInterpTo_Constant` (`self.Otkryto`) _cel DeltaSeconds 1.2))
    (bind _o (* (* (`self.Otkryto`) (`self.Otkryto`)) (- 3.0 (* 2.0 (`self.Otkryto`)))))
    (`SceneComponent.K2_SetRelativeRotation` (`self.Dver`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (* -88.0 _o)) false false)
    (`SceneComponent.SetVisibility` (`self.Svet_vnutri`) (> _o 0.01) false)
    (`SceneComponent.SetVisibility` (`self.Svet_naruzhu`) (> _o 0.01) false)
    (`LightComponent.SetIntensity` (`self.Svet_vnutri`) (* (`self.Sila_vnutri`) (`KismetMathLibrary.FMin` 1.0 (* 4.0 _o))))
    (`LightComponent.SetIntensity` (`self.Svet_naruzhu`) (* (`self.Sila_naruzhu`) _o))
    (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.M_lampa`) "Yarkost" (* 14.0 (`KismetMathLibrary.FMin` 1.0 (* 4.0 _o))))))
""")
# выключатель сделан из BP_Proverka_Predmet: у него уже есть BPI_Vzaimodeystvie, поэтому герой видит подсказку и жмёт E
P = KO+'BP_Vyklyuchatel'
if not EAL.does_asset_exist(P): EAL.duplicate_asset('/Game/NashaIgra/Personazh/BP_Proverka_Predmet', P)
b = unreal.load_asset(P); chast(b, unreal.BoxComponent, 'Zona'); var(b, 'Vklyucheno', 'b', 'Свет в комнате горит'); var(b, 'Lampy', 'Array of Actor Object Reference', 'Лампы и окна этой комнаты', True); B.compile_blueprint(b)
unreal.get_default_object(gen(P)).set_editor_property('Vklyucheno', True)
k = shablon(b, 'Kubik'); k.set_editor_property('static_mesh', unreal.load_asset(MOD+'Vyklyuchatel')); k.set_editor_property('override_materials', []); k.set_editor_property('relative_location', V(0, 0, 0)); k.set_editor_property('relative_scale3d', V(1, 1, 1)); k.set_collision_profile_name('NoCollision'); k.set_editor_property('can_ever_affect_navigation', False)
k = shablon(b, 'Zona'); k.set_editor_property('box_extent', V(16, 12, 20)); k.set_editor_property('relative_location', V(0, 12, 105)); k.set_collision_profile_name('OverlapAllDynamic'); k.set_editor_property('can_ever_affect_navigation', False)
zapisat(P, """(fn `TekstPodskazki`
  (params (Igrok :type "Actor Object Reference"))
  (returns (Tekst :type Text))
  (if (`self.Vklyucheno`) (return "Выключить свет") (else (return "Включить свет"))))""", 'TekstPodskazki')
zapisat(P, """(fn `VremyaUderzhaniya`
  (params (Igrok :type "Actor Object Reference"))
  (returns (Sekundy :type "Float (double-precision)"))
  (return 0.1))""", 'VremyaUderzhaniya')
zapisat(P, f"""(event `self.Ispolzovat`
  (params (Igrok :type "Actor Object Reference"))
  (set `self.Vklyucheno` (not (`self.Vklyucheno`)))
  {zvuk('Shchelchok', '0.45')}
  (bind (_s _ok) (cast `{SV}` (`GameplayStatics.GetActorOfClass` "{SV}.BP_Svet_korablya_C") :!pure true))
  (if _ok
    (for _l (`self.Lampy`)
      (if (`self.Vklyucheno`)
        (`KismetArrayLibrary.Array_RemoveItem` (`{SV}.Vyklyucheny` _s) _l)
        (else (`KismetArrayLibrary.Array_AddUnique` (`{SV}.Vyklyucheny` _s) _l))))))
""")
# Луна и солнце светят с одной стороны, под тем же углом падает свет из окон (NAKLON в komnaty.py, поворот DirectionalLight в svet.py)
# часы: маленькая надпись слева вверху, луна ночью и тусклое солнце днём
W = KO+'WBP_Chasy'
if not EAL.does_asset_exist(W): w = EAL.duplicate_asset(KO+'WBP_Grafika', W); B.compile_blueprint(w); EAL.save_asset(W)
P = KO+'BP_Sutki'; b = bpnew(P, unreal.Actor)
for a in (('Solntse', 'DirectionalLightComponent Object Reference', 'Главный свет неба: ночью это луна'), ('Svet', 'Actor Object Reference', 'BP_Svet_korablya уровня'), ('Okno', 'UserWidget Object Reference', 'Часы на экране'), ('Den', 'r', '0 ночь, 1 день'), ('Minuta', 'Integer', 'Какая минута уже показана')): var(b, *a)
for a in (('Chas', 'r', 'Который час: 6.5 это 6:30. С этого времени начинается игра'), ('Sek_v_chase', 'r', 'Сколько настоящих секунд длится один час игры'), ('Sila_luny', 'r', 'Сила луны на палубе. Луна светит еле-еле'), ('Okna_luna', 'r', 'Свет луны из окна, канделы'), ('Sila_solntsa', 'r', 'Сила солнца днём. Небо в пыли, поэтому солнце тусклое'), ('Nebo_dnyom', 'r', 'Множитель рассеянного света неба днём'), ('Nebo_nochyu', 'r', 'Множитель рассеянного света неба ночью: чтобы героя было видно')): var(b, *a, True)
B.compile_blueprint(b); d = unreal.get_default_object(gen(P)); [d.set_editor_property(k, v) for k, v in dict(Chas=6.5, Sek_v_chase=90.0, Sila_luny=.75, Okna_luna=9.0, Sila_solntsa=7.0, Nebo_dnyom=1.5, Nebo_nochyu=3.0, Minuta=-1).items()]
SM = lambda a, c: f'(`KismetMathLibrary.MapRangeClamped` (`self.Chas`) {a} {c} 0.0 1.0)'
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (for _a (`GameplayStatics.GetAllActorsOfClass` "/Script/Engine.DirectionalLight")
    (bind _c (cast `DirectionalLightComponent` (`Actor.GetComponentByClass` :self _a :ComponentClass "/Script/Engine.DirectionalLightComponent")))
    (if (> (`LightComponentBase.Intensity` _c) 0.1) (set `self.Solntse` _c)))
  (set `self.Svet` (`GameplayStatics.GetActorOfClass` "{SV}.BP_Svet_korablya_C"))
  (set `self.Okno` (`|CreateWidget` "{W}.WBP_Chasy_C" (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` (`self.Okno`) 5)
  (`Widget.SetVisibility` (`self.Okno`) "HitTestInvisible")
  (`UserWidget.SetPositionInViewport` (`self.Okno`) (28.0 22.0) false))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (set `self.Chas` (+ (`self.Chas`) (/ DeltaSeconds (`KismetMathLibrary.FMax` (`self.Sek_v_chase`) 0.1))))
  (if (>= (`self.Chas`) 24.0) (set `self.Chas` (- (`self.Chas`) 24.0)))
  ; Солнце встаёт с 8:00 до 9:30 и садится с 16:00 до 17:30. Между луной и солнцем короткие сумерки
  (set `self.Den` (* {SM('8.0', '9.5')} (- 1.0 {SM('16.0', '17.5')})))
  (bind _luna (`KismetMathLibrary.FMax` (- 1.0 {SM('7.0', '8.0')}) {SM('17.5', '18.5')}))
  (bind _dnyom (> (`self.Den`) 0.0))
  (bind _vys (`KismetMathLibrary.Sin` (* 3.14159 (`KismetMathLibrary.MapRangeClamped` (`self.Chas`) 8.0 17.5 0.0 1.0))))
  (`LightComponent.SetIntensity` (`self.Solntse`) (* 0.9 (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Lerp` (* 0.15 (`self.Sila_luny`)) (`self.Sila_solntsa`) (`self.Den`)) (* (`self.Sila_luny`) (`KismetMathLibrary.FMax` _luna 0.15)) _dnyom)))
  (`LightComponent.SetTemperature` (`self.Solntse`) (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Lerp` 3300.0 5300.0 _vys) 7500.0 _dnyom))
  (bind (_s _ok) (cast `{SV}` (`self.Svet`) :!pure true))
  (if _ok
    (set `{SV}.Nebo_mnozh` _s (`KismetMathLibrary.Lerp` (`self.Nebo_nochyu`) (`self.Nebo_dnyom`) (`self.Den`)))
    (set `{SV}.Okna_sila` _s (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Lerp` 2.0 260.0 (`self.Den`)) (* (`self.Okna_luna`) (`KismetMathLibrary.FMax` _luna 0.25)) _dnyom))
    (set `{SV}.Okna_temp` _s (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.Lerp` 3300.0 5300.0 _vys) 7500.0 _dnyom)))
  (`KismetMaterialLibrary.SetVectorParameterValue` "{KO}Materialy/MPC_Sutki.MPC_Sutki" "Tsvet_okna" (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` (+ 0.08 (* 2.8 (`self.Den`))) (+ 0.06 (* 2.4 (`self.Den`))) (+ 0.04 (* 1.8 (`self.Den`))) 1.0) (`KismetMathLibrary.MakeColor` (* 0.24 (`KismetMathLibrary.FMax` _luna 0.3)) (* 0.29 (`KismetMathLibrary.FMax` _luna 0.3)) (* 0.35 (`KismetMathLibrary.FMax` _luna 0.3)) 1.0) _dnyom))
  ; Герой и ближайший к нему человек загораживают столб света из окна
  (bind _gp (`Actor.K2_GetActorLocation` :self (`GameplayStatics.GetPlayerPawn` 0)))
  (`KismetMaterialLibrary.SetVectorParameterValue` "{KO}Materialy/MPC_Sutki.MPC_Sutki" "Geroy" (`KismetMathLibrary.Conv_VectorToLinearColor` _gp))
  (bind (_dist _bl) (`GameplayStatics.FindNearestActor` _gp (`GameplayStatics.GetAllActorsOfClass` "/Game/NashaIgra/Razgovory/BP_ChlenEkipazha.BP_ChlenEkipazha_C")))
  (if (`KismetSystemLibrary.IsValid` _bl)
    (`KismetMaterialLibrary.SetVectorParameterValue` "{KO}Materialy/MPC_Sutki.MPC_Sutki" "Ryadom" (`KismetMathLibrary.Conv_VectorToLinearColor` (+ (`Actor.K2_GetActorLocation` :self _bl) (`KismetMathLibrary.MakeVector` 0.0 0.0 80.0)))))
  (bind _min (`KismetMathLibrary.FFloor` (* 60.0 (`self.Chas`))))
  (if (!= _min (`self.Minuta`))
    (set `self.Minuta` _min)
    (bind (_w _wok) (cast `{W}` (`self.Okno`) :!pure true))
    (if _wok
      (`TextBlock.SetText` (`{W}.Zagolovok` _w) (`|FormatText` "{{H}}:{{M}}" (`KismetTextLibrary.Conv_IntToText` (`KismetMathLibrary.Divide_IntInt` _min 60) false false 2 324) (`KismetTextLibrary.Conv_IntToText` (`KismetMathLibrary.Percent_IntInt` _min 60) false false 2 324)))
      (`TextBlock.SetText` (`{W}.Nadpis` _w) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "День" "Ночь" (> (`self.Den`) 0.3)))))))
""")
# флаг Украины на мачте: полотнище качает ветер (M_Flag), ночью на него светит маленький прожектор
P = KO+'BP_Flag'; b = bpnew(P, unreal.Actor)
for c, n in ((unreal.StaticMeshComponent, 'Machta'), (unreal.StaticMeshComponent, 'Flag'), (unreal.StaticMeshComponent, 'Prozhektor'), (unreal.SpotLightComponent, 'Svet')): chast(b, c, n)
for a in (('Sutki', 'Actor Object Reference', 'BP_Sutki уровня, по нему видно, ночь или день'), ('M_lampa', 'MaterialInstanceDynamic Object Reference', 'Стекло прожектора'), ('Gorit', 'r', '0 погашен, 1 горит')): var(b, *a)
var(b, 'Sila', 'r', 'Сила прожектора ночью, канделы', True); B.compile_blueprint(b); unreal.get_default_object(gen(P)).set_editor_property('Sila', 170.0)
for n, mesh, p, r, tv in (('Machta', 'Flagshtok', V(0, 0, 0), 0, 1), ('Flag', 'Flag_ukrainy', V(5, 0, 264), 0, 0), ('Prozhektor', 'Prozhektor', V(105, 250, 0), 180, 0)):
    k = shablon(b, n); [k.set_editor_property(q, w) for q, w in dict(static_mesh=unreal.load_asset(MOD+mesh), relative_location=p, relative_rotation=Rot(0, 0, r), can_ever_affect_navigation=bool(tv)).items()]; k.set_collision_profile_name('BlockAll' if tv else 'NoCollision')
k = shablon(b, 'Svet'); [k.set_editor_property(q, w) for q, w in dict(relative_location=V(105, 236, 46), relative_rotation=Rot(0, 50, -90), intensity_units=unreal.LightUnits.CANDELAS, intensity=0, use_temperature=True, temperature=4300, attenuation_radius=700, inner_cone_angle=13, outer_cone_angle=24, source_radius=8, cast_shadows=True, volumetric_scattering_intensity=1.5, mobility=unreal.ComponentMobility.MOVABLE).items()]
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (set `self.Sutki` (`GameplayStatics.GetActorOfClass` "{KO}BP_Sutki.BP_Sutki_C"))
  (set `self.M_lampa` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Prozhektor`) (`PrimitiveComponent.GetMaterialIndex` (`self.Prozhektor`) "Lampa_prozhektora") null "None")))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind (_s _ok) (cast `{KO}BP_Sutki` (`self.Sutki`) :!pure true))
  (if _ok
    (set `self.Gorit` (`KismetMathLibrary.FInterpTo` (`self.Gorit`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (< (`{KO}BP_Sutki.Den` _s) 0.35)) DeltaSeconds 2.0))
    (`LightComponent.SetIntensity` (`self.Svet`) (* (`self.Sila`) (`self.Gorit`)))
    (`SceneComponent.SetVisibility` (`self.Svet`) (> (`self.Gorit`) 0.01) false)
    (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.M_lampa`) "Yarkost" (* 18.0 (`self.Gorit`)))))
""")
