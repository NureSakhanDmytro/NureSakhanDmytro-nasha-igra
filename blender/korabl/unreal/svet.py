# Свет корабля в уровне L_Korabl. Запуск из редактора при открытом L_Korabl, можно повторять: старые лампы скрипт правит, свои ставит заново.
import unreal, math
AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V, Rot = unreal.Vector, unreal.Rotator
A = AS.get_all_level_actors(); N = {a.get_actor_label(): a for a in A}; mat = lambda a: (a.static_mesh_component.get_material(0) or a).get_name().replace('MI_Korabl_', '')
SM = [a for a in A if isinstance(a, unreal.StaticMeshActor)]; tags = lambda a: [str(t) for t in a.tags]
# комната по полу: температура К, сила в канделах, радиус см
KOMNATY = {'Kayuta': (3000, 40, 470), 'Koridor': (3000, 40, 540), 'Stolovaya': (3100, 46, 600), 'Medpunkt': (4100, 46, 560), 'Nerzhaveyka': (3600, 50, 560), 'Sklad': (3300, 30, 560), 'Mostik': (2900, 26, 560), 'Mashinnoe': (3400, 46, 700), 'Generatornaya': (3400, 40, 620), 'Nasosnaya': (3400, 40, 620)}
def komp(c, **k): [c.set_editor_property(a, b) for a, b in k.items()]
def teplo(c, K, cd, rad, **k): komp(c, intensity_units=unreal.LightUnits.CANDELAS, use_temperature=True, temperature=K, light_color=unreal.Color(255, 255, 255, 255), intensity=cd, attenuation_radius=rad, **k)
POLY = [(a, a.get_actor_bounds(False)) for a in SM if a.get_actor_label().startswith('Pol_')]
def komnata(p):
    b = [(o.z, mat(a), a.get_actor_label()) for a, (o, e) in POLY if abs(p.x-o.x) <= e.x+5 and abs(p.y-o.y) <= e.y+5 and p.z-360 < o.z < p.z]; return max(b)[1:] if b else (None, None)
# 1. потолок и верх стен не видны, но по-прежнему закрывают свет: лампа не светит в соседнюю каюту, солнце не светит сквозь палубу
n = 0
for a in SM:
    c = a.static_mesh_component; l = a.get_actor_label()
    if abs(a.get_actor_location().y) < 5000 and any(t in tags(a) for t in ('Yarus_2', 'Yarus_3', 'Nadstroyka_verkh', 'Rubka_verkh')) and ('_verkh' in l or l.startswith(('Pol_', 'Paluba', 'Potolok', 'Nadstroyka', 'Rubka'))) and 'shvy' not in l: c.set_editor_property('cast_hidden_shadow', True); n += 1
print('zakryvayut svet', n)
# лампы у трапов и на камбузе, которых не хватало
for l, p, t in (('Lampa_120', (-430, -180, -40), 'Yarus_2'), ('Lampa_121', (-180, -330, -40), 'Yarus_2'), ('Lampa_122', (-430, -180, -380), None), ('Lampa_123', (-1950, 0, -380), None), ('Lampa_124', (-1750, -380, -380), None),
                ('Lampa_125', (-1930, 0, -40), 'Yarus_2'), ('Lampa_126', (-1030, 0, -40), 'Yarus_2'), ('Lampa_127', (-540, 0, -40), 'Yarus_2'), ('Lampa_128', (90, 0, -40), 'Yarus_2'), ('Lampa_129', (1100, 0, -40), 'Yarus_2'), ('Lampa_130', (-560, 0, -380), None)):
    a = N.get(l) or AS.spawn_actor_from_class(unreal.SpotLight, V(*p), Rot(0, -90, 0)); a.set_actor_label(l); a.set_folder_path('Korabl/Lampy'); a.tags = [unreal.Name(t)] if t else []; a.spot_light_component.set_mobility(unreal.ComponentMobility.MOVABLE); N[l] = a
def upravlyat(a):
    "Тег для BP_Svet_korablya: он включает лампу, только когда герой рядом и на том же ярусе"
    if 'Lampa_yarusa' not in tags(a): a.tags = list(a.tags)+[unreal.Name('Lampa_yarusa')]
# 2. потолочные лампы
import collections; vid = collections.Counter()
for l, a in N.items():
    if not l.startswith('Lampa_'): continue
    m, name = komnata(a.get_actor_location()); K, cd, rad = KOMNATY.get(m, (3000, 30, 560)); vid[m] += 1
    teplo(a.spot_light_component, K, cd, rad, cast_shadows=True, inner_cone_angle=28, outer_cone_angle=68, source_radius=14, soft_source_radius=22, volumetric_scattering_intensity=.6, specular_scale=.7); upravlyat(a)
print(vid)
# 3. видимые маленькие лампы: настольные в каютах
for l, a in N.items():
    if l.startswith('Svet_') and l != 'Svet_upravlenie_': AS.destroy_actor(a)
def tochka(name, p, K, cd, rad, tg, **k):
    a = AS.spawn_actor_from_class(unreal.PointLight, p); a.set_actor_label('Svet_'+name); a.set_folder_path('Korabl/Lampy'); a.tags = [unreal.Name(t) for t in tg]
    a.point_light_component.set_mobility(unreal.ComponentMobility.MOVABLE); teplo(a.point_light_component, K, cd, rad, cast_shadows=False, source_radius=3, **k); return a
i = 0
for a in SM:
    if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_Stol_stul' and abs(a.get_actor_location().y) < 5000:
        i += 1; tochka(f'nastolnaya_{i}', a.get_actor_transform().transform_location(V(-18, -2, 98)), 2300, 3.2, 190, tags(a))
print('nastolnyh', i)
# лампы снаружи у выходов на палубу и рабочий прожектор у заглохшего генератора
def predmet(name, mesh, p, yaw, tg):
    a = AS.spawn_actor_from_object(unreal.load_asset('/Game/NashaIgra/Korabl/Modeli/SM_'+mesh), V(*p), Rot(0, 0, yaw)); a.set_actor_label('Svet_'+name); a.set_folder_path('Korabl/Lampy'); a.tags = [unreal.Name(t) for t in tg]; a.static_mesh_component.set_editor_property('cast_shadow', False); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); return a
for l, a in N.items():
    if not l.startswith('Vykhod_') or abs(a.get_actor_location().y) > 5000: continue
    p, y = a.get_actor_location(), a.get_actor_rotation().yaw; f = unreal.MathLibrary.get_forward_vector(Rot(0, 0, y)); b = unreal.MathLibrary.get_right_vector(Rot(0, 0, y)); verh = p.z > 200; tg = ['Rubka_verkh' if verh else 'Nadstroyka_verkh']
    q = p+b*85+f*3+V(0, 0, 205 if not verh else 190); predmet(l+'_lampa', 'Lampa_bort', (q.x, q.y, q.z), y, tg); tochka(l, q+f*32, 2600, 15, 560, tg)
predmet('prozhektor', 'Lampa_perenoska', (-245, 330, -680), 145, []); teplo(tochka('prozhektor_luch', V(-262, 342, -548), 3300, 11, 420, []).point_light_component, 3300, 11, 420, cast_shadows=True)
for l in [a for a in AS.get_all_level_actors() if a.get_actor_label().startswith('Svet_') and isinstance(a, unreal.PointLight) and 'luch' not in a.get_actor_label()]: upravlyat(l)
if not [a for a in AS.get_all_level_actors() if a.get_class().get_name() == 'BP_Svet_korablya_C']: a = AS.spawn_actor_from_class(unreal.load_object(None, '/Game/NashaIgra/Korabl/BP_Svet_korablya.BP_Svet_korablya_C'), V(0, 0, 0)); a.set_actor_label('Svet_upravlenie_'); a.set_folder_path('Korabl/Svet')
# 4. небо: пасмурный северный день
S = N['DirectionalLight'].light_component if hasattr(N['DirectionalLight'], 'light_component') else N['DirectionalLight'].get_component_by_class(unreal.DirectionalLightComponent)
komp(S, intensity=.75, use_temperature=True, temperature=7500, light_source_angle=4, specular_scale=.4); N['DirectionalLight'].set_actor_rotation(Rot(0, -48, 108), False); komp(N['Podsvetka'].get_component_by_class(unreal.DirectionalLightComponent), intensity=0); komp(N['SkyLight'].get_component_by_class(unreal.SkyLightComponent), intensity=1.15)
# 5. глаз привыкает к тёплым лампам: белое остаётся белым
s = N['PostProcessVolume'].get_editor_property('settings')
for k, v in dict(white_temp=5800, bloom_intensity=.5, film_grain_intensity=.05, vignette_intensity=.35, ambient_occlusion_intensity=.6).items(): s.set_editor_property('override_'+k, True); s.set_editor_property(k, v)
N['PostProcessVolume'].set_editor_property('settings', s)
