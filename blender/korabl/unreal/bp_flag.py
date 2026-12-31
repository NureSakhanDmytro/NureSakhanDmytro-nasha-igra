# Собирает BP_Flag (флаг Украины на сильном ветру и слабый прожектор) и BP_Fonar (палубный фонарь, ночью даёт небольшое пятно света)
import unreal, os
KU = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'unreal'))
exec(open(os.path.join(KU, 'bp_obshchee.py'), encoding='utf8').read())
KO, MOD = '/Game/NashaIgra/Korabl/', '/Game/NashaIgra/Korabl/Modeli/SM_'; V, Rot = unreal.Vector, unreal.Rotator
def nastroit(b, n, **q): k = shablon(b, n); [k.set_editor_property(x, y) for x, y in q.items()]; return k
def nochyu(lampa, sila):                       # ночь или день видно по BP_Sutki, лампа разгорается и гаснет плавно
    return f"""(event `self.ReceiveBeginPlay`
  (set `self.Sutki` (`GameplayStatics.GetActorOfClass` "{KO}BP_Sutki.BP_Sutki_C"))
  (set `self.M_lampa` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.{lampa}`) (`PrimitiveComponent.GetMaterialIndex` (`self.{lampa}`) "Lampa_prozhektora") null "None"))%s)

(event `self.ReceiveTick` (params (DeltaSeconds))%s
  (bind (_s _ok) (cast `{KO}BP_Sutki` (`self.Sutki`) :!pure true))
  (if _ok
    (set `self.Gorit` (`KismetMathLibrary.FInterpTo` (`self.Gorit`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (< (`{KO}BP_Sutki.Den` _s) 0.35)) DeltaSeconds 2.0))
    (`LightComponent.SetIntensity` (`self.Svet`) {sila})
    (`SceneComponent.SetVisibility` (`self.Svet`) (> (`self.Gorit`) 0.01) false)
    (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.M_lampa`) "Yarkost" (* 14.0 (`self.Gorit`)))))
"""
OBSHCHIE = (('Sutki', 'Actor Object Reference', 'BP_Sutki уровня, по нему видно, ночь или день'), ('M_lampa', 'MaterialInstanceDynamic Object Reference', 'Стекло лампы'), ('Gorit', 'r', '0 погашен, 1 горит'))
# флаг: ветер порывами водит полотнище из стороны в сторону, прожектор стоит на месте, поэтому флаг то в луче, то в темноте
P = KO+'BP_Flag'; b = bpnew(P, unreal.Actor)
for c, n in ((unreal.StaticMeshComponent, 'Machta'), (unreal.StaticMeshComponent, 'Flag'), (unreal.StaticMeshComponent, 'Prozhektor'), (unreal.SpotLightComponent, 'Svet')): chast(b, c, n)
for a in OBSHCHIE+(('M_flag', 'MaterialInstanceDynamic Object Reference', 'Ткань флага'),): var(b, *a)
var(b, 'Sila', 'r', 'Сила прожектора ночью, канделы', True); var(b, 'Razmakh', 'r', 'Насколько ветер уводит флаг в сторону: 1 до 110 градусов, 0 флаг стоит на месте', True); B.compile_blueprint(b); d = unreal.get_default_object(gen(P)); d.set_editor_property('Sila', 60.0); d.set_editor_property('Razmakh', 1.0)
for n, mesh, p, r, tv in (('Machta', 'Flagshtok', V(0, 0, 0), 0, 1), ('Flag', 'Flag_ukrainy', V(0, 0, 264), 0, 0), ('Prozhektor', 'Prozhektor', V(105, 250, 0), 180, 0)):
    nastroit(b, n, static_mesh=unreal.load_asset(MOD+mesh), relative_location=p, relative_rotation=Rot(0, 0, r), can_ever_affect_navigation=bool(tv)).set_collision_profile_name('BlockAll' if tv else 'NoCollision')
nastroit(b, 'Svet', relative_location=V(105, 236, 46), relative_rotation=Rot(0, 50, -90), intensity_units=unreal.LightUnits.CANDELAS, intensity=0, use_temperature=True, temperature=3800, attenuation_radius=620, inner_cone_angle=3, outer_cone_angle=11, source_radius=6, cast_shadows=True, volumetric_scattering_intensity=.8, mobility=unreal.ComponentMobility.MOVABLE)
zapisat(P, nochyu('Prozhektor', '(* (`self.Sila`) (`self.Gorit`))') % ("""
  (set `self.M_flag` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Flag`) 0 null "None"))""", """
  (bind _t (`GameplayStatics.GetTimeSeconds`))
  (bind _ugol (+ (* 66.0 (`KismetMathLibrary.Sin` (* _t 0.31))) (+ (* 34.0 (`KismetMathLibrary.Sin` (+ 1.3 (* _t 0.73)))) (* 9.0 (`KismetMathLibrary.Sin` (* _t 2.3))))))
  (`SceneComponent.K2_SetRelativeRotation` (`self.Flag`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (* _ugol (`self.Razmakh`))) false false)
  (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.M_flag`) "Veter" (+ 1.15 (+ (* 0.3 (`KismetMathLibrary.Sin` (* _t 0.47))) (* 0.2 (`KismetMathLibrary.Sin` (* _t 1.7))))))"""))
# палубный фонарь
P = KO+'BP_Fonar'; b = bpnew(P, unreal.Actor)
for c, n in ((unreal.StaticMeshComponent, 'Fonar'), (unreal.SpotLightComponent, 'Svet')): chast(b, c, n)
for a in OBSHCHIE: var(b, *a)
var(b, 'Sila', 'r', 'Сила фонаря ночью, канделы', True); var(b, 'Migaet', 'b', 'Старая лампа: иногда моргает', True); B.compile_blueprint(b); unreal.get_default_object(gen(P)).set_editor_property('Sila', 42.0)
nastroit(b, 'Fonar', static_mesh=unreal.load_asset(MOD+'Fonar'), cast_shadow=False).set_collision_profile_name('BlockAll')
nastroit(b, 'Svet', relative_location=V(48, 0, 212), relative_rotation=Rot(0, -72, 0), intensity_units=unreal.LightUnits.CANDELAS, intensity=0, use_temperature=True, temperature=3500, attenuation_radius=480, inner_cone_angle=16, outer_cone_angle=42, source_radius=8, cast_shadows=True, volumetric_scattering_intensity=.7, mobility=unreal.ComponentMobility.MOVABLE)
zapisat(P, nochyu('Fonar', '(* (* (`self.Sila`) (`self.Gorit`)) _mig)') % ('', """
  (bind _t (`GameplayStatics.GetTimeSeconds`))
  (bind _mig (`KismetMathLibrary.SelectFloat` 0.25 1.0 (and (`self.Migaet`) (and (> (`KismetMathLibrary.Sin` (* _t 0.9)) 0.93) (> (`KismetMathLibrary.Sin` (* _t 41.0)) 0.0)))))"""))
