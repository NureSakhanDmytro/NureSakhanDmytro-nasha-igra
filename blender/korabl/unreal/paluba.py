# Ставит на палубу флаги Украины и ночные фонари. Запуск из редактора при открытом L_Korabl, можно повторять. После него запустите razmetka.py
# Место груза X 1760..1960, Y -460..-200 не занимать
import unreal
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V, Rot = unreal.Vector, unreal.Rotator
for a in AS.get_all_level_actors():
    if a.get_actor_label().startswith(('Flagshtok_', 'Flag_ukrainy', 'Fonar_palubnyy')): AS.destroy_actor(a)
def bp(p, l, w, yaw, tg): a = AS.spawn_actor_from_class(unreal.load_object(None, f'/Game/NashaIgra/Korabl/{p}.{p}_C'), w, Rot(0, 0, yaw)); a.set_actor_label(l); a.set_folder_path('Korabl/Paluba'); a.tags = [tg]; return a
bp('BP_Flag', 'Flag_ukrainy_nos', V(2080, 250, 0), 8, 'Yarus_3')
# на крыше рубки у переднего угла, чтобы флаг было видно с носа. Прожектор с другой стороны, иначе он висел бы за перилами
f = bp('BP_Flag', 'Flag_ukrainy_rubka', V(740, 300, 658), 8, 'Rubka_verkh'); chast = lambda n: [c for c in f.get_components_by_class(unreal.SceneComponent) if c.get_name() == n][0]
for n, k, v in (('Prozhektor', 'relative_location', V(105, -250, 0)), ('Prozhektor', 'relative_rotation', Rot(0, 0, 0)), ('Svet', 'relative_location', V(105, -236, 46)), ('Svet', 'relative_rotation', Rot(0, 50, 90))): chast(n).set_editor_property(k, v)
# пятна света на носу: у груза, у брашпиля, у канатов и у люка. Между ними остаётся темно. Поворот: куда смотрит плафон
for i, (x, y, r, sila, mig) in enumerate(((1240, 545, -90, 42, False), (1860, -520, 90, 42, False), (2390, 405, -110, 38, True), (2760, -225, 130, 42, False))): a = bp('BP_Fonar', f'Fonar_palubnyy_{i+1}', V(x, y, 0), r, 'Yarus_3'); a.set_editor_property('Sila', float(sila)); a.set_editor_property('Migaet', mig)
# прожектор на мачте светит на палубу, где стоит капитан
a = bp('BP_Fonar', 'Fonar_palubnyy_machta', V(1744, 0, 0), 0, 'Yarus_3'); a.set_editor_property('Sila', 260.0); a.get_component_by_class(unreal.StaticMeshComponent).set_editor_property('visible', False)   # лампа уже есть на самой мачте
for k, v in dict(relative_location=V(48, 0, 540), relative_rotation=Rot(0, -62, -10), attenuation_radius=900, inner_cone_angle=7, outer_cone_angle=17, temperature=3900.0).items(): a.get_component_by_class(unreal.SpotLightComponent).set_editor_property(k, v)   # после каждой правки Unreal пересоздаёт части, поэтому берём заново
print('paluba gotova')
