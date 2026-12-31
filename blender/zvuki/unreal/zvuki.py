# Загружает звуки из blender/zvuki/wav, собирает BP_Zvuki (шаги героя по разным полам и фоновая музыка) и ставит его на L_Korabl
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender'))
exec(open(os.path.join(KOR, 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
D = '/Game/NashaIgra/Zvuki'; W = os.path.join(KOR, 'zvuki', 'wav'); ts = []
for f in sorted(os.listdir(W)):
    t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=os.path.join(W, f), destination_path=D, destination_name='S_'+f[:-4], automated=True, replace_existing=True, save=False).items()]; ts.append(t)
AT.import_asset_tasks(ts)
for t in ts: a = unreal.load_asset(f'{D}/{t.destination_name}'); a.set_editor_property('looping', 'Muzyka' in t.destination_name); EAL.save_loaded_asset(a)
P = D+'/BP_Zvuki'; b = bpnew(P, unreal.Actor); chast(b, unreal.AudioComponent, 'Muzyka'); POLY = ('Beton', 'Plitka', 'Linoleum', 'Metall', 'Paluba')
for a in (('Kray', 'r', 'Дальше всего вынесенная нога, см'), ('Storona', 'r', '1: ждём левую ногу, -1: правую'), ('V_vozdukhe', 'b', 'Герой в прыжке'), ('Pol', 'Integer', 'По чему идёт: 0 бетон, 1 плитка, 2 линолеум, 3 металл, 4 мокрая палуба'), ('Gromko_muzyka', 'r', 'Громкость музыки сейчас')): var(b, *a)
for a in (('Shagi', 'Array of SoundBase Object Reference', 'Шаги: по 4 звука на каждый пол'), ('Gromkost_shagov', 'r', 'Громкость шага при ходьбе, на бегу громче'), ('Gromkost_muzyki', 'r', 'Громкость музыки')): var(b, *a, True)
B.compile_blueprint(b); d = unreal.get_default_object(gen(P)); d.set_editor_property('Shagi', [unreal.load_asset(f'{D}/S_Shag_{p}_{i}') for p in POLY for i in (1, 2, 3, 4)]); d.set_editor_property('Gromkost_shagov', .16); d.set_editor_property('Gromkost_muzyki', .14); d.set_editor_property('Storona', 1.0)
z = shablon(b, 'Muzyka'); z.set_editor_property('sound', unreal.load_asset(D+'/S_Muzyka_korabl')); z.set_editor_property('allow_spatialization', False)
est = lambda *n: ' '.join(f'(`KismetStringLibrary.Contains` _mat "{x}" false false)' for x in n)
STUK = lambda g: f'(`GameplayStatics.PlaySound2D` (`KismetArrayLibrary.Array_Get` (`self.Shagi`) (+ (* 4 (`self.Pol`)) (`KismetMathLibrary.RandomIntegerInRange` 0 3))) {g} (`KismetMathLibrary.RandomFloatInRange` 0.93 1.07) 0.0)'
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (`AudioComponent.SetVolumeMultiplier` (`self.Muzyka`) 0.001))

(event `self.ReceiveTick` (params (DeltaSeconds))
  ; Музыка плавно появляется в начале игры
  (if (< (`self.Gromko_muzyka`) (`self.Gromkost_muzyki`))
    (set `self.Gromko_muzyka` (`KismetMathLibrary.FMin` (`self.Gromkost_muzyki`) (+ (`self.Gromko_muzyka`) (* DeltaSeconds 0.04))))
    (`AudioComponent.SetVolumeMultiplier` (`self.Muzyka`) (`KismetMathLibrary.FMax` (`self.Gromko_muzyka`) 0.001)))
  (bind (_g _ok) (cast `Character` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if _ok
    (bind _sk (`Actor.GetVelocity` :self _g))
    (bind _v (`KismetMathLibrary.VSizeXY` _sk))
    (bind _mesh (`Character.Mesh` _g))
    (bind _r (`KismetMathLibrary.Dot_VectorVector` (- (`SceneComponent.GetSocketLocation` _mesh "foot_l") (`SceneComponent.GetSocketLocation` _mesh "foot_r")) (`KismetMathLibrary.Normal` _sk 0.0001)))
    (bind _pad (`PawnMovementComponent.IsFalling` (`Character.CharacterMovement` _g)))
    ; Нога ставится на пол, когда дальше вперёд она уже не идёт
    (bind _shag (`KismetMathLibrary.BooleanAND` (> (* _r (`self.Storona`)) 0.0) false))
    (if (`KismetMathLibrary.BooleanAND` (> _v 40.0) (not _pad))
      (if (> (* _r (`self.Storona`)) (`self.Kray`))
        (set `self.Kray` (* _r (`self.Storona`)))
        (elif (`KismetMathLibrary.BooleanAND` (> (`self.Kray`) 9.0) (< (* _r (`self.Storona`)) (- (`self.Kray`) 3.0)))
          (set `self.Storona` (* (`self.Storona`) -1.0))
          (set `self.Kray` 0.0)
          (`self.Uznat_pol` _g)
          {STUK('(* (`self.Gromkost_shagov`) (* (`KismetMathLibrary.RandomFloatInRange` 0.85 1.0) (`KismetMathLibrary.MapRangeClamped` _v 100.0 480.0 0.8 1.5)))')}))
      (else (set `self.Kray` 0.0)))
    (if (`KismetMathLibrary.BooleanAND` (`self.V_vozdukhe`) (not _pad))
      (`self.Uznat_pol` _g)
      {STUK('(* 1.7 (`self.Gromkost_shagov`))')})
    (set `self.V_vozdukhe` _pad)))

(event `Uznat_pol` (params (Geroy :type "Actor Object Reference"))
  (bind (_hit _est) (`KismetSystemLibrary.LineTraceSingle` (`Actor.K2_GetActorLocation` :self Geroy) (- (`Actor.K2_GetActorLocation` :self Geroy) (`KismetMathLibrary.MakeVector` 0.0 0.0 170.0)) "TraceTypeQuery1" false (`|MakeArray` Geroy :!type "Actor Object Reference")))
  (set `self.Pol` 3)
  (if _est
    (bind (_a1 _a2 _a3 _a4 _a5 _a6 _a7 _a8 _a9 _a10 _komp) (`GameplayStatics.BreakHitResult` _hit))
    (if (`KismetSystemLibrary.IsValid` _komp)
      (bind _mat (`KismetSystemLibrary.GetObjectName` (`PrimitiveComponent.GetMaterial` _komp 0)))
      (if (or {est('Koridor', 'Sklad')} {est('Tryum')}) (set `self.Pol` 0)
        (elif (or {est('Medpunkt', 'Stolovaya')}) (set `self.Pol` 1)
          (elif (or {est('Kayuta', 'Mostik')}) (set `self.Pol` 2)
            (elif {est('Paluba')} (set `self.Pol` 4))))))))
""")
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in AS.get_all_level_actors():
    if a.get_class().get_name() == 'BP_Zvuki_C': AS.destroy_actor(a)
a = AS.spawn_actor_from_class(gen(P), unreal.Vector(0, 0, 0)); a.set_actor_label('Zvuki'); a.set_folder_path('Korabl'); print('zvuki gotovy', len(ts))
