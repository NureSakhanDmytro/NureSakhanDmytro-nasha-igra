# Переносит в Unreal всё, что сделал blender/inventar/inventar.py, и движение A_Kushaet из dela.py (Geroy, дело Kushaet). Папку с файлами впишите в S.
import unreal
S = 'D:/inventar/'; D = '/Game/NashaIgra/Resursy/Inventar'; G = '/Game/NashaIgra/Personazh/Geroy/Dvizheniya'
EL = unreal.EditorAssetLibrary; ME = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty
def task(f, d, o=None):
    t = unreal.AssetImportTask(); t.filename = S+f; t.destination_path = d; t.automated = True; t.replace_existing = True; t.save = False
    if o: t.options = o
    AT.import_asset_tasks([t]); print(f, [str(x) for x in t.get_editor_property('imported_object_paths')])
for n in ('T_Pirozhok_D', 'T_Pirozhok_nadkushen_D', 'T_Znak_Kurtka', 'T_Znak_Pirozhok'): task(n+'.png', D)
for n in ('T_Znak_Kurtka', 'T_Znak_Pirozhok'):
    t = unreal.load_asset(D+'/'+n); [t.set_editor_property(k, v) for k, v in dict(compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS).items()]
if not EL.does_asset_exist(D+'/M_Pirozhok'):
    m = AT.create_asset('M_Pirozhok', D, unreal.Material, unreal.MaterialFactoryNew())
    c = ME.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0); c.set_editor_property('parameter_name', 'Tsvet'); c.set_editor_property('texture', unreal.load_asset(D+'/T_Pirozhok_D'))
    r = ME.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300); r.set_editor_property('r', .45)
    ME.connect_material_property(c, 'RGB', MP.MP_BASE_COLOR); ME.connect_material_property(r, '', MP.MP_ROUGHNESS); ME.recompile_material(m)
N = D+'/MI_Pirozhok_nadkushen'
if not EL.does_asset_exist(N): AT.create_asset('MI_Pirozhok_nadkushen', D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()).set_editor_property('parent', unreal.load_asset(D+'/M_Pirozhok'))
i = unreal.load_asset(N); ME.set_material_instance_texture_parameter_value(i, 'Tsvet', unreal.load_asset(D+'/T_Pirozhok_nadkushen_D')); ME.update_material_instance(i)
for n, mt in (('Pirozhok', D+'/M_Pirozhok'), ('Pirozhok_nadkushen', N), ('Tarelka', '/Game/NashaIgra/Urovni/Materialy/MI_Korabl_Belyy')):
    o = unreal.FbxImportUI(); [o.set_editor_property(k, v) for k, v in dict(import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items()]
    o.static_mesh_import_data.set_editor_property('combine_meshes', True); o.static_mesh_import_data.set_editor_property('auto_generate_collision', False)
    task('SM_%s.fbx' % n, D, o); s = unreal.load_asset(D+'/SM_'+n)
    for k in range(len(s.static_materials)): s.set_material(k, unreal.load_asset(mt))
o = unreal.FbxImportUI(); [o.set_editor_property(k, v) for k, v in dict(automated_import_should_detect_type=False, import_materials=False, import_textures=False, import_as_skeletal=True, create_physics_asset=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_ANIMATION, import_mesh=False, import_animations=True).items()]
o.skeleton = unreal.load_asset('/Game/NashaIgra/Personazh/Geroy/Setki/SK_Geroy').get_editor_property('skeleton'); o.anim_sequence_import_data.set_editor_property('animation_length', unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
if EL.does_asset_exist(G+'/A_Kushaet'): EL.rename_asset(G+'/A_Kushaet', G+'/A_Geroy_Kushaet')
task('A_Geroy_Kushaet.fbx', G, o); EL.rename_asset(G+'/A_Geroy_Kushaet', G+'/A_Kushaet')
for p in EL.list_assets(D): EL.save_asset(p.split('.')[0], False)
EL.save_asset(G+'/A_Kushaet', False)
# Шрифт подсказки: Roboto из самого Unreal (Engine/Content/Slate/Fonts, лицензия Apache 2.0), скопируйте в S под именем Roboto_uzkiy.ttf
Z = '/Game/NashaIgra/Obshchee/Shrifty'; task('Roboto_uzkiy.ttf', Z)  # Roboto-BoldCondensedItalic.ttf
if not EL.does_asset_exist(Z+'/F_Roboto_uzkiy'): EL.duplicate_asset(Z+'/F_Ldinka', Z+'/F_Roboto_uzkiy')
f = unreal.load_asset(Z+'/F_Roboto_uzkiy'); c = unreal.CompositeFont(); c.import_text(unreal.load_asset(Z+'/F_Ldinka').get_editor_property('composite_font').export_text().replace('/Ldinka.Ldinka', '/Roboto_uzkiy.Roboto_uzkiy')); f.set_editor_property('composite_font', c)
for n in ('Roboto_uzkiy', 'F_Roboto_uzkiy'): EL.save_asset(Z+'/'+n, False)
