# Собирает BP_Svet_korablya: какие лампы горят, аварийный свет и уровни графики. Нужны плагины ToolsetRegistry, EditorToolset, BlueprintToolsets
import unreal, json
B = unreal.BlueprintEditorLibrary; EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); K = '/Game/NashaIgra/Korabl/'; bad = []
ob = lambda p: f'{p}.{p.rsplit("/", 1)[1]}'
def bpnew(p, parent):
    if not EAL.does_asset_exist(p): f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', parent); d, n = p.rsplit('/', 1); AT.create_asset(n, d, unreal.Blueprint, f)
    return unreal.load_asset(p)
def var(bp, name, ty, tip, edit=False):
    if name not in [str(x) for x in B.list_member_variable_names(bp)]:
        t = {'r': 'Float (double-precision)', 'b': 'Boolean'}.get(ty, ty); p = B.pin_type_from_text(t); p = p[-1] if isinstance(p, tuple) else p
        if not B.add_member_variable(bp, name, p): bad.append(('var', name))
    B.set_blueprint_variable_tooltip(bp, name, tip); B.set_blueprint_variable_instance_editable(bp, name, edit)
Z = K+'Zapis_grafiki'; z = bpnew(Z, unreal.SaveGame); var(z, 'Slabyy_PK', 'b', 'Игрок выбрал графику для слабого компьютера', True); B.compile_blueprint(z); EAL.save_asset(Z)
W = K+'WBP_Grafika'     # маленькая надпись: какой уровень графики включён
if not EAL.does_asset_exist(W):
    w = EAL.duplicate_asset('/Game/NashaIgra/Vyzhivanie/WBP_Holod', W); t = ob(W)+':WidgetTree.'
    for n, x, z in (('Zagolovok', 'Графика: максимум', 20), ('Nadpis', 'G: сменить', 15)):
        q = unreal.load_object(None, t+n); q.set_editor_property('text', x); fo = unreal.load_object(None, '/Game/NashaIgra/Obshchee/Zadachi/WBP_Zadacha.WBP_Zadacha:WidgetTree.'+n).get_editor_property('font').copy(); fo.set_editor_property('size', z); q.set_editor_property('font', fo); q.set_editor_property('is_variable', True) if hasattr(q, 'is_variable') else None
    B.compile_blueprint(w); EAL.save_asset(W)
P = K+'BP_Svet_korablya'; b = bpnew(P, unreal.Actor)
for a in (('Lampy', 'Array of LocalLightComponent Object Reference', 'Лампы с тегом Lampa_yarusa'), ('Sila', 'Array of Float (double-precision)', 'Обычная сила каждой лампы, порядок как в Lampy'), ('Avariya', 'r', '1: генератор стоит, внизу аварийный свет. 0: обычный'),
          ('Slabyy_PK', 'b', 'Включена графика «Слабый ПК»'), ('Generator_rabotaet', 'b', 'Генератор на нижнем ярусе запущен'), ('Schyot', 'r', 'Секунды до следующей проверки ламп'), ('Nadpis', 'UserWidget Object Reference', 'Надпись про уровень графики'), ('Nadpis_sek', 'r', 'Сколько секунд надпись ещё видна'), ('Nebo', 'SkyLightComponent Object Reference', 'Рассеянный свет неба')): var(b, *a)
var(b, 'Dalnost_sm', 'r', 'Дальше этого лампы не горят, их всё равно не видно', True)
B.compile_blueprint(b); unreal.get_default_object(unreal.load_object(None, ob(P)+'_C')).set_editor_property('Dalnost_sm', 1500.0)
C = lambda *c: ''.join(f'      (`KismetSystemLibrary.ExecuteConsoleCommand` "{x}" null)\n' for x in c)
MAX = ('sg.GlobalIlluminationQuality 2', 'sg.ReflectionQuality 2', 'sg.ShadowQuality 3', 'sg.PostProcessQuality 3', 'sg.TextureQuality 3', 'sg.EffectsQuality 3', 'sg.ShadingQuality 3', 'r.Lumen.DiffuseIndirect.Allow 1', 'r.Lumen.Reflections.Allow 1', 'r.ScreenPercentage 0')
SLAB = ('sg.GlobalIlluminationQuality 0', 'sg.ReflectionQuality 0', 'sg.ShadowQuality 1', 'sg.PostProcessQuality 1', 'sg.TextureQuality 1', 'sg.EffectsQuality 1', 'sg.ShadingQuality 1', 'r.Lumen.DiffuseIndirect.Allow 0', 'r.Lumen.Reflections.Allow 0', 'r.ScreenPercentage 60')
DSL = """(event `Primenit_grafiku`
    (if (`self.Slabyy_PK`)
"""+C(*SLAB)+"""      (else
"""+C(*MAX)+"""      ))
    (set `self.Schyot` 0.0)
    (set `self.Nadpis_sek` 6.0)
    (bind (_w _wok) (cast `/Game/NashaIgra/Korabl/WBP_Grafika` (`self.Nadpis`) :!pure true))
    (if _wok
      (`TextBlock.SetText` (`/Game/NashaIgra/Korabl/WBP_Grafika.Zagolovok` _w) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "Графика: слабый ПК" "Графика: максимум" (`self.Slabyy_PK`))))
      (`Widget.SetRenderOpacity` _w 1.0)))

(event `self.ReceiveBeginPlay`
  (set `self.Nadpis` (`|CreateWidget` "/Game/NashaIgra/Korabl/WBP_Grafika.WBP_Grafika_C" (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` (`self.Nadpis`) 5)
  (`Widget.SetVisibility` (`self.Nadpis`) "HitTestInvisible")
  (`UserWidget.SetPositionInViewport` (`self.Nadpis`) (28.0 22.0) false)
  (set `self.Avariya` 1.0)
  (`GameplayStatics.GetAllActorsWithTag` "Lampa_yarusa" (:`then`
    (for _a _outactors
      (bind _c (`Actor.GetComponentByClass` :self _a :ComponentClass "/Script/Engine.LocalLightComponent"))
      (if (`KismetSystemLibrary.IsValid` _c)
        (`KismetArrayLibrary.Array_Add` (`self.Lampy`) _c)
        (`KismetArrayLibrary.Array_Add` (`self.Sila`) (`LightComponentBase.Intensity` _c))))))
  (bind _nb (`GameplayStatics.GetActorOfClass` "/Script/Engine.SkyLight"))
  (if (`KismetSystemLibrary.IsValid` _nb) (set `self.Nebo` (`Actor.GetComponentByClass` :self _nb :ComponentClass "/Script/Engine.SkyLightComponent")))
  (if (`GameplayStatics.DoesSaveGameExist` "Grafika" 0)
    (bind (_z _ok) (cast `/Game/NashaIgra/Korabl/Zapis_grafiki` (`GameplayStatics.LoadGameFromSlot` "Grafika" 0) :!pure true))
    (if _ok (set `self.Slabyy_PK` (`/Game/NashaIgra/Korabl/Zapis_grafiki.Slabyy_PK` _z))))
  (`self.Primenit_grafiku`))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (> (`self.Nadpis_sek`) -1.0)
    (set `self.Nadpis_sek` (- (`self.Nadpis_sek`) DeltaSeconds))
    (if (`KismetSystemLibrary.IsValid` (`self.Nadpis`)) (`Widget.SetRenderOpacity` (`self.Nadpis`) (`KismetMathLibrary.FClamp` (`self.Nadpis_sek`) 0.0 1.0))))
  (if (`PlayerController.WasInputKeyJustPressed` (`GameplayStatics.GetPlayerController` 0) "G")
    (set `self.Slabyy_PK` (not (`self.Slabyy_PK`)))
    (`self.Primenit_grafiku`)
    (bind (_n _nok) (cast `/Game/NashaIgra/Korabl/Zapis_grafiki` (`GameplayStatics.CreateSaveGameObject` "/Game/NashaIgra/Korabl/Zapis_grafiki.Zapis_grafiki_C") :!pure true))
    (if _nok
      (set `/Game/NashaIgra/Korabl/Zapis_grafiki.Slabyy_PK` _n (`self.Slabyy_PK`))
      (`GameplayStatics.SaveGameToSlot` _n "Grafika" 0)))
  (if (not (`self.Generator_rabotaet`))
    (bind (_g _gok) (cast `/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie` (`GameplayStatics.GetActorOfClass` "/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie.BP_Generator_zadanie_C") :!pure true))
    (if _gok (set `self.Generator_rabotaet` (`/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie.Rabotaet` _g)) (else (set `self.Generator_rabotaet` true))))
  (if (`self.Generator_rabotaet`) (set `self.Avariya` (`KismetMathLibrary.FMax` (- (`self.Avariya`) (* DeltaSeconds 0.4)) 0.0)))
  (set `self.Schyot` (- (`self.Schyot`) DeltaSeconds))
  (if (<= (`self.Schyot`) 0.0)
    (set `self.Schyot` 0.1)
    (bind _geroy (`GameplayStatics.GetPlayerPawn` 0))
    (if (`KismetSystemLibrary.IsValid` _geroy)
      (bind (_gx _gy _gz) (`KismetMathLibrary.BreakVector` (`Actor.K2_GetActorLocation` :self _geroy)))
      (bind _t (`GameplayStatics.GetTimeSeconds`))
      (bind _drozh (`KismetMathLibrary.SelectFloat` 0.35 1.0 (and (> (`self.Avariya`) 0.05) (> (`KismetMathLibrary.Sin` (* _t 31.0)) 0.2))))
      (if (`KismetSystemLibrary.IsValid` (`self.Nebo`)) (`SkyLightComponent.SetIntensity` (`self.Nebo`) (* (`KismetMathLibrary.SelectFloat` 0.65 1.7 (< _gz 20.0)) (`KismetMathLibrary.SelectFloat` 1.5 1.0 (`self.Slabyy_PK`)))))
      (for _l (`self.Lampy`)
        (bind (_lx _ly _lz) (`KismetMathLibrary.BreakVector` (`SceneComponent.K2_GetComponentLocation` _l)))
        (bind _dx (`KismetMathLibrary.Abs` (- _lx _gx)))
        (bind _gorit (and (< _dx (`self.Dalnost_sm`)) (and (> (- _lz _gz) -70.0) (< (- _lz _gz) 385.0))))
        (if (!= _gorit (`SceneComponent.bVisible` _l)) (`SceneComponent.SetVisibility` _l _gorit false))
        (if (and _gorit (< _lz -360.0))
          (bind _s (`KismetArrayLibrary.Array_Get` (`self.Sila`) (`KismetArrayLibrary.Array_Find` (`self.Lampy`) _l)))
          (if (> (`self.Avariya`) 0.0)
            (if (`self.Generator_rabotaet`)
              (`LightComponent.SetUseTemperature` _l true)
              (`LightComponent.SetLightColor` _l (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 1.0) true)
              (`LightComponent.SetIntensity` _l (* _s (* (- 1.0 (`self.Avariya`)) _drozh)))
              (else
                (`LightComponent.SetUseTemperature` _l false)
                (`LightComponent.SetLightColor` _l (`KismetMathLibrary.MakeColor` 1.0 0.1 0.04 1.0) true)
                (`LightComponent.SetIntensity` _l (* _s (+ 1.8 (* 0.4 (`KismetMathLibrary.Sin` (* _t 2.2))))))))
            (else (`LightComponent.SetIntensity` _l _s))))))))
"""
def zapisat(dsl):
    r = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Write', json.dumps(dict(assetPath=ob(P), scope='EventGraph', dsl=dsl))); print('ERR', str(r.get_editor_property('error'))[:1500], str(r.get_editor_property('value'))[:700]); B.compile_blueprint(b)

i = DSL.index('(event `self.ReceiveBeginPlay`'); SOB = DSL[:i]
if 'Primenit_grafiku' not in str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(P), scope='EventGraph'))).get_editor_property('value')): zapisat(SOB)
zapisat(DSL)
EAL.save_asset(P); print(bad)
