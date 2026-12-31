# Загружает в Unreal модели из blender/korabl/fbx. NUZHNY: имена без SM_
import unreal, os
FB = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'fbx')); D = '/Game/NashaIgra/Korabl/Modeli'
def modeli(*names, stolknoveniya=False):
    for n in names:
        t = unreal.AssetImportTask(); t.filename = os.path.join(FB, f'SM_{n}.fbx'); t.destination_path = D; t.automated = True; t.replace_existing = True; t.save = False
        o = unreal.FbxImportUI(); o.import_materials = False; o.import_textures = False; o.import_animations = False; o.automated_import_should_detect_type = False; o.import_as_skeletal = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; q = o.static_mesh_import_data; q.combine_meshes = True; q.auto_generate_collision = False; q.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS; t.options = o
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); m = unreal.load_asset(f'{D}/SM_{n}')
        for i, s in enumerate(m.static_materials):
            for k in (str(s.material_slot_name),):
                x = f'/Game/NashaIgra/Urovni/Materialy/MI_Korabl_{k}'
                if unreal.EditorAssetLibrary.does_asset_exist(x): m.set_material(i, unreal.load_asset(x)); break
            else: print('net materiala', n, s.material_slot_name)
        if stolknoveniya: m.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(m); b = m.get_bounding_box(); print(n, b.min.to_tuple(), b.max.to_tuple())
