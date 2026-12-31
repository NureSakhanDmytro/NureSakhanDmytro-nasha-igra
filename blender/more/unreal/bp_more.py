# Собирает BP_More: сила волн то растёт, то падает, шум моря на палубе громкий, внутри глухой. Ставит его на L_Korabl вместо старых плоских плит
import unreal, os
exec(open(os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'unreal', 'bp_obshchee.py')), encoding='utf8').read())
# качка: камера медленно кренится, море наклоняется навстречу. Сам корабль стоит на месте, поэтому люди и стрелки ходят как раньше
KP, KRUTIT, KREN = '/Game/NashaIgra/Korabl/More/BP_Kachka', .55, .8          # скорость крена в радианах в секунду (волна раз в 11 секунд) и наклон в градусах
def osc(a, f): x = unreal.FOscillator(); x.import_text(f'(Amplitude={a},Frequency={f},InitialOffset=EOO_OffsetZero,Waveform=SineWave)'); return x
q = bpnew(KP, unreal.MatineeCameraShake); B.compile_blueprint(q); d = unreal.get_default_object(gen(KP)); o = osc
d.set_editor_property('oscillation_duration', -1.0); d.set_editor_property('oscillation_blend_in_time', 4.0); d.set_editor_property('single_instance', True)
r = d.get_editor_property('rot_oscillation'); r.set_editor_property('roll', o(KREN, KRUTIT)); d.set_editor_property('rot_oscillation', r); l = d.get_editor_property('loc_oscillation'); l.set_editor_property('z', o(9, .83)); d.set_editor_property('loc_oscillation', l); unreal.EditorAssetLibrary.save_asset(KP)
P = '/Game/NashaIgra/Korabl/More/BP_More'; b = bpnew(P, unreal.Actor)
chast(b, unreal.StaticMeshComponent, 'Voda'); chast(b, unreal.AudioComponent, 'Shum')
for a in (('M_voda', 'MaterialInstanceDynamic Object Reference', 'Материал воды'), ('Shtorm', 'r', 'Сила волн сейчас: 0 почти тихо, 1 сильные волны'), ('Gromko', 'r', 'Громкость сейчас, меняется плавно'), ('Srez', 'r', 'Выше этой частоты море не слышно, внутри корабля звук глухой')): var(b, *a)
for a in (('Skorost_smeny', 'r', 'Как быстро волны становятся сильнее и слабее'), ('Gromko_snaruzhi', 'r', 'Громкость моря на палубе'), ('Gromko_vnutri', 'r', 'Громкость моря в каютах и коридоре'), ('Gromko_vnizu', 'r', 'Громкость моря в машинном отделении')): var(b, *a, True)
B.compile_blueprint(b); d = unreal.get_default_object(gen(P))
for k, v in dict(Skorost_smeny=1, Gromko_snaruzhi=.42, Gromko_vnutri=.08, Gromko_vnizu=.055).items(): d.set_editor_property(k, v)
v = shablon(b, 'Voda'); v.set_editor_property('static_mesh', unreal.load_asset('/Game/NashaIgra/Korabl/More/SM_More')); v.set_editor_property('cast_shadow', False); v.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); v.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE); v.set_editor_property('can_ever_affect_navigation', False)
z = shablon(b, 'Shum'); z.set_editor_property('sound', unreal.load_asset('/Game/NashaIgra/Korabl/More/S_More')); z.set_editor_property('allow_spatialization', False); z.set_editor_property('is_ui_sound', False)
zapisat(P, """(event `self.ReceiveBeginPlay`
  (set `self.M_voda` (`PrimitiveComponent.CreateDynamicMaterialInstance` (`self.Voda`) 0 null "None"))
  (set `self.Srez` 1200.0)
  (`AudioComponent.SetLowPassFilterEnabled` (`self.Shum`) true)
  (`AudioComponent.SetVolumeMultiplier` (`self.Shum`) 0.01)
  (`PlayerCameraManager.StartCameraShake` :self (`GameplayStatics.GetPlayerCameraManager` 0) :ShakeClass "/Game/NashaIgra/Korabl/More/BP_Kachka.BP_Kachka_C" :Scale 1.0))

(event `self.ReceiveTick` (params (DeltaSeconds))
  ; Несколько медленных качаний вместе: сильные волны приходят не по расписанию
  (bind _t (* (`GameplayStatics.GetTimeSeconds`) (`self.Skorost_smeny`)))
  (set `self.Shtorm` (`KismetMathLibrary.FClamp` (+ 0.55 (+ (* 0.3 (`KismetMathLibrary.Sin` (* _t 0.13))) (+ (* 0.22 (`KismetMathLibrary.Sin` (+ 1.0 (* _t 0.051)))) (* 0.16 (`KismetMathLibrary.Sin` (+ 2.0 (* _t 0.31))))))) 0.05 1.0))
  (`MaterialInstanceDynamic.SetScalarParameterValue` (`self.M_voda`) "Shtorm" (`self.Shtorm`))
  ; Море качается против корабля: наклон в такт с камерой и медленный подъём
  (bind _v (`GameplayStatics.GetTimeSeconds`))
  (`SceneComponent.K2_SetRelativeLocationAndRotation` (`self.Voda`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (* 14.0 (`KismetMathLibrary.Sin` (* _v 0.83)))) (`KismetMathLibrary.MakeRotator` (* 0.7 (`KismetMathLibrary.Sin` (* _v 0.55))) (* 0.25 (`KismetMathLibrary.Sin` (* _v 0.37))) 0.0) false false)
  (bind _g (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _g)
    (bind (_x _y _z) (`KismetMathLibrary.BreakVector` (`Actor.K2_GetActorLocation` :self _g)))
    (bind _dom (and (< (`KismetMathLibrary.Abs` _x) 905.0) (< (`KismetMathLibrary.Abs` _y) 445.0)))
    (bind _vnizu (< _z -295.0))
    (bind _vnutri (or (< _z 45.0) _dom))
    (bind _cel (`KismetMathLibrary.SelectFloat` (`self.Gromko_vnizu`) (`KismetMathLibrary.SelectFloat` (`self.Gromko_vnutri`) (`self.Gromko_snaruzhi`) _vnutri) _vnizu))
    (bind _srez (`KismetMathLibrary.SelectFloat` 260.0 (`KismetMathLibrary.SelectFloat` 520.0 16000.0 _vnutri) _vnizu))
    (set `self.Gromko` (`KismetMathLibrary.FInterpTo` (`self.Gromko`) (* _cel (+ 0.5 (* 0.5 (`self.Shtorm`)))) DeltaSeconds 2.5))
    (set `self.Srez` (`KismetMathLibrary.FInterpTo` (`self.Srez`) _srez DeltaSeconds 3.0))
    (`AudioComponent.SetVolumeMultiplier` (`self.Shum`) (`KismetMathLibrary.FMax` (`self.Gromko`) 0.01))
    (`AudioComponent.SetLowPassFilterFrequency` (`self.Shum`) (`self.Srez`))))
""")
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in AS.get_all_level_actors():
    if a.get_class().get_name() == 'BP_More_C' or (a.get_actor_label() in ('More_1', 'More_2', 'More_3', 'More_4') and isinstance(a, unreal.StaticMeshActor)): AS.destroy_actor(a)
a = AS.spawn_actor_from_class(gen(P), unreal.Vector(0, 0, -600)); a.set_actor_label('More'); a.set_folder_path('Korabl/More')
