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
def glavnyy():
    m = novyy('M_Korabl'); m.set_editor_property('tangent_space_normal', False)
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
    ML.recompile_material(m); EA.save_loaded_asset(m); print('M_Korabl', ML.get_statistics(m).get_editor_property('num_pixel_shader_instructions')); return m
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
def more():
    "Море: две волны навстречу друг другу, холодное и блестящее"
    m = novyy('M_Korabl_more'); m.set_editor_property('tangent_space_normal', False)
    c = usel(m, unreal.MaterialExpressionCustom, -300, 0, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code="""float2 W = LWCToFloat(GetWorldPosition(Parameters)).xy; float t = View.GameTime*Skorost; float2 a = Texture2DSample(TV, TVSampler, W/900+t*float2(.021, .009)).xy*2-1, b = Texture2DSample(TV, TVSampler, W.yx/1730-t*float2(.008, .013)).xy*2-1, e = Texture2DSample(TV, TVSampler, W/3900+t*float2(.004, -.003)).xy*2-1;
float2 n = (a+b.yx*1.2+e*.5)*Sila; Normal = normalize(float3(n, 1)); float g = saturate(dot(a+b.yx, float2(.6, .5))*.9+.3); return lerp(Tsvet, Tsvet_greben, g*g);"""); ins = []
    def vhod(n, e): i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append((i, e))
    vhod('TV', usel(m, unreal.MaterialExpressionTextureObjectParameter, -800, -150, parameter_name='Volny', texture=unreal.load_asset(f'{TD}/T_Volny_N'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL))
    vhod('Tsvet', usel(m, unreal.MaterialExpressionVectorParameter, -800, 50, parameter_name='Tsvet', default_value=unreal.LinearColor(.01, .035, .055, 1))); vhod('Tsvet_greben', usel(m, unreal.MaterialExpressionVectorParameter, -800, 250, parameter_name='Tsvet_greben', default_value=unreal.LinearColor(.045, .085, .1, 1)))
    vhod('Sila', usel(m, unreal.MaterialExpressionScalarParameter, -800, 450, parameter_name='Sila', default_value=.5)); vhod('Skorost', usel(m, unreal.MaterialExpressionScalarParameter, -800, 550, parameter_name='Skorost', default_value=1))
    c.set_editor_property('inputs', [i for i, _ in ins]); o = unreal.CustomOutput(); o.set_editor_property('output_name', 'Normal'); o.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3); c.set_editor_property('additional_outputs', [o])
    for i, e in ins: assert ML.connect_material_expressions(e, '', c, str(i.get_editor_property('input_name'))), i
    r = usel(m, unreal.MaterialExpressionConstant, -300, 300, r=.16); ML.connect_material_property(c, 'return', P.MP_BASE_COLOR); ML.connect_material_property(c, 'Normal', P.MP_NORMAL); ML.connect_material_property(r, '', P.MP_ROUGHNESS); ML.recompile_material(m); EA.save_loaded_asset(m)
def osobye():
    "Стекло, окна, экраны, лампы и море"
    def inst(n, parent, vec={}, num={}):
        p = OLD+n
        i = unreal.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset('MI_Korabl_'+n, OLD.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        c = ML.get_material_instance_vector_parameter_value(i, 'Tsvet'); ML.set_material_instance_parent(i, unreal.load_asset(f'{MD}/{parent}')); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', c)
        for a, b in vec.items(): ML.set_material_instance_vector_parameter_value(i, a, unreal.LinearColor(*b, 1))
        for a, b in num.items(): ML.set_material_instance_scalar_parameter_value(i, a, b)
        ML.update_material_instance(i); EA.save_loaded_asset(i); return i
    inst('Steklo', 'M_Korabl_steklo', num=dict(Iney=.25)); ok = inst('Okno', 'M_Korabl_steklo', dict(Tsvet=(.02, .04, .06)), dict(Yarkost=.42, Iney=1)); inst('More', 'M_Korabl_more', dict(Tsvet=(.012, .028, .038)))
    inst('Lampa', 'M_Korabl_svet', dict(Tsvet=(1, .62, .28)), dict(Yarkost=9)); inst('Lampa_zel', 'M_Korabl_svet', dict(Tsvet=(.15, 1, .3)), dict(Yarkost=5)); inst('Ekran', 'M_Korabl_svet', num=dict(Yarkost=1.1))
    for s in ('Nadstroyka_niz', 'Nadstroyka_verkh', 'Rubka_niz', 'Rubka_verkh'):
        m = unreal.load_asset('/Game/NashaIgra/Korabl/Modeli/SM_'+s)
        for k, x in enumerate(m.static_materials):
            if x.material_interface and x.material_interface.get_name() == 'MI_Korabl_Steklo': m.set_material(k, ok)
        EA.save_loaded_asset(m)
# имя материала: картинка, сторона картинки в см, числа. Цвет (Tsvet) остаётся прежним, если не написан здесь
R = {}
def d(names, t, mas, **k):
    for n in names.split(): R[n] = (t, mas, k)
d('Derevo Derevo_svet', 'Derevo', 160, Vdol=1, Sherokhovatost=1.05, Iznos=.1, Tsvet_pod=(.36, .24, .14), Metall_pod=0)
d('Paluba_dosk', 'Paluba', 400, Vlazhnost=.42, Pyatna=.5, Relef=1.2)
d('Kayuta', 'Linoleum', 300, Pyatna=.12, Gryaz=.2, Tsvet=(.5, .3, .15)); d('Koridor Sklad Mostik', 'Linoleum', 300, Pyatna=.25, Gryaz=.6)
d('Medpunkt Stolovaya', 'Plitka', 200, Pyatna=.15, Gryaz=.3)
d('Mashinnoe Generatornaya Nasosnaya', 'Rifl', 240, Metallichnost=.35, Pyatna=.4, Gryaz=.9, Relef=1.2)
d('Stena', 'Panel', 200, Iznos=.08, Pyatna=.12, Gryaz=.35); d('Belyy', 'Kraska', 300, Iznos=.1, Pyatna=.12, Gryaz=.25)
d('Lestnitsa', 'Rifl', 240, Metallichnost=.35, Iznos=.1)
d('Korpus Korpus_seryy Korpus_krasnyy Bort_temnyy Paluba', 'Kraska', 300, Iznos=.2, Pyatna=.35, Gryaz=.8)
d('Tryum', 'Kraska', 300, Iznos=.14, Pyatna=.35, Gryaz=.8)
d('Zelenyy Zheltyy Perila Oranzhevyy Metall_goluboy Truba_krasnaya Truba_sinyaya Akcent Gruz', 'Kraska', 150, Iznos=.17, Pyatna=.2, Gryaz=.4, Relef=.6, Sherokhovatost=.9)
d('Chernyy Yakor', 'Kraska', 150, Iznos=.2, Relef=.6)
d('Nerzhaveyka', 'Metall', 200, Metallichnost=.5, Pyatna=.05, Gryaz=.1, Relef=.3, Sherokhovatost=.8, Tsvet=(.62, .63, .64)); d('Metall', 'Metall', 200, Metallichnost=.45, Pyatna=.15, Gryaz=.3, Relef=.6); d('Bronza Latun Mednyy', 'Metall', 200, Metallichnost=.6, Pyatna=.15, Gryaz=.3, Relef=.6, Sherokhovatost=.9)
d('Matras Tkan_chernaya Tkan_krasnaya Tkan_sinyaya Tkan_zelenaya Kanat Polotno', 'Tkan', 100, Pyatna=.15, Gryaz=.2); d('Kozha', 'Kozha', 100)
d('Tkan_sinyaya', 'Tkan', 100, Pyatna=.15, Gryaz=.2, Tsvet=(.07, .15, .42))
def pokrasit(only=None):
    m = unreal.load_asset(f'{MD}/M_Korabl')
    for n, (t, mas, k) in R.items():
        if (only and n not in only) or not EA.does_asset_exist(OLD+n): continue
        i = unreal.load_asset(OLD+n); c = ML.get_material_instance_vector_parameter_value(i, 'Tsvet'); ML.set_material_instance_parent(i, m); ML.set_material_instance_vector_parameter_value(i, 'Tsvet', unreal.LinearColor(*k['Tsvet'], 1) if 'Tsvet' in k else c)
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
