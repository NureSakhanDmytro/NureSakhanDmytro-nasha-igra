# Вешает громкоговоритель каюты 1 на стену над крючком с курткой. Запускать на открытом L_Korabl после bp_stsena_foto.py, можно повторно. Уровень сохраняет сам
import unreal
A = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
g, k = A['Gromkogovoritel_1'], A['Kurtka_na_kryuchke'].get_actor_location()
# Стена каюты в X=292, спинка модели в 4 см от её нуля. Крючок кончается на высоте 176 см от пола, низ громкоговорителя на 190
g.set_actor_location_and_rotation(unreal.Vector(288, k.y, k.z+190), unreal.Rotator(0, 0, 90), False, True)
r = A['Razgovory']; r.set_editor_property('SdvigGromkogovoritelya', unreal.get_default_object(r.get_class()).get_editor_property('SdvigGromkogovoritelya'))     # на уровне то же число, что в BP_Razgovory
c, e = g.get_actor_bounds(False); print('gromkogovoritel', (c-e).to_tuple(), (c+e).to_tuple(), [str(t) for t in g.tags])
print('uroven sokhranyon', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
