# Ставит на L_Korabl туалет с кабинками и писсуарами, холодильники с дверцей, свет телевизоров и часы. Можно повторять. После него запустите komnaty.py
import unreal
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V, Rot = unreal.Vector, unreal.Rotator; MOD = '/Game/NashaIgra/Korabl/Modeli/SM_'; A = AS.get_all_level_actors(); lab = lambda a: a.get_actor_label()
def model(m, l, p, yaw=0):
    a = AS.spawn_actor_from_object(unreal.load_asset(MOD+m), V(*p), Rot(0, 0, yaw)); a.set_actor_label(l); a.set_folder_path('Korabl/Mebel'); a.static_mesh_component.set_collision_profile_name('BlockAll'); return a
def bp(p, l, w, yaw=0): a = AS.spawn_actor_from_class(unreal.load_object(None, f'/Game/NashaIgra/Korabl/{p}.{p}_C'), w, Rot(0, 0, yaw)); a.set_actor_label(l); a.set_folder_path('Korabl/Mebel'); return a
for a in A:
    if lab(a).startswith(('Unitaz_', 'Pissuar_', 'Kabinki_', 'Kabinka_dver_', 'Pod_trapom_', 'Dush_', 'Televizor_svet_', 'Sutki')): AS.destroy_actor(a)
Y, Z = -551, -340                                    # задняя стена санузла и пол
model('Kabinki', 'Kabinki_1', (-1669, -440, Z), 90)      # спиной к стене +X. Дверцы сами открываются перед героем
for i, y in enumerate((-532.5, -424.5)): bp('BP_Kabinka_dver', f'Kabinka_dver_{i+1}', V(-1818.5, y, Z), 90)
for i, y in enumerate((-494, -386)): model('Unitaz', f'Unitaz_{i+1}', (-1701, y, Z), 90)
for i, y in enumerate((-505, -410)): model('Dush', f'Dush_{i+1}', (-1946, y, Z))
for i, (x, y, r) in enumerate(((-1669, -308, 90), (-1669, -252, 90), (-1669, -196, 90))): model('Pissuar', f'Pissuar_{i+1}', (x, y, Z), r)
for a in AS.get_all_level_actors():
    l = lab(a)
    if l.startswith('Kholodilnik_') and isinstance(a, unreal.StaticMeshActor): p, r = a.get_actor_location(), a.get_actor_rotation().yaw; AS.destroy_actor(a); bp('BP_Kholodilnik', l, p, r)
    elif l.startswith('Televizor_') and isinstance(a, unreal.StaticMeshActor):
        r = a.get_actor_rotation().yaw; f = a.get_actor_right_vector(); s = AS.spawn_actor_from_class(unreal.RectLight, a.get_actor_location()+f*9+V(0, 0, 83), Rot(0, -8, r+90)); s.set_actor_label('Televizor_svet_'+l[10:]); s.set_folder_path('Korabl/Lampy'); s.tags = ['Televizor']; c = s.get_component_by_class(unreal.RectLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE)
        [c.set_editor_property(k, v) for k, v in dict(intensity_units=unreal.LightUnits.CANDELAS, intensity=24, source_width=106, source_height=56, attenuation_radius=520, barn_door_angle=88, cast_shadows=True).items()]; print('tv', l, c.get_world_rotation() if hasattr(c, 'get_world_rotation') else '')
for a in AS.get_all_level_actors():
    if lab(a) == 'Umyvalnik_1': p = a.get_actor_location(); a.set_actor_location(V(-1935, p.y, p.z), False, False)      # место у двери для выключателя
bp('BP_Sutki', 'Sutki', V(0, 0, 0)); 
for a in AS.get_all_level_actors():                         # флаги Украины: у борта рядом с капитаном, на носу и на корме. Место груза X 1760..1960, Y -460..-200 не занимать
    if lab(a).startswith(('Flagshtok_', 'Flag_ukrainy')): AS.destroy_actor(a)
for i, (x, y, r) in enumerate(((2080, 250, 8), (3105, 0, 180), (-2955, 0, 0))): bp('BP_Flag', f'Flag_ukrainy_{i+1}', V(x, y, 0), r)
# кладовка под трапом на палубу (средний ярус): решётка с дверью на замке, за ней бочки и ящики. Герой туда не заходит, его держат Pregrada_Trap_seredina
T = V(-700, -360, -340)
for i, (m, x, y, z, r, s, mt) in enumerate((('Reshetka_trap', 0, 0, 0, 0, 1, ''), ('Bochka', 352, 30, 0, 0, .95, ''), ('Yashchik', 350, -28, 0, 3, .92, ''), ('Yashchik', 352, -30, 58, -6, .75, ''), ('Bochka', 290, 30, 0, 40, .95, 'Korpus_krasnyy'), ('Bochka', 288, -28, 0, 15, .95, ''), ('Yashchik', 286, 28, 86, 8, .8, ''), ('Yashchik', 226, -28, 0, -4, .9, ''), ('Yashchik', 226, 31, 0, 5, .85, ''), ('Yashchik', 230, -26, 57, 12, .6, ''), ('Kanaty', 160, -26, 0, 90, .5, ''), ('Yashchik', 168, 34, 0, -9, .65, ''))):
    a = model(m, f'Pod_trapom_{i}', (T+V(x, y, z)).to_tuple(), r); a.set_actor_scale3d(V(s, s, s)); a.tags = ['Yarus_2']; a.static_mesh_component.set_collision_profile_name('NoCollision'); a.static_mesh_component.set_editor_property('can_ever_affect_navigation', False)
    if mt: a.static_mesh_component.set_material(0, unreal.load_asset('/Game/NashaIgra/Urovni/Materialy/MI_Korabl_'+mt))
print('veshchi gotovy')
