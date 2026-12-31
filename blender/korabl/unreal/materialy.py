# Материалы корабля в Unreal: загружает blender/korabl/tekstury и собирает M_Korabl. Запуск из редактора: py <путь к файлу>
# Картинки ложатся по миру, поэтому развёртка моделям не нужна, а рисунок на соседних деталях не рвётся.
import unreal, os
ROOT = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'tekstury'))
TD, MD, OLD = '/Game/NashaIgra/Korabl/Tekstury', '/Game/NashaIgra/Korabl/Materialy', '/Game/NashaIgra/Urovni/Materialy/MI_Korabl_'
AT = unreal.AssetToolsHelpers.get_asset_tools(); EA = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty
def zagruzit(names=None):
    ts = []
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith('.png') or (names and f[2:-6] not in names): continue
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=os.path.join(ROOT, f), destination_path=TD, automated=True, replace_existing=True, save=False).items()]; ts.append(t)
    AT.import_asset_tasks(ts)
    for t in ts:
        n = os.path.basename(t.filename)[:-4]; a = unreal.load_asset(f'{TD}/{n}'); k = n[-1]
        a.set_editor_property('srgb', k == 'C'); a.set_editor_property('compression_settings', {'C': unreal.TextureCompressionSettings.TC_DEFAULT, 'N': unreal.TextureCompressionSettings.TC_NORMALMAP, 'M': unreal.TextureCompressionSettings.TC_MASKS}[k])
        a.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD); a.set_editor_property('virtual_texture_streaming', False); EA.save_loaded_asset(a)
    print('zagruzheno', len(ts))
HLSL = '''
float3 W = LWCToFloat(GetWorldPosition(Parameters)); float3 an = abs(N); float3 w = pow(an, 6); w /= w.x+w.y+w.z;
float3 gx = ddx(W), gy = ddy(W); float s = 1/Masshtab; float3 c = 0, m = 0, d = 0;
#define PROJ(k, UV, GX, GY, DIR) if (k > .02) { float2 uv = (UV)*s, a = (GX)*s, b = (GY)*s; c += k*Texture2DSampleGrad(TC, TCSampler, uv, a, b).rgb; m += k*Texture2DSampleGrad(TM, TMSampler, uv, a, b).rgb; float2 n = Texture2DSampleGrad(TN, TNSampler, uv, a, b).xy*2-1; n /= sqrt(saturate(1-dot(n, n))+.05); d += k*(DIR); }
PROJ(w.z, W.xy, gx.xy, gy.xy, float3(n, 0))
if (Vdol > .5) {
PROJ(w.x, W.zy, gx.zy, gy.zy, float3(0, n.y, n.x))
PROJ(w.y, W.zx, gx.zx, gy.zx, float3(n.y, 0, n.x)) } else {
PROJ(w.x, float2(W.y, -W.z), float2(gx.y, -gx.z), float2(gy.y, -gy.z), float3(0, n.x, -n.y))
PROJ(w.y, float2(W.x, -W.z), float2(gx.x, -gx.z), float2(gy.x, -gy.z), float3(n.x, 0, -n.y)) }
float2 pu = an.z > .6 ? W.xy : (an.x > an.y ? W.yz : W.xz); float3 p = Texture2DSampleGrad(TP, TPSampler, pu/870, (an.z > .6 ? gx.xy : (an.x > an.y ? gx.yz : gx.xz))/870, (an.z > .6 ? gy.xy : (an.x > an.y ? gy.yz : gy.xz))/870).rgb;
float3 col = c*2.5*Tsvet*(1+(p.r-.5)*Pyatna); col *= lerp(1, float3(.72, .64, .55), smoothstep(.35, 1, p.b)*Gryaz*.6);
float r = saturate(lerp(.5, m.g, .9)*Sherokhovatost); float met = Metallichnost;
float f = m.b+(p.r-.5)*.16, q = 1-Iznos; float rzh = smoothstep(q-.09, q, f), sk = smoothstep(q-.006, q+.006, f);
col = lerp(col, col*float3(.62, .36, .22), rzh*.55); col = lerp(col, Tsvet_pod*(.7+c*.8), sk); r = lerp(r, .55+.3*(m.g-.4), sk); met = lerp(met, Metall_pod, sk); d = lerp(d, d*.6, sk);
float up = saturate(N.z*4-3), luzha = smoothstep(.98-Vlazhnost, 1.1-Vlazhnost, p.g)*up*step(.001, Vlazhnost); float syro = saturate(Vlazhnost*1.4)*lerp(.6, 1, up);
col *= lerp(1, .62, max(luzha, syro*.8)); r = lerp(r*lerp(1, .55, syro), .05, luzha); d *= 1-luzha*.93;
Normal = normalize(N+d*Relef); Rough = clamp(r, .04, 1); Met = met; AO = lerp(1, m.r, .85*(1-luzha*.7));
return saturate(col);
'''
def usel(m, cls, x, y, **k):
    e = ML.create_material_expression(m, cls, x, y); [e.set_editor_property(a, b) for a, b in k.items()]; return e
def novyy(name):
    p = f'{MD}/{name}'
    if EA.does_asset_exist(p): m = unreal.load_asset(p); ML.delete_all_material_expressions(m); return m
    return AT.create_asset(name, MD, unreal.Material, unreal.MaterialFactoryNew())
def steny_mpc():
    "MPC_Steny: где комната героя и куда смотрит камера, пишет BP_Komnaty. Vidno_*: насколько видны стены, 0 совсем не видны, 1 сплошные. Vidno_verkh: какая доля дымки остаётся у верха стены, внизу она гуще"
    p = f'{MD}/MPC_Steny'; c = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MPC_Steny', MD, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
    def dop(sv, cls, znach):
        v = list(c.get_editor_property(sv)); est = [str(q.get_editor_property('parameter_name')) for q in v]
        for n, z in znach.items():
            if n not in est: q = cls(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', z); v.append(q)
            elif cls == unreal.CollectionScalarParameter: v[est.index(n)].set_editor_property('default_value', z)
        c.set_editor_property(sv, v)
    L = unreal.LinearColor; dop('vector_parameters', unreal.CollectionVectorParameter, dict(Komnata=L(0, 0, 0, 0), Prezhnyaya=L(0, 0, 0, 0), Kamera=L(.7, -.7, 1, 0), Geroy=L(0, 0, -99999, 0), Koridory=L(0, 0, 0, 0), Tsvet_dymki=L(.05, .065, .08, 1)))
    dop('scalar_parameters', unreal.CollectionScalarParameter, dict(Vidno_blizhnie=.38, Vidno_iz_koridora=.55, Vidno_pered_geroem=.13, Vidno_verkh=.45)); EA.save_loaded_asset(c); return c
STENY = ('Stena', 'Stena_belaya', 'Latun_okna', 'Plastik_kabinki')      # эти материалы становятся полупрозрачными
STENY_HLSL = """float2 F = Kamera.xy; float4 K[2] = { Komnata, Prezhnyaya }; float2 o[2]; float kor[2] = { Koridory.x, Koridory.y }; float h = P.z-340*floor(P.z/340);
for (int i = 0; i < 2; i++) { float4 k = K[i], r = float4(k.x-P.x, k.y-P.y, P.x-k.z, P.y-k.w), u = step(-20, r)*step(r, 20)*smoothstep(.1, .5, float4(-F.x, -F.y, F.x, F.y));
float2 kray = lerp(1, smoothstep(0, min(220, .5*(k.zw-k.xy)+1), F > 0 ? P.xy-k.xy : k.zw-P.xy), smoothstep(.1, .5, abs(F)));      // к камере стена растворяется
float dal = step(max(max(r.x, r.y), max(r.z, r.w)), 20)*max(max(u.x, u.z)*kray.y, max(u.y, u.w)*kray.x)*smoothstep(318, 190, h); o[i] = float2(dal*(1-kor[i]), dal*kor[i]); }
float2 a = lerp(o[1], o[0], smoothstep(0, 1, Kamera.z));       // x: сплошная, y: дальняя стена коридора
float2 d = P.xy-Geroy.xy; float vper = -dot(d, F), bok = abs(d.x*F.y-d.y*F.x), pered = smoothstep(-20, 10, vper)*smoothstep(700, 500, vper)*step(abs(P.z-Geroy.z), 260);
float splosh = lerp(1, lerp(a.x, 1-pered*smoothstep(150, 105, bok), Vokrug_geroya), smoothstep(0, 1, Kamera.w));
"""      # splosh: 1 обычная стена, 0 полупрозрачная. Сплошные дальние стены комнаты героя, к краям и кверху они плавно тают. Остальные полупрозрачные. Vokrug_geroya = 1: полупрозрачно только то, что между героем и камерой
def vhody_sten(m, y):
    kp = lambda n, i: usel(m, unreal.MaterialExpressionCollectionParameter, -900, y+i*90, collection=steny_mpc(), parameter_name=n)
    return dict(P=usel(m, unreal.MaterialExpressionWorldPosition, -900, y-90), Vokrug_geroya=usel(m, unreal.MaterialExpressionScalarParameter, -900, y-180, parameter_name='Vokrug_geroya', default_value=0), **{n: kp(n, i) for i, n in enumerate(('Komnata', 'Prezhnyaya', 'Kamera', 'Geroy', 'Koridory'))}), kp
def dymka():
    "M_Stena_dymka: ровная полупрозрачная стена поверх M_Korabl_stena, там где та спрятана. Ставится как Overlay Material. Данные компонента 0: 1 стена вдоль X, 2 вдоль Y, торцы таких кусков не рисуются. 1 и 2: где стена начинается и кончается, к этим краям дымка тает"
    m = novyy('M_Stena_dymka'); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); m.set_editor_property('tangent_space_normal', False)
    vh, kp = vhody_sten(m, 600); N = usel(m, unreal.MaterialExpressionVertexNormalWS, -900, 300); os_, ot, do = (usel(m, unreal.MaterialExpressionScalarParameter, -1100, 200+i*90, parameter_name=n, default_value=0, use_custom_primitive_data=True, primitive_data_index=i) for i, n in enumerate(('Os', 'Ot', 'Do')))
    o = svoy_uzel(m, STENY_HLSL+"""float3 n = abs(N); float verh = step(.5, N.z), vis = lerp(1.5, Verkh, smoothstep(0, 318, h))*lerp(1, .55, smoothstep(600, 2000, length(d)));
float t = lerp(Blizhnie, Iz_koridora, a.y); t = lerp(t, Pered_geroem, pered*smoothstep(260, 40, bok)*(1-Vokrug_geroya)); t *= lerp(vis, 1-verh, Vokrug_geroya);
float q = Os < 1.5 ? P.x : P.y, sh = clamp(.45*(Do-Ot), 1, 90); if (Do > Ot) t *= smoothstep(0, sh, q-Ot)*smoothstep(0, sh, Do-q);
t *= 1-step(.5, Os)*step(Os, 1.5)*step(.5, n.x)-step(1.5, Os)*step(.5, n.y); return saturate(t*(1-splosh));""", 1, dict(vh, N=N, Os=os_, Ot=ot, Do=do, Blizhnie=kp('Vidno_blizhnie', 6), Iz_koridora=kp('Vidno_iz_koridora', 7), Pered_geroem=kp('Vidno_pered_geroem', 8), Verkh=kp('Vidno_verkh', 9)), y=500)
    c = svoy_uzel(m, 'float3 n = abs(N); float2 q = (n.z > .5 ? P.xy : (n.x > n.y ? float2(P.y, -P.z) : float2(P.x, -P.z)))/300; return Tsvet_dymki.rgb*(.55+1.5*Texture2DSample(T, TSampler, q).g);', 3, dict(P=vh['P'], N=N, Tsvet_dymki=kp('Tsvet_dymki', 10), T=usel(m, unreal.MaterialExpressionTextureObjectParameter, -900, 100, parameter_name='Kartinka', texture=unreal.load_asset(f'{TD}/T_Stal_C'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)), y=0)
    assert ML.connect_material_property(o, '', P.MP_OPACITY) and ML.connect_material_property(c, '', P.MP_EMISSIVE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m)
    for n, v in (('Dymka', 0.), ('Dymka_kabinok', 1.)): instans(n, 'M_Stena_dymka'); i = unreal.load_asset(OLD+n); ML.set_material_instance_scalar_parameter_value(i, 'Vokrug_geroya', v); ML.update_material_instance(i); EA.save_loaded_asset(i)
def glavnyy(imya='M_Korabl'):
    m = novyy(imya); m.set_editor_property('tangent_space_normal', False)
    c = usel(m, unreal.MaterialExpressionCustom, -300, 0, code=HLSL, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description='Рисунок по миру'); ins = []
    def vhod(n, e): i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append((i, e))
    vhod('N', usel(m, unreal.MaterialExpressionVertexNormalWS, -900, -500))
    for i, (n, t, st) in enumerate((('TC', 'Kraska_C', 'COLOR'), ('TN', 'Kraska_N', 'NORMAL'), ('TM', 'Kraska_M', 'MASKS'), ('TP', 'Pyatna_M', 'MASKS'))):
        vhod(n, usel(m, unreal.MaterialExpressionTextureObjectParameter, -900, -380+i*130, parameter_name={'TC': 'Kartinka', 'TN': 'Relef_kartinka', 'TM': 'Maska', 'TP': 'Obshchie_pyatna'}[n], texture=unreal.load_asset(f'{TD}/T_{t}'), sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_'+st)))
    vhod('Tsvet', usel(m, unreal.MaterialExpressionVectorParameter, -900, 180, parameter_name='Tsvet', default_value=unreal.LinearColor(.5, .5, .5, 1))); vhod('Tsvet_pod', usel(m, unreal.MaterialExpressionVectorParameter, -900, 340, parameter_name='Tsvet_pod', default_value=unreal.LinearColor(.2, .11, .07, 1)))
    for i, (n, v) in enumerate(dict(Masshtab=300, Relef=1, Sherokhovatost=1, Metallichnost=0, Metall_pod=.5, Iznos=0, Vlazhnost=0, Pyatna=.3, Gryaz=.5, Vdol=0).items()): vhod(n, usel(m, unreal.MaterialExpressionScalarParameter, -620, -500+i*90, parameter_name=n, default_value=v))
    c.set_editor_property('inputs', [i for i, _ in ins]); out = []
    for n, t in (('Normal', 'FLOAT3'), ('Rough', 'FLOAT1'), ('Met', 'FLOAT1'), ('AO', 'FLOAT1')): o = unreal.CustomOutput(); o.set_editor_property('output_name', n); o.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, 'CMOT_'+t)); out.append(o)
    c.set_editor_property('additional_outputs', out)
    for i, e in ins: assert ML.connect_material_expressions(e, '', c, str(i.get_editor_property('input_name'))), i
    for n, p in (('return', P.MP_BASE_COLOR), ('Normal', P.MP_NORMAL), ('Rough', P.MP_ROUGHNESS), ('Met', P.MP_METALLIC), ('AO', P.MP_AMBIENT_OCCLUSION)): assert ML.connect_material_property(c, n, p), n
    if imya == 'M_Korabl_stena':
        m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value', .5); o = svoy_uzel(m, STENY_HLSL+'return splosh;', 1, vhody_sten(m, 900)[0], y=900)
        d = usel(m, unreal.MaterialExpressionMaterialFunctionCall, -150, 900); d.set_material_function(unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); assert ML.connect_material_expressions(o, '', d, 'Alpha Threshold') or ML.connect_material_expressions(o, '', d, ''); t = usel(m, unreal.MaterialExpressionShadowReplace, 100, 900)      # тень без сетки: стена либо закрывает свет, либо нет
        assert ML.connect_material_expressions(d, '', t, 'Default') and ML.connect_material_expressions(o, '', t, 'Shadow') and ML.connect_material_property(t, '', P.MP_OPACITY_MASK)
    ML.recompile_material(m); EA.save_loaded_asset(m); print(imya, ML.get_statistics(m).get_editor_property('num_pixel_shader_instructions')); return m
def svetyashchiy():
    m = novyy('M_Korabl_svet'); a = usel(m, unreal.MaterialExpressionVectorParameter, -500, 0, parameter_name='Tsvet', default_value=unreal.LinearColor(1, .8, .5, 1)); b = usel(m, unreal.MaterialExpressionScalarParameter, -500, 200, parameter_name='Yarkost', default_value=6)
    x = usel(m, unreal.MaterialExpressionMultiply, -250, 50); ML.connect_material_expressions(a, '', x, 'A'); ML.connect_material_expressions(b, '', x, 'B'); ML.connect_material_property(x, '', P.MP_EMISSIVE_COLOR); ML.connect_material_property(a, '', P.MP_BASE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m); return m
def okno():
    "Окна надстройки: иней по краям и тёплый свет изнутри. Обычное стекло без света"
    m = novyy('M_Korabl_steklo')
    c = usel(m, unreal.MaterialExpressionCustom, -300, 0, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code="""float3 W = LWCToFloat(GetWorldPosition(Parameters)); float3 an = abs(N); float2 uv = (an.z > .7 ? W.xy : (an.x > an.y ? float2(W.y, -W.z) : float2(W.x, -W.z)))/85;
float3 i = Texture2DSample(TI, TISampler, uv).rgb; float k = saturate(i.r*1.6+(i.g-.42)*.7)*Iney; Svet = Tsvet_sveta*Yarkost*(1-k*.55)*(.55+.9*i.g); Rough = lerp(.12, .75, k); return lerp(Tsvet, float3(.62, .7, .76), k*.8);"""); ins = []
    def vhod(n, e): i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append((i, e))
    vhod('N', usel(m, unreal.MaterialExpressionVertexNormalWS, -800, -300)); vhod('TI', usel(m, unreal.MaterialExpressionTextureObjectParameter, -800, -150, parameter_name='Uzor_ineya', texture=unreal.load_asset(f'{TD}/T_Iney_M'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))
    vhod('Tsvet', usel(m, unreal.MaterialExpressionVectorParameter, -800, 50, parameter_name='Tsvet', default_value=unreal.LinearColor(.02, .04, .06, 1))); vhod('Tsvet_sveta', usel(m, unreal.MaterialExpressionVectorParameter, -800, 250, parameter_name='Tsvet_sveta', default_value=unreal.LinearColor(1, .55, .2, 1)))
    vhod('Yarkost', usel(m, unreal.MaterialExpressionScalarParameter, -800, 450, parameter_name='Yarkost', default_value=0)); vhod('Iney', usel(m, unreal.MaterialExpressionScalarParameter, -800, 550, parameter_name='Iney', default_value=1))
    c.set_editor_property('inputs', [i for i, _ in ins]); out = []
    for n, t in (('Svet', 'FLOAT3'), ('Rough', 'FLOAT1')): o = unreal.CustomOutput(); o.set_editor_property('output_name', n); o.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, 'CMOT_'+t)); out.append(o)
    c.set_editor_property('additional_outputs', out)
    for i, e in ins: assert ML.connect_material_expressions(e, '', c, str(i.get_editor_property('input_name'))), i
    for n, p in (('return', P.MP_BASE_COLOR), ('Svet', P.MP_EMISSIVE_COLOR), ('Rough', P.MP_ROUGHNESS)): assert ML.connect_material_property(c, n, p), n
    ML.recompile_material(m); EA.save_loaded_asset(m)
def osobye():
    "Стекло, окна, экраны и лампы"
    def inst(n, parent, vec={}, num={}):
        p = OLD+n
        i = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MI_Korabl_'+n, OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        c = ML.get_material_instance_vector_parameter_value(i, 'Tsvet'); ML.set_material_instance_parent(i, unreal.load_asset(f'{MD}/{parent}')); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', c)
        for a, b in vec.items(): ML.set_material_instance_vector_parameter_value(i, a, unreal.LinearColor(*b, 1))
        for a, b in num.items(): ML.set_material_instance_scalar_parameter_value(i, a, b)
        ML.update_material_instance(i); EA.save_loaded_asset(i); return i
    inst('Steklo', 'M_Korabl_steklo', num=dict(Iney=.25)); ok = inst('Okno', 'M_Korabl_steklo', dict(Tsvet=(.02, .04, .06)), dict(Yarkost=.42, Iney=1))
    inst('Lampa', 'M_Korabl_svet', dict(Tsvet=(1, .62, .28)), dict(Yarkost=9)); inst('Lampa_zel', 'M_Korabl_svet', dict(Tsvet=(.15, 1, .3)), dict(Yarkost=5)); inst('Ekran', 'M_Korabl_svet', num=dict(Yarkost=1.1))
    for s in ('Nadstroyka_niz', 'Nadstroyka_verkh', 'Rubka_niz', 'Rubka_verkh'):
        m = unreal.load_asset('/Game/NashaIgra/Korabl/Modeli/SM_'+s)
        for k, x in enumerate(m.static_materials):
            if x.material_interface and x.material_interface.get_name() == 'MI_Korabl_Steklo': m.set_material(k, ok)
        EA.save_loaded_asset(m)
def luch():
    "M_Luch: видимый столб света под лампой с пылью."
    def prozrachnyy(n, blend): m = novyy(n); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', blend); return m
    m = prozrachnyy('M_Luch', unreal.BlendMode.BLEND_ADDITIVE); vh = dict(Tsvet=usel(m, unreal.MaterialExpressionVectorParameter, -900, 0, parameter_name='Tsvet', default_value=unreal.LinearColor(1, .62, .3, 1)), Yarkost=usel(m, unreal.MaterialExpressionScalarParameter, -900, 200, parameter_name='Yarkost', default_value=.1),
        N=usel(m, unreal.MaterialExpressionVertexNormalWS, -900, 300), V=usel(m, unreal.MaterialExpressionCameraVectorWS, -900, 400), P=usel(m, unreal.MaterialExpressionWorldPosition, -900, 500), O=usel(m, unreal.MaterialExpressionObjectPositionWS, -900, 600), T=usel(m, unreal.MaterialExpressionTextureObjectParameter, -900, 700, parameter_name='Dym', texture=unreal.load_asset(f'{TD}/T_Pyatna_M'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))
    c = usel(m, unreal.MaterialExpressionCustom, -400, 0, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code='''
float t = View.GameTime, h = saturate((O.z+124-P.z)/272); float3 n = normalize(N), v = normalize(V); float2 g = normalize(n.xy+1e-4), w = normalize(v.xy+1e-4);
float kr = pow(abs(dot(g, w)), 1.7), dal = pow(1-h, 1.35)*smoothstep(0, .05, h);
float2 q = float2(dot(P.xy, float2(-w.y, w.x)), P.z);
float d1 = Texture2DSample(T, TSampler, q/420+t*float2(.006, -.009)).r, d2 = Texture2DSample(T, TSampler, q/170-t*float2(.013, .007)).b;
float2 z = q/9+float2(t*.22, t*.16+sin(t*.3)); float2 i = floor(z), f = frac(z)-.5; float r = frac(sin(dot(i, float2(127.1, 311.7)))*43758.5); float pyl = smoothstep(.13, .02, length(f-float2(r-.5, frac(r*17)-.5)*.6))*step(.9, r)*(.5+.5*sin(t*1.3+r*80));
return Tsvet*Yarkost*kr*dal*(.45+.75*d1*(.5+d2)+pyl*2.2);'''); ins = []
    for k in vh: i = unreal.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
    c.set_editor_property('inputs', ins)
    for k, e in vh.items(): assert ML.connect_material_expressions(e, '', c, k), k
    ML.connect_material_property(c, '', P.MP_EMISSIVE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m)
    for n, r in (('Luch', 'M_Luch'),): instans(n, r)
def instans(n, r):
    p = OLD+n; i = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MI_Korabl_'+n, OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, unreal.load_asset(f'{MD}/{r}')); EA.save_loaded_asset(i)
def svoy_uzel(m, code, tip, vh, x=-400, y=0):
    c = usel(m, unreal.MaterialExpressionCustom, x, y, code=code, output_type=getattr(unreal.CustomMaterialOutputType, f'CMOT_FLOAT{tip}')); ins = []
    for k in vh: i = unreal.CustomInput(); i.set_editor_property('input_name', k); ins.append(i)
    c.set_editor_property('inputs', ins)
    for k, e in vh.items(): assert ML.connect_material_expressions(e, '', c, k), k
    return c
def mestnoe(m, y):
    "Точка в координатах самой модели"
    t = usel(m, unreal.MaterialExpressionTransformPosition, -700, y, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL); assert ML.connect_material_expressions(usel(m, unreal.MaterialExpressionWorldPosition, -900, y), '', t, ''); return t
def okna_i_kryshi():
    "M_Krysha: перекрытие над закрытой комнатой, Zakryto 0..1. M_Steklo_okna: прозрачное окно. M_Luch_okna: свет из окна"
    sc = lambda m, n, v, y: usel(m, unreal.MaterialExpressionScalarParameter, -900, y, parameter_name=n, default_value=v); ve = lambda m, n, v, y: usel(m, unreal.MaterialExpressionVectorParameter, -900, y, parameter_name=n, default_value=unreal.LinearColor(*v))
    tx = lambda m, n, st, y: usel(m, unreal.MaterialExpressionTextureObjectParameter, -900, y, parameter_name=n, texture=unreal.load_asset(f'{TD}/T_{n}'), sampler_type=getattr(unreal.MaterialSamplerType, 'SAMPLERTYPE_'+st))
    m = novyy('M_Krysha'); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('tangent_space_normal', False); w = usel(m, unreal.MaterialExpressionWorldPosition, -900, -600); g = usel(m, unreal.MaterialExpressionVertexNormalWS, -900, -500)
    c = svoy_uzel(m, '''float2 q = P.xy/300; float3 a = Texture2DSample(TC, TCSampler, q).rgb/.4; float2 s = abs(frac(P.xy/100)-.5)*100; float shov = smoothstep(48.2, 49.4, max(s.x, s.y)); return a*Tsvet*(1-.5*shov);''', 3, dict(P=w, TC=tx(m, 'Beton_C', 'COLOR', -300), Tsvet=ve(m, 'Tsvet', (.62, .6, .56, 1), -100)))
    n = svoy_uzel(m, 'float2 a = Texture2DSample(TN, TNSampler, P.xy/300).xy*2-1; return N.z > .5 ? normalize(float3(a, 1)) : N;', 3, dict(P=w, N=g, TN=tx(m, 'Beton_N', 'NORMAL', -200)), y=200)
    o = sc(m, 'Zakryto', 0, 600)
    d = usel(m, unreal.MaterialExpressionMaterialFunctionCall, -150, 400); d.set_material_function(unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); assert ML.connect_material_expressions(o, '', d, 'Alpha Threshold') or ML.connect_material_expressions(o, '', d, '')
    for e, q in ((c, P.MP_BASE_COLOR), (n, P.MP_NORMAL), (usel(m, unreal.MaterialExpressionConstant, -150, 600, r=.85), P.MP_ROUGHNESS), (d, P.MP_OPACITY_MASK)): assert ML.connect_material_property(e, '', q), q
    m.set_editor_property('opacity_mask_clip_value', .5); ML.recompile_material(m); EA.save_loaded_asset(m)
    def pr(n, blend): m = novyy(n); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', blend); m.set_editor_property('two_sided', True); return m
    m = pr('M_Steklo_okna', unreal.BlendMode.BLEND_TRANSLUCENT); L = mestnoe(m, 0); t = tx(m, 'Iney_M', 'MASKS', 200)
    o = svoy_uzel(m, 'float2 q = float2(L.x, L.z-92); float r = length(q)/31; float i = Texture2DSample(T, TSampler, q/90+.3).r; float kr = smoothstep(.78, 1.05, r+(i-.5)*.3); float blik = smoothstep(.09, .02, abs(dot(q/31, float2(.7, .7))-.28))*.1; return saturate(.015+kr*(.15+.4*i)+blik*.6);', 1, dict(L=L, T=t))
    assert ML.connect_material_property(o, '', P.MP_OPACITY); ML.connect_material_property(usel(m, unreal.MaterialExpressionConstant3Vector, -400, 300, constant=unreal.LinearColor(.34, .43, .5, 1)), '', P.MP_EMISSIVE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m)
    m = pr('M_Luch_okna', unreal.BlendMode.BLEND_ADDITIVE); m.set_editor_property('two_sided', False); L = mestnoe(m, 0)
    o = svoy_uzel(m, '''float h = saturate(L.x/300), t = View.GameTime; float kr = pow(saturate(abs(dot(normalize(N), normalize(V)))), 1.5); float ten = 1; float3 lu = float3(-.2068, .6364, -.7431), lyudi[2] = { Geroy.xyz, Ryadom.xyz };
for (int i = 0; i < 2; i++) { float s = clamp(dot(P.xy-lyudi[i].xy, lu.xy)/dot(lu.xy, lu.xy), 0, L.x); float3 q = P-lu*s-lyudi[i]; ten *= 1-smoothstep(38, 20, length(q.xy))*smoothstep(100, 80, abs(q.z)); }
float d = Texture2DSample(T, TSampler, float2(L.x/500-t*.008, dot(P, float3(.5, .5, .7))/260)).r; return Tsvet*Yarkost*kr*ten*pow(1-h, 1.2)*smoothstep(.05, .22, h)*(.4+.9*d);''', 3, dict(L=L, P=usel(m, unreal.MaterialExpressionWorldPosition, -900, 100), N=usel(m, unreal.MaterialExpressionVertexNormalWS, -900, 200), V=usel(m, unreal.MaterialExpressionCameraVectorWS, -900, 300), T=tx(m, 'Pyatna_M', 'MASKS', 400), Tsvet=usel(m, unreal.MaterialExpressionCollectionParameter, -900, 500, collection=sutki_mpc(), parameter_name='Tsvet_okna'), Geroy=usel(m, unreal.MaterialExpressionCollectionParameter, -900, 800, collection=sutki_mpc(), parameter_name='Geroy'), Ryadom=usel(m, unreal.MaterialExpressionCollectionParameter, -900, 900, collection=sutki_mpc(), parameter_name='Ryadom'), Yarkost=sc(m, 'Yarkost', .2, 700)))
    assert ML.connect_material_property(o, '', P.MP_EMISSIVE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m)
    instans('Steklo_okna', 'M_Steklo_okna'); instans('Luch_okna', 'M_Luch_okna')
def sutki_mpc():
    "MPC_Sutki: цвет света из окон, его по часам меняет BP_Sutki"
    p = f'{MD}/MPC_Sutki'
    if not EA.does_asset_exist(p):
        c = AT.create_asset('MPC_Sutki', MD, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); q = unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name', 'Tsvet_okna'); q.set_editor_property('default_value', unreal.LinearColor(.5, .74, 1, 1)); c.set_editor_property('vector_parameters', [q]); EA.save_loaded_asset(c)
    c = unreal.load_asset(p); v = list(c.get_editor_property('vector_parameters')); est = [str(q.get_editor_property('parameter_name')) for q in v]
    for n in ('Geroy', 'Ryadom'):                                              # где стоят герой и ближайший человек: столб света за ними обрывается
        if n not in est: q = unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', unreal.LinearColor(0, 0, -99999, 1)); v.append(q)
    if len(v) != len(est): c.set_editor_property('vector_parameters', v); EA.save_loaded_asset(c)
    return c
def flag_i_risunki():
    "M_Flag: полотнище на ветру, древко в x=0. M_Risunok: краска и фломастер на стене, картинки из blender/risunki/png"
    m = novyy('M_Flag'); m.set_editor_property('two_sided', True); m.set_editor_property('tangent_space_normal', False); L = mestnoe(m, 0)
    for e in ML.get_material_expressions(m) if hasattr(ML, 'get_material_expressions') else []:
        if isinstance(e, unreal.MaterialExpressionWorldPosition): e.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    veter = usel(m, unreal.MaterialExpressionScalarParameter, -900, 300, parameter_name='Veter', default_value=1.0)
    o = svoy_uzel(m, '''float t = View.GameTime, h = saturate(L.x/210), z = L.z/140; float por = .75+.25*sin(t*.7)+.15*sin(t*1.9+1);
float a = pow(h, .8)*Veter*por; float f = L.x*.045-t*8.5+z*1.1; float y = a*(19*sin(f)+8*sin(f*2.1+z*2.4+1)+3*sin(f*4.3-z*5));
return float3(-a*h*9*(1+.4*sin(f)), y+a*6*sin(t*.9), -h*h*16*(1.35-por)+a*2.5*sin(f*1.3+2));''', 3, dict(L=L, Veter=veter), y=300)
    v = usel(m, unreal.MaterialExpressionTransform, -200, 300, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); assert ML.connect_material_expressions(o, '', v, ''); assert ML.connect_material_property(v, '', P.MP_WORLD_POSITION_OFFSET)
    W = usel(m, unreal.MaterialExpressionWorldPosition, -900, 500); K = usel(m, unreal.MaterialExpressionCameraVectorWS, -900, 600)
    n = svoy_uzel(m, 'float3 n = normalize(cross(ddx(W), ddy(W))); return dot(n, K) < 0 ? -n : n;', 3, dict(W=W, K=K), y=500); assert ML.connect_material_property(n, '', P.MP_NORMAL)
    c = svoy_uzel(m, 'float2 q = L.xz; float nit = .93+.07*sin(q.x*9)*sin(q.y*9); float kr = 1-.25*smoothstep(4, 1, min(min(q.y, 140-q.y), 210-q.x)); return lerp(float3(.93, .62, .015), float3(.0, .105, .46), smoothstep(69.7, 70.3, q.y))*nit*kr;', 3, dict(L=L), y=0); assert ML.connect_material_property(c, '', P.MP_BASE_COLOR)
    ML.connect_material_property(usel(m, unreal.MaterialExpressionConstant, -200, 150, r=.82), '', P.MP_ROUGHNESS); ML.recompile_material(m); EA.save_loaded_asset(m); instans('Flag', 'M_Flag')
    R0 = os.path.normpath(os.path.join(ROOT, '..', '..', 'risunki', 'png')); ts = []
    for f in sorted(os.listdir(R0)):
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=os.path.join(R0, f), destination_path=TD, automated=True, replace_existing=True, save=False).items()]; ts.append(t)
    AT.import_asset_tasks(ts)
    m = novyy('M_Risunok'); m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); L = mestnoe(m, 0); u = svoy_uzel(m, 'return float2((L.x+50)/100, 1-L.z/50);', 2, dict(L=L), x=-600)
    t = usel(m, unreal.MaterialExpressionTextureSampleParameter2D, -350, 0, parameter_name='Kartinka', texture=unreal.load_asset(f'{TD}/T_Risunok_Slava'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); assert ML.connect_material_expressions(u, '', t, 'UVs') or ML.connect_material_expressions(u, '', t, 'Coordinates')
    d = usel(m, unreal.MaterialExpressionMaterialFunctionCall, -150, 400); d.set_material_function(unreal.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); assert ML.connect_material_expressions(t, 'A', d, 'Alpha Threshold') or ML.connect_material_expressions(t, 'A', d, '')
    for e, r, q in ((t, 'RGB', P.MP_BASE_COLOR), (d, '', P.MP_OPACITY_MASK), (usel(m, unreal.MaterialExpressionConstant, -150, 600, r=.6), '', P.MP_ROUGHNESS)): assert ML.connect_material_property(e, r, q), q
    m.set_editor_property('opacity_mask_clip_value', .5); ML.recompile_material(m); EA.save_loaded_asset(m)
    for q in ts:
        n = os.path.basename(q.filename)[:-4]; a = unreal.load_asset(f'{TD}/{n}'); a.set_editor_property('srgb', True); a.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD); EA.save_loaded_asset(a); k = n[2:]; instans(k, 'M_Risunok'); i = unreal.load_asset(OLD+k); ML.set_material_instance_texture_parameter_value(i, 'Kartinka', a); EA.save_loaded_asset(i)
    p = OLD+'Lampa_prozhektora'; i = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MI_Korabl_Lampa_prozhektora', OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, unreal.load_asset(OLD+'Lampa').get_editor_property('parent')); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', unreal.LinearColor(1, .88, .7, 1)); ML.set_material_instance_scalar_parameter_value(i, 'Yarkost', 0); EA.save_loaded_asset(i); print('flag i risunki', len(ts))
def ekran_tv():
    "M_Ekran_tv: телевизор показывает сменяющиеся кадры. Цвет кадра тот же, что у света TV в BP_Svet_korablya"
    m = novyy('M_Ekran_tv'); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    o = svoy_uzel(m, '''float t = View.GameTime, s = floor(t/2.6), k = frac(t/2.6); float3 c = float3(.5+.5*sin(s*2.4), .55+.45*sin(s*1.7+2), .7+.3*sin(s*3.1+4)); float2 q = float2(L.x/54, (L.z-83)/29);
float gora = .15*sin(q.x*3+s*5+k*.5)+.1*sin(q.x*7+s*3)-.1; float3 z = lerp(c*1.1, c*.25, smoothstep(.02, -.02, q.y-gora)*.9); float2 g = q-float2(sin(s*4)*.5+(k-.5)*.25, -.35); float fig = smoothstep(.03, 0, length(g*float2(1.9, 1)-float2(0, .32))-.16)+smoothstep(.04, 0, max(abs(g.x)-.17, abs(g.y+.25)-.4));
z = lerp(z, c.bgr*.55, saturate(fig)*step(.3, frac(s*.37))); z *= (.86+.14*sin(L.z*7))*(1-.35*dot(q, q)*.6)*(.92+.08*sin(t*9)*sin(t*5.3)); return z*Yarkost;''', 3, dict(L=mestnoe(m, 0), Yarkost=usel(m, unreal.MaterialExpressionScalarParameter, -900, 200, parameter_name='Yarkost', default_value=1.6)))
    ML.connect_material_property(o, '', P.MP_EMISSIVE_COLOR); ML.recompile_material(m); EA.save_loaded_asset(m); instans('Ekran_tv', 'M_Ekran_tv')
def lampa_kholodilnika():
    svet = unreal.load_asset(OLD+'Lampa').get_editor_property('parent').get_path_name(); p = OLD+'Lampa_kholodilnika'
    i = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MI_Korabl_Lampa_kholodilnika', OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, unreal.load_asset(svet)); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', unreal.LinearColor(.85, .95, 1, 1)); ML.set_material_instance_scalar_parameter_value(i, 'Yarkost', 0); EA.save_loaded_asset(i)
# имя материала: картинка, сторона картинки в см, числа. Цвет (Tsvet) остаётся прежним, если не написан здесь
R = {}
def d(names, t, mas, **k):
    for n in names.split(): R[n] = (t, mas, k)
d('Derevo Derevo_svet', 'Derevo', 160, Vdol=1, Sherokhovatost=1.05, Iznos=.1, Tsvet_pod=(.36, .24, .14), Metall_pod=0)
d('Paluba_dosk', 'Paluba', 400, Vlazhnost=.42, Pyatna=.5, Relef=1.2)
d('Kayuta', 'Linoleum', 300, Pyatna=.12, Gryaz=.2, Tsvet=(.5, .3, .15)); d('Koridor Sklad', 'Beton', 300, Pyatna=.25, Gryaz=.45, Relef=1.3); d('Mostik', 'Linoleum', 300, Pyatna=.2, Gryaz=.4)
d('Medpunkt Stolovaya', 'Plitka', 200, Pyatna=.15, Gryaz=.3)
d('Mashinnoe Generatornaya Nasosnaya', 'Rifl', 240, Metallichnost=.35, Pyatna=.4, Gryaz=.9, Relef=1.2)
d('Stena', 'Stal', 300, Metallichnost=.55, Sherokhovatost=1.05, Pyatna=.05, Gryaz=.12, Iznos=0, Relef=1.3, Tsvet=(.3, .325, .35)); d('Belyy', 'Kraska', 300, Iznos=.1, Pyatna=.05, Gryaz=.2)
d('Stena_belaya', 'Stal', 300, Sherokhovatost=1.1, Iznos=0, Pyatna=.05, Gryaz=.12, Tsvet=(.6, .63, .64))
d('Lestnitsa', 'Rifl', 240, Metallichnost=.35, Iznos=.1)
d('Korpus Korpus_seryy Korpus_krasnyy', 'Obshivka', 400, Pyatna=.35, Gryaz=.6, Relef=1.4); d('Bort_temnyy Paluba', 'Kraska', 300, Iznos=.2, Pyatna=.35, Gryaz=.8)
d('Tryum', 'Beton', 300, Pyatna=.2, Gryaz=.4, Tsvet=(.36, .35, .33))
d('Zelenyy Zheltyy Perila Oranzhevyy Metall_goluboy Truba_krasnaya Truba_sinyaya Akcent Gruz', 'Kraska', 150, Iznos=.17, Pyatna=.2, Gryaz=.4, Relef=.6, Sherokhovatost=.9)
d('Chernyy Yakor', 'Kraska', 150, Iznos=.2, Relef=.6)
d('Nerzhaveyka', 'Metall', 200, Metallichnost=.5, Pyatna=.05, Gryaz=.1, Relef=.3, Sherokhovatost=.8, Tsvet=(.62, .63, .64)); d('Metall', 'Metall', 200, Metallichnost=.45, Pyatna=.15, Gryaz=.3, Relef=.6); d('Bronza Latun Mednyy', 'Metall', 200, Metallichnost=.6, Pyatna=.15, Gryaz=.3, Relef=.6, Sherokhovatost=.9)
d('Matras Tkan_chernaya Tkan_krasnaya Tkan_sinyaya Tkan_zelenaya Kanat Polotno', 'Tkan', 100, Pyatna=.15, Gryaz=.2); d('Kozha', 'Kozha', 100)
d('Tkan_sinyaya', 'Tkan', 100, Pyatna=.15, Gryaz=.2, Tsvet=(.07, .15, .42))
CH = dict(Iznos=0, Pyatna=0, Gryaz=0, Metallichnost=0)       # чистые вещи: эмаль, керамика, еда
d('Emal', 'Emal', 100, Sherokhovatost=.9, Tsvet=(.86, .87, .87), **CH); d('Keramika', 'Emal', 100, Sherokhovatost=.55, Tsvet=(.88, .88, .86), **CH); d('Plastik_kabinki', 'Emal', 100, Sherokhovatost=1.5, Tsvet=(.16, .29, .33), **CH)
d('Rezina_seraya', 'Emal', 100, Sherokhovatost=2, Tsvet=(.3, .3, .31), **CH); d('Voda_v_unitaze', 'Emal', 100, Sherokhovatost=.12, Tsvet=(.42, .52, .55), **CH); d('Khrom', 'Metall', 200, Iznos=0, Pyatna=0, Gryaz=0, Metallichnost=.8, Relef=.2, Sherokhovatost=.7, Tsvet=(.68, .69, .7))
for n, c in dict(zelen=(.12, .32, .06), tomat=(.55, .05, .03), myaso=(.42, .09, .07), moloko=(.8, .82, .85), syr=(.75, .5, .12)).items(): d('Eda_'+n, 'Emal', 100, Sherokhovatost=1.3, Tsvet=c, **CH)
NOVYE = ['Emal', 'Keramika', 'Plastik_kabinki', 'Rezina_seraya', 'Voda_v_unitaze', 'Khrom']+['Eda_'+n for n in ('zelen', 'tomat', 'myaso', 'moloko', 'syr')]
def steny():
    "M_Korabl_stena: та же сталь, но стены перед героем полупрозрачные. Запускать после изменений M_Korabl"
    glavnyy('M_Korabl_stena'); dymka()
    if not EA.does_asset_exist(OLD+'Latun_okna'): EA.duplicate_asset(OLD+'Latun', OLD+'Latun_okna')
    for n in STENY:
        i = unreal.load_asset(OLD+n); ML.set_material_instance_parent(i, unreal.load_asset(f'{MD}/M_Korabl_stena')); ML.set_material_instance_scalar_parameter_value(i, 'Vokrug_geroya', float(n == 'Plastik_kabinki')); ML.update_material_instance(i); EA.save_loaded_asset(i)
def pokrasit(only=None):
    for n, (t, mas, k) in R.items():
        if only and n not in only: continue
        if n in NOVYE and not EA.does_asset_exist(OLD+n): instans(n, 'M_Korabl')
        if not EA.does_asset_exist(OLD+n): continue
        i = unreal.load_asset(OLD+n); m = unreal.load_asset(f'{MD}/M_Korabl'+('_stena' if n in STENY else '')); c = ML.get_material_instance_vector_parameter_value(i, 'Tsvet'); ML.set_material_instance_parent(i, m); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', unreal.LinearColor(*k['Tsvet'], 1) if 'Tsvet' in k else c)
        for p, s in (('Kartinka', 'C'), ('Relef_kartinka', 'N'), ('Maska', 'M')): ML.set_material_instance_texture_parameter_value(i, p, unreal.load_asset(f'{TD}/T_{t}_{s}'))
        ML.set_material_instance_scalar_parameter_value(i, 'Masshtab', mas)
        for a, b in k.items():
            if a == 'Tsvet_pod': ML.set_material_instance_vector_parameter_value(i, a, unreal.LinearColor(*b, 1))
            elif a != 'Tsvet': ML.set_material_instance_scalar_parameter_value(i, a, b)
        ML.update_material_instance(i); EA.save_loaded_asset(i)
    print('pokrasheno', len(R))
def polotno():
    "Белое бельё: у подушек и кушеток вместо крашеного металла"
    n = OLD+'Polotno'
    if not EA.does_asset_exist(n): i = AT.create_asset('MI_Korabl_Polotno', OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, unreal.load_asset(f'{MD}/M_Korabl')); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', unreal.LinearColor(.72, .7, .65, 1)); EA.save_loaded_asset(i)
    p = unreal.load_asset(n)
    for s in ('Koyka1', 'Koyka2', 'Kushetka'):
        m = unreal.load_asset('/Game/NashaIgra/Korabl/Modeli/SM_'+s)
        for k, x in enumerate(m.static_materials):
            if str(x.material_slot_name) in ('Belyy', 'Polotno') or (x.material_interface and x.material_interface.get_name() == 'MI_Korabl_Belyy'): m.set_material(k, p)
        EA.save_loaded_asset(m)
