# Разметка дороги для стрелок и команды на L_Korabl. Запускать последним, после любых перестановок стен, мебели и лестниц: py <путь к файлу>
# Ступени лестниц Unreal при пересборке не размечает, поэтому на каждой лестнице лежит невидимый скат. Он мешает только каналу Vehicle: герой, люди и лучи его не замечают
import unreal, math
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector; N = unreal.NavigationSystemV1; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
A = AS.get_all_level_actors(); [AS.destroy_actor(a) for a in A if a.get_actor_label().startswith('Razmetka_')]; dl = math.hypot(423, 342)
for t in [a for a in AS.get_all_level_actors() if a.get_actor_label() in ('Trap_niz', 'Trap_seredina', 'Trap_rubka')]:
    p = t.get_actor_location(); a = AS.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Cube'), p+V(181.5, 0, 171)-V(0, 0, 2.5), unreal.Rotator(0, math.degrees(math.atan2(342, 423)), 0)); a.set_actor_label('Razmetka_'+t.get_actor_label()); a.set_folder_path('Korabl/Razmetka')
    a.set_actor_scale3d(V(dl/100, 1.24, .04)); c = a.static_mesh_component; c.set_editor_property('use_default_collision', False); c.set_collision_profile_name('Custom'); c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VEHICLE, unreal.CollisionResponseType.ECR_BLOCK)
    c.set_editor_property('cast_shadow', False); c.set_editor_property('can_ever_affect_navigation', True); a.set_actor_hidden_in_game(True); c.set_editor_property('hidden_in_game', True); c.set_visibility(False)
# груз на носу BP_Gruz появляется только в игре, поэтому его место закрыто здесь: стрелки обходят ящики
a = AS.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Cube'), V(1860, -355, 60)); a.set_actor_label('Razmetka_gruz'); a.set_folder_path('Korabl/Razmetka'); a.set_actor_scale3d(V(2.1, 1.7, 1.2)); c = a.static_mesh_component
c.set_editor_property('use_default_collision', False); c.set_collision_profile_name('Custom'); c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VEHICLE, unreal.CollisionResponseType.ECR_BLOCK)
c.set_editor_property('cast_shadow', False); c.set_editor_property('can_ever_affect_navigation', True); a.set_actor_hidden_in_game(True); c.set_editor_property('hidden_in_game', True); c.set_visibility(False)
unreal.SystemLibrary.execute_console_command(w, 'RebuildNavigation')
def doroga(a, b): r = N.find_path_to_location_synchronously(w, a, b, None); return bool(r and r.path_points and not r.is_partial()) and round(r.get_path_length())
KAYUTA = V(150, -330, -330)
for n, b in (('капитан на носу', V(2030, -70, 5)), ('куртка', V(250, -390, -330)), ('машинное', V(-100, 0, -670)), ('рубка', V(0, 0, 350)), ('медпункт и холл', V(0, 0, 10)), ('корма, палуба', V(-1200, 460, 10))): print('ДОРОГА' if doroga(KAYUTA, b) else 'НЕТ ДОРОГИ', n, doroga(KAYUTA, b))
