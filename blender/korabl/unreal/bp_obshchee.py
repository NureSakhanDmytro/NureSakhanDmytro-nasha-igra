# Общие помощники для скриптов, которые собирают Blueprint. Нужны плагины ToolsetRegistry, EditorToolset, BlueprintToolsets
import unreal, json
B = unreal.BlueprintEditorLibrary; EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); bad = []
SS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
ob = lambda p: f'{p}.{p.rsplit("/", 1)[1]}'
gen = lambda p: unreal.load_object(None, ob(p)+'_C')
def bpnew(p, parent):
    if not EAL.does_asset_exist(p): f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', parent); d, n = p.rsplit('/', 1); AT.create_asset(n, d, unreal.Blueprint, f)
    return unreal.load_asset(p)
def var(bp, name, ty, tip, edit=False):
    if name not in [str(x) for x in B.list_member_variable_names(bp)]:
        t = {'r': 'Float (double-precision)', 'b': 'Boolean', 'i': 'Integer', 'v': 'Vector Structure'}.get(ty, ty); p = B.pin_type_from_text(t); p = p[-1] if isinstance(p, tuple) else p
        if not B.add_member_variable(bp, name, p): bad.append(('var', name))
    B.set_blueprint_variable_tooltip(bp, name, tip); B.set_blueprint_variable_instance_editable(bp, name, edit)
def chast(bp, cls, n):
    "Добавляет компонент, если его ещё нет"
    hs = SS.k2_gather_subobject_data_for_blueprint(bp)
    if n in [str(SL.get_variable_name(SL.get_data(h))) for h in hs]: return
    h, _ = SS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=hs[0], new_class=cls, blueprint_context=bp)); SS.rename_subobject(h, unreal.Text(n))
def shablon(bp, n):
    for h in SS.k2_gather_subobject_data_for_blueprint(bp):
        o = SL.get_object(SS.k2_find_subobject_data_from_handle(h))
        if o and o.get_name().startswith(n+'_GEN'): return o
def zapisat(p, dsl, graf='EventGraph'):
    r = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Write', json.dumps(dict(assetPath=ob(p), scope=graf, dsl=dsl))); e = str(r.get_editor_property('error') or '')
    if e: print('OSHIBKA', p, e[:1600])
    B.compile_blueprint(unreal.load_asset(p)); EAL.save_asset(p); print('GOTOV' if not e and not bad else bad, p)
