# Собирает BP_Kabinka_dver: дверца кабинки в туалете открывается, когда герой подходит, и закрывается за ним. Петля в начале координат, дверца вдоль +X, наружу смотрит +Y
import unreal, os
exec(open(os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'unreal', 'bp_obshchee.py')), encoding='utf8').read())
P = '/Game/NashaIgra/Korabl/BP_Kabinka_dver'; b = bpnew(P, unreal.Actor); chast(b, unreal.StaticMeshComponent, 'Dver')
var(b, 'Ugol', 'r', 'Насколько открыта сейчас, градусы')
for a in (('Ugol_otkryt', 'r', 'Насколько открывается, градусы'), ('Blizko_sm', 'r', 'С какого расстояния открывается, см'), ('Skorost', 'r', 'Плавность: больше число, быстрее дверца')): var(b, *a, True)
B.compile_blueprint(b); d = unreal.get_default_object(gen(P)); d.set_editor_property('Ugol_otkryt', 92.0); d.set_editor_property('Blizko_sm', 125.0); d.set_editor_property('Skorost', 5.0)
k = shablon(b, 'Dver'); k.set_editor_property('static_mesh', unreal.load_asset('/Game/NashaIgra/Korabl/Modeli/SM_Kabinka_dver')); k.set_editor_property('overlay_material', unreal.load_asset('/Game/NashaIgra/Urovni/Materialy/MI_Korabl_Dymka_kabinok')); k.set_collision_profile_name('NoCollision'); k.set_editor_property('can_ever_affect_navigation', False); k.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
zapisat(P, """(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind _g (`GameplayStatics.GetPlayerPawn` 0))
  (if (`KismetSystemLibrary.IsValid` _g)
    ; Место героя от петли: X вдоль закрытой дверцы, Y наружу
    (bind (_x _y _z) (`KismetMathLibrary.BreakVector` (`KismetMathLibrary.InverseTransformLocation` (`Actor.GetTransform` :self self) (`Actor.K2_GetActorLocation` :self _g))))
    (bind _ryadom (and (< (`KismetMathLibrary.Abs` (- _z 90.0)) 120.0) (and (< (`KismetMathLibrary.Abs` (- _x 38.0)) 60.0) (and (< _y (`self.Blizko_sm`)) (> _y -44.0)))))
    (set `self.Ugol` (`KismetMathLibrary.FInterpTo` (`self.Ugol`) (`KismetMathLibrary.SelectFloat` (`self.Ugol_otkryt`) 0.0 _ryadom) DeltaSeconds (`self.Skorost`)))
    (`SceneComponent.K2_SetRelativeRotation` (`self.Dver`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.Ugol`)) false true)))
""")
