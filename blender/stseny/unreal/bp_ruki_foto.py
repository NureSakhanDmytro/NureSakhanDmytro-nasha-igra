# Руки, которые держат фотографию в первой сцене (Г-7): ввозит модель из blender/stseny/ruki и прикрепляет её к части Ruki в BP_Stsena_foto. Запускать после bp_stsena_foto.py, можно повторно
import unreal, os, json
KOREN = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..'))
exec(open(os.path.join(KOREN, 'blender', 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
D = '/Game/NashaIgra/Stseny/'; P = D+'BP_Stsena_foto'; V = unreal.Vector; MEL = unreal.MaterialEditingLibrary; OTK = os.path.join(KOREN, 'blender', 'stseny', 'ruki')
def vvezti(fayl, n, opts=None):
    t = unreal.AssetImportTask()
    for k, v in dict(filename=os.path.join(OTK, fayl), destination_path=D[:-1], destination_name=n, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    if opts: t.set_editor_property('options', opts)
    AT.import_asset_tasks([t]); return unreal.load_asset(D+n)

# --- Текстуры и материал. Родитель тот же, что у героя
TC = unreal.TextureCompressionSettings; tx = {}
for s, c, srgb in (('D', TC.TC_DEFAULT, True), ('N', TC.TC_NORMALMAP, False), ('ORM', TC.TC_MASKS, False)):
    a = vvezti('T_Ruki_foto_%s.png' % s, 'T_Ruki_foto_%s' % s); a.set_editor_property('compression_settings', c); a.set_editor_property('srgb', srgb)
    if s == 'N': a.set_editor_property('flip_green_channel', True)     # Блендер печёт нормали в порядке OpenGL
    a.set_editor_property('never_stream', True); EAL.save_asset(D+'T_Ruki_foto_%s' % s); tx[s] = a
n = 'MI_Ruki_foto'; mi = unreal.load_asset(D+n) if EAL.does_asset_exist(D+n) else AT.create_asset(n, D[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, unreal.load_asset('/Game/NashaIgra/Personazh/Geroy/Materialy/M_Geroy'))
for p, s in (('Tsvet', 'D'), ('Normali', 'N'), ('ORM', 'ORM')): MEL.set_material_instance_texture_parameter_value(mi, p, tx[s])
MEL.update_material_instance(mi); EAL.save_asset(D+n)

# --- Модель. Начало в середине фотографии, X к глазам, Z вверх, сантиметры
o = unreal.FbxImportUI()
for k, v in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, import_animations=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH, automated_import_should_detect_type=False).items(): o.set_editor_property(k, v)
q = o.get_editor_property('static_mesh_import_data')
for k, v in dict(combine_meshes=True, auto_generate_collision=False, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): q.set_editor_property(k, v)
sm = vvezti('SM_Ruki_foto.fbx', 'SM_Ruki_foto', o); sm.set_material(0, mi); g = sm.get_bounding_box(); print('RAZMER', g.min, g.max)
# Если оси или масштаб после ввоза другие, руки встанут мимо фотографии: лучше остановиться
for est, nado in zip((g.min.x, g.min.y, g.min.z, g.max.x, g.max.y, g.max.z), (-6.2, -26, -33, 21, 25.9, 2.2)): assert abs(est-nado) < .5, (g.min, g.max)
EAL.save_asset(D+'SM_Ruki_foto')

# --- Часть Kisti внутри Ruki: качается и опускается вместе с фотографией
b = unreal.load_asset(P); hs = SS.k2_gather_subobject_data_for_blueprint(b); im = lambda h: str(SL.get_variable_name(SL.get_data(h)))
if 'Kisti' not in [im(h) for h in hs]:
    h, _ = SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=[x for x in hs if im(x) == 'Ruki'][0], new_class=unreal.StaticMeshComponent, blueprint_context=b)); SS.rename_subobject(h, unreal.Text('Kisti'))
B.compile_blueprint(b); c = shablon(b, 'Kisti'); c.set_editor_property('static_mesh', sm); c.set_editor_property('relative_location', V(0, 0, 0)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
c.set_editor_property('only_owner_see', True)     # руки видит только камера сцены: актёр живёт ещё 10 секунд после неё, и без этого они висели бы у койки
B.compile_blueprint(b); EAL.save_asset(P); print('GOTOVO')
