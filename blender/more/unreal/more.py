# Море в Unreal: материал M_More, модель SM_More, шум S_More и BP_More, который меняет силу волн и громкость.
# Запуск из редактора при открытом L_Korabl после blender/more/more.py. Нужны плагины ToolsetRegistry, EditorToolset, BlueprintToolsets
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender'))
exec(open(KOR+'/korabl/unreal/materialy.py', encoding='utf8').read()); MO = '/Game/NashaIgra/Korabl/More'
VOLNY = '''
struct Volny { float3 sdvig; float h, J; float2 nak;
  void schitat(float2 p, float t, float sila) {
    const float4 v[7] = { float4(.96, .28, 2300, 40), float4(.80, .60, 1400, 31), float4(.99, -.14, 890, 21), float4(.55, .835, 600, 13.5), float4(.90, -.436, 385, 8), float4(.62, .785, 235, 4.6), float4(.75, -.66, 150, 2.4) };
    sdvig = 0; h = 0; nak = 0; float jx = 1, jy = 1, jz = 0;
    [unroll] for (int i = 0; i < 7; i++) {
      float k = 6.28318/v[i].z, w = sqrt(981*k), a = v[i].w*sila*(1+.35*sin(dot(p, v[i].yx)*k*.21+t*w*.09+i*2.1)), f = k*dot(v[i].xy, p)-w*t+i*1.7, s, c; sincos(f, s, c); float q = .92*a;
      sdvig += float3(-v[i].xy*q*s, a*c); h += a*c; nak += -v[i].xy*k*a*s; jx -= k*q*v[i].x*v[i].x*c; jy -= k*q*v[i].y*v[i].y*c; jz -= k*q*v[i].x*v[i].y*c; }
    J = jx*jy-jz*jz; } } vl;
float d = UV.x*1000, gasit = smoothstep(0, 1, saturate(d/70))*lerp(.62, 1, saturate(d/500))*(1-saturate(UV.y)); float t = View.GameTime, sila = lerp(.2, 1, Shtorm);
vl.schitat(P.xy, t, sila*gasit);
'''
def custom(m, x, y, code, out, vh, dop=()):
    T = lambda k: getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT'+str(k)); c = usel(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=T(out)); ins = []; o2 = []
    for n, e in vh.items(): i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    c.set_editor_property('inputs', ins)
    for n, k in dop: o = unreal.CustomOutput(); o.set_editor_property('output_name', n); o.set_editor_property('output_type', T(k)); o2.append(o)
    c.set_editor_property('additional_outputs', o2)
    for n, e in vh.items(): assert ML.connect_material_expressions(e, '', c, n), n
    return c
def tex(m, n, t, st, y): return usel(m, unreal.MaterialExpressionTextureObjectParameter, -900, y, parameter_name=n, texture=unreal.load_asset(f'{TD}/T_{t}'), sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_'+st))
def sc(m, n, v, y): return usel(m, unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v)
def ve(m, n, v, y): return usel(m, unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=unreal.LinearColor(*v, 1))
def materyal():
    global MD; staraya = MD; MD = MO
    m = novyy('M_More'); MD = staraya; m.set_editor_property('tangent_space_normal', False)
    p = usel(m, unreal.MaterialExpressionWorldPosition, -900, -600, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); uv = usel(m, unreal.MaterialExpressionTextureCoordinate, -900, -500); sh = sc(m, 'Shtorm', .6, -400)
    w = custom(m, -300, -600, VOLNY+'return vl.sdvig;', 3, dict(P=p, UV=uv, Shtorm=sh)); assert ML.connect_material_property(w, '', P.MP_WORLD_POSITION_OFFSET)
    c = custom(m, -300, 0, VOLNY+'''
float2 W = P.xy+vl.sdvig.xy*.6;
#define RYAB(uv) (Texture2DSample(TV, TVSampler, uv).xy*2-1)
float2 r1 = RYAB(W/620+t*float2(.035, .016)), r2 = RYAB(W.yx/270-t*float2(.031, .044)), r3 = RYAB(W/118+t*float2(.09, -.05));
float2 n = vl.nak+(r1*.34+r2*.26+r3*.16)*lerp(.55, 1.15, Shtorm); Normal = normalize(float3(-n, 1));
float hh = vl.h/(sila*70);
float3 a = Texture2DSample(TPE, TPESampler, W/760+t*float2(.006, .003)+r1*.02).rgb, b = Texture2DSample(TPE, TPESampler, W.yx/330-t*float2(.011, .004)+r2*.02).rgb, g = Texture2DSample(TPE, TPESampler, W/2600+t*.002).rgb;
float greb = smoothstep(.72, .28, vl.J)*smoothstep(-.1, .9, hh), sled = saturate(hh*.45+.28)*smoothstep(.35, .95, g.b)*Shtorm;
float udar = .5+.5*sin(t*1.7+P.x*.004)*sin(t*.9+P.x*.0013), bort = exp(-pow(d/lerp(60, 170, Shtorm*udar), 1.6))*step(.5, d);
float skolko = saturate(greb*1.15+sled*.62+bort*.95+.05*Shtorm), uzor = saturate(a.r*.62+b.r*.42+a.g*.18);
float pena = smoothstep(1.02-skolko, 1.34-skolko*.95, uzor+skolko*.32)*saturate(skolko*3); pena = saturate(pena+greb*greb*.45*b.b);
float skat = saturate(dot(normalize(float3(-n, 1)), normalize(float3(-.55, .55, .35))));
float3 voda = lerp(Tsvet, Tsvet_greben, saturate(smoothstep(-.35, 1.25, hh)*.75+skat*.18)); voda = lerp(voda, Tsvet_greben*1.5, bort*.35);
Rough = lerp(.075+.05*Shtorm, .7, pena); Svet = (voda*.35+pena*.05*float3(.7, .85, 1));
return lerp(voda, float3(.7, .78, .8), pena*.9);''', 3, dict(P=p, UV=uv, Shtorm=sh, TV=tex(m, 'Ryab', 'Volny_N', 'NORMAL', -250), TPE=tex(m, 'Pena', 'Pena_M', 'MASKS', -100), Tsvet=ve(m, 'Tsvet', (.006, .02, .03), 50), Tsvet_greben=ve(m, 'Tsvet_greben', (.03, .115, .125), 250)), (('Normal', 3), ('Rough', 1), ('Svet', 3)))
    for n, q in (('return', P.MP_BASE_COLOR), ('Normal', P.MP_NORMAL), ('Rough', P.MP_ROUGHNESS), ('Svet', P.MP_EMISSIVE_COLOR)): assert ML.connect_material_property(c, n, q), n
    ML.connect_material_property(usel(m, unreal.MaterialExpressionConstant, -300, 500, r=.3), '', P.MP_SPECULAR); ML.recompile_material(m); EA.save_loaded_asset(m); print('M_More', ML.get_statistics(m).get_editor_property('num_pixel_shader_instructions')); return m
def fayly():
    m = unreal.load_asset(MO+'/M_More'); ts = []
    for f, n in (('SM_More.fbx', 'SM_More'), ('More.wav', 'S_More')):
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f'{KOR}/more/fbx/{f}', destination_path=MO, destination_name=n, automated=True, replace_existing=True, save=False).items()]
        if f.endswith('fbx'):
            o = unreal.FbxImportUI(); [o.set_editor_property(k, v) for k, v in dict(import_materials=False, import_textures=False, import_animations=False, automated_import_should_detect_type=False, import_as_skeletal=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items()]; o.static_mesh_import_data.set_editor_property('auto_generate_collision', False); t.options = o
        ts.append(t)
    AT.import_asset_tasks(ts); a = unreal.load_asset(MO+'/SM_More'); a.set_material(0, m); b = a.get_bounding_box(); print('SM_More', b.min.to_tuple(), b.max.to_tuple()); EA.save_loaded_asset(a)
    z = unreal.load_asset(MO+'/S_More'); z.set_editor_property('looping', True); EA.save_loaded_asset(z)
