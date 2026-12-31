# Вид волны, которая бьёт по герою: после удара вода растекается, редеет, уходит к борту и стекает по нему вниз.
# Запуск из редактора после blender/volna/volna.py. Меняет M_Volna, M_Bryzgi, модели, звук, DT_Volna и видимость воды в BP_Volna
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..'))
ML = unreal.MaterialEditingLibrary; EA = unreal.EditorAssetLibrary; P = unreal.MaterialProperty; V = '/Game/NashaIgra/Vyzhivanie/Volna'; TD = '/Game/NashaIgra/Korabl/Tekstury'
RASPLYV = '''
float k = smoothstep(0, 1, saturate(Udar*1.7 - 0.7*(1-v)));
float w = 0.5*sin(u*17+v*9+Vremya*1.3) + 0.5*sin(u*8-v*21+2-Vremya*.9), w2 = .5*sin(u*23+1.1)+.3*sin(u*51+4)+.2*sin(u*11);
float dalshe = min(D+230, Kray), dlina = 575;   // вода уже висит вдоль борта: волна поднялась из моря

float front = lerp(dalshe*(.86+.14*smoothstep(0, .12, Stok)), 6, pow(smoothstep(.12, .95, Stok), 1.25))*(1+.13*w2*(1-Stok*.5));
float3 f; f.y = p.y*(1+.12*Stok);
if (v > .4) { float b = (v-.4)/.6; f.x = min(lerp(-15, front, b), Kray); f.z = lerp(7, 1.6, smoothstep(0, .7, Stok))+4.5*w*(1-smoothstep(0, .6, Stok))+9*exp(-pow((b-.93)/.06, 2))*(1-smoothstep(0, .35, Stok))-6*pow(b, 8)-14*pow(1-e, .8); }
else { float b = 1-v/.4; f.x = -15-30*sqrt(b)*(1-.6*b)*(1-.6*Stok)-3*w*b; f.y *= 1+.1*w2*b; f.z = lerp(6, 1, Stok)-dlina*b; }
p = lerp(p, f, k);
return p - float3(0, (u-0.5)*100, v*100);'''
PLYONKA = '''
float y = UV.x*Shirina, b = UV.y > .4 ? (UV.y-.4)/.6 : 1-UV.y/.4; bool paluba = UV.y > .4;
float vniz = Vremya*(paluba ? 60 : 330); float2 q = paluba ? float2(y/520, (b*420+vniz)/520) : float2(y/210, (b*575-vniz)/1250);
float3 a = Texture2DSample(TPE, TPESampler, q).rgb, c = Texture2DSample(TPE, TPESampler, q*2.3+.37).rgb, d = Texture2DSample(TPE, TPESampler, float2(y/900, b*.4)).rgb;
float shum = saturate(a.b*.5+c.b*.3+d.b*.2);
'''
PENA = PLYONKA+'''
float s = UV.y*9, polosy = Texture2DSample(TPE, TPESampler, float2(y/330, s*.16-Vremya*.22)).b*.6+Texture2DSample(TPE, TPESampler, float2(y/140, s*.4-Vremya*.5)).b*.4, kruzh = Texture2DSample(TPE, TPESampler, float2(y/420, s*.22-Vremya*.12)).r;
float greb = saturate(smoothstep(.62, .95, UV.y*.85+.5*(polosy-.4))*(.45+.55*Zagib)+kruzh*.5*smoothstep(.15, .8, UV.y));
float lip = paluba ? exp(-pow((b-.93)/.09, 2))*(1-Stok) : 0, pol = saturate(a.r*lerp(1.1, .55, Stok)+c.r*.45*(1-Stok)+lip+(1-smoothstep(0, .22, Stok))*.45*smoothstep(.3, .7, shum)+(paluba ? 0 : .5*smoothstep(0, .25, Stok)*(1-Stok)-.35*(1-smoothstep(0, .2, Stok))*b));
return saturate(lerp(greb, pol, smoothstep(.35, 1, Udar)));'''
VIDNO = PLYONKA+'''
float kr = min(UV.x, 1-UV.x), bok = smoothstep(0, .16, kr-.2*(paluba ? shum : d.r*.5+a.b*.5)+.02);
float vody = paluba ? 1-smoothstep(.1, .93, Stok+.1*b*Stok) : (1-smoothstep(.42, .98, Stok))*lerp(1, .62+.5*smoothstep(.3, .6, d.b), smoothstep(.1, .3, Stok));
float o = smoothstep(0, .4, vody*1.42*bok-shum)*lerp(1, lerp(.5, 1, F), smoothstep(.05, .55, Stok));
return lerp(1, o, smoothstep(.55, 1, Udar));'''
def el(m, cls, x, y, **kw):
    e = ML.create_material_expression(m, cls, x, y); [e.set_editor_property(k, v) for k, v in kw.items()]; return e
def karta(m, n, t, st, y): return el(m, unreal.MaterialExpressionTextureObjectParameter, -1500, y, parameter_name=n, texture=unreal.load_asset(f'{TD}/T_{t}'), sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_'+st))
def vhody(m, c): return dict(zip([str(i.get_editor_property('input_name')) for i in c.get_editor_property('inputs')], ML.get_inputs_for_material_expression(m, c)))
def svoy(m, x, y, code, tip, vh):
    c = el(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=tip); ins = []
    for n in vh: i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    c.set_editor_property('inputs', ins)
    for n, e in vh.items(): assert ML.connect_material_expressions(e, '', c, n), n
    return c
def materialy():
    F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3
    m = unreal.load_asset(V+'/M_Volna'); cvet = ML.get_material_property_input_node(m, P.MP_BASE_COLOR); tr = ML.get_material_property_input_node(m, P.MP_WORLD_POSITION_OFFSET); forma = ML.get_inputs_for_material_expression(m, tr)[0]; nrm = ML.get_material_property_input_node(m, P.MP_NORMAL)
    star = [cvet, nrm]+[ML.get_material_property_input_node(m, q) for q in (P.MP_ROUGHNESS, P.MP_EMISSIVE_COLOR, P.MP_OPACITY_MASK)]+[e for e in ML.get_material_expressions(m) if isinstance(e, unreal.MaterialExpressionTextureObjectParameter) or (isinstance(e, unreal.MaterialExpressionCustom) and 'kruzh' in e.get_editor_property('code')) or (isinstance(e, unreal.MaterialExpressionCustom) and 'float vody' in e.get_editor_property('code'))]
    k = forma.get_editor_property('code'); i = k.find('float k = smoothstep'); assert i > 0; forma.set_editor_property('code', k[:i]+RASPLYV.lstrip())
    vf = vhody(m, forma); v0 = vhody(m, cvet); tp = karta(m, 'Pena', 'Pena_M', 'MASKS', 900); tv = karta(m, 'Ryab', 'Volny_N', 'NORMAL', 1100); ob = {n: vf[n] for n in ('UV', 'Udar', 'Stok', 'Shirina', 'Vremya')}
    pena = svoy(m, -900, 900, PENA, F1, dict(ob, Zagib=vf['Zagib'], TPE=tp)); vid = svoy(m, -600, 1100, VIDNO, F1, dict(ob, F=pena, TPE=tp))
    c = svoy(m, -300, 700, 'float3 w = lerp(float3(.006, .024, .034), float3(.035, .15, .165), saturate(UV.y*1.1)*(1-.45*Stok)); return lerp(w, float3(.72, .8, .83), F);', F3, dict(UV=vf['UV'], F=pena, Stok=vf['Stok']))
    vn = vhody(m, nrm); n = svoy(m, -300, 1300, '''float3 n = normalize(cross(ddy(P), ddx(P))); n = dot(n, C) < 0 ? -n : n; float2 q = P.xy+P.z*float2(.6, .8), r = (Texture2DSample(TV, TVSampler, q/310+Vremya*float2(.05, .09)).xy+Texture2DSample(TV, TVSampler, q.yx/120-Vremya*float2(.12, .04)).xy)-1; return normalize(n+float3(r*.55, 0));''', F3, dict(P=vn['P'], C=vn['C'], TV=tv, Vremya=vf['Vremya']))
    sh = svoy(m, 0, 800, 'return lerp(.09, .7, F);', F1, dict(F=pena)); sv = svoy(m, 0, 900, 'return C*.3;', F3, dict(C=c)); d = el(m, unreal.MaterialExpressionMaterialFunctionCall, -300, 1500); d.set_material_function(unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); assert ML.connect_material_expressions(vid, '', d, 'Alpha Threshold') or ML.connect_material_expressions(vid, '', d, '')
    for e, q in ((c, P.MP_BASE_COLOR), (n, P.MP_NORMAL), (sh, P.MP_ROUGHNESS), (sv, P.MP_EMISSIVE_COLOR), (d, P.MP_OPACITY_MASK)): assert ML.connect_material_property(e, '', q), q
    for e in set(x for x in star if x): ML.delete_material_expression(m, e)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value', .5); ML.recompile_material(m); EA.save_loaded_asset(m); print('M_Volna', ML.get_statistics(m).get_editor_property('num_pixel_shader_instructions'))
    m = unreal.load_asset(V+'/M_Bryzgi'); c = ML.get_inputs_for_material_expression(m, ML.get_material_property_input_node(m, P.MP_WORLD_POSITION_OFFSET))[0]; k = c.get_editor_property('code').replace('step(0, p.z + 1)', 'step(0, p.z + 1 + (p.x < 0 ? 590 : 0))'); assert '590' in k; c.set_editor_property('code', k); ML.recompile_material(m); EA.save_loaded_asset(m)
def fayly():
    ts = []
    for f, n in (('SM_Volna.fbx', 'SM_Volna'), ('SM_Bryzgi.fbx', 'SM_Bryzgi'), ('Volna.wav', 'S_Volna'), ('Volna_podkhod.wav', 'S_Volna_podkhod')):
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f'{KOR}/blender/volna/fbx/{f}', destination_path=V, destination_name=n, automated=True, replace_existing=True, save=False).items()]
        if f.endswith('fbx'):
            o = unreal.FbxImportUI(); [o.set_editor_property(k, v) for k, v in dict(import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items()]; o.static_mesh_import_data.set_editor_property('auto_generate_collision', False); t.options = o
        ts.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
    for n, q in (('SM_Volna', 'M_Volna'), ('SM_Bryzgi', 'M_Bryzgi')): a = unreal.load_asset(f'{V}/{n}'); a.set_material(0, unreal.load_asset(f'{V}/{q}')); EA.save_loaded_asset(a)
    for n in ('S_Volna', 'S_Volna_podkhod'): EA.save_loaded_asset(unreal.load_asset(f'{V}/{n}'))
def vidimost():
    "Если волна уже накрыла героя, вода не пропадает разом, когда он заходит внутрь"
    import json
    p = '/Game/NashaIgra/Vyzhivanie/BP_Volna'; o = p+'.BP_Volna'; T = lambda f, **a: unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', f, json.dumps(dict(assetPath=o, scope='Kadr', **a)))
    s = json.loads(T('Read').get_editor_property('value'))['returnValue']['dsl']; a = '(`self.Voda`) (and _returnvalue_5 (> _returnvalue 0.0)) false)'
    if a in s:
        r = T('Write', dsl=s.replace(a, '(`self.Voda`) (and (or _returnvalue_5 (and (`self.Udarila`) (`self.Geroy_mokryy`))) (> _returnvalue 0.0)) false)')); print(str(r.get_editor_property('error'))[:800])
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(p)); EA.save_asset(p); print('vidimost', 'Geroy_mokryy`)))' in T('Read').get_editor_property('value'))
