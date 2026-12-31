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
Z = K+'Zapis_grafiki'; z = bpnew(Z, unreal.SaveGame); var(z, 'Kachestvo', 'Integer', 'Качество графики: 0 высокое, 1 среднее, 2 низкое', True)
CHASTI = (('Teni', 'Integer', 'Тени: 0 высокие, 1 средние, 2 низкие'), ('Kartinka', 'Integer', 'Качество картинки, чёткость и эффекты: 0 высокое, 1 среднее, 2 низкое'), ('Tekstury', 'Integer', 'Текстуры: 0 высокие, 1 средние, 2 низкие'))
for a in CHASTI: var(z, *a, True)
B.compile_blueprint(z); [unreal.get_default_object(unreal.load_object(None, ob(Z)+'_C')).set_editor_property(a[0], -1) for a in CHASTI]     # -1: сохранение старое, части ещё не выбирали, берём общее качество
EAL.save_asset(Z)
W = K+'WBP_Grafika'     # маленькая надпись: какой уровень графики включён
if not EAL.does_asset_exist(W):
    w = EAL.duplicate_asset('/Game/NashaIgra/Vyzhivanie/WBP_Holod', W); t = ob(W)+':WidgetTree.'
    for n, x, z in (('Zagolovok', 'Графика: максимум', 20), ('Nadpis', 'G: сменить', 15)):
        q = unreal.load_object(None, t+n); q.set_editor_property('text', x); fo = unreal.load_object(None, '/Game/NashaIgra/Obshchee/Zadachi/WBP_Zadacha.WBP_Zadacha:WidgetTree.'+n).get_editor_property('font').copy(); fo.set_editor_property('size', z); q.set_editor_property('font', fo); q.set_editor_property('is_variable', True) if hasattr(q, 'is_variable') else None
    B.compile_blueprint(w); EAL.save_asset(W)
P = K+'BP_Svet_korablya'; b = bpnew(P, unreal.Actor)
for a in CHASTI: var(b, *a)
for a in (('Lampy', 'Array of LocalLightComponent Object Reference', 'Лампы с тегом Lampa_yarusa'), ('Sila', 'Array of Float (double-precision)', 'Обычная сила каждой лампы, порядок как в Lampy'), ('Avariya', 'r', '1: генератор стоит, внизу аварийный свет. 0: обычный'),
          ('Kachestvo', 'Integer', 'Качество графики: 0 высокое, 1 среднее, 2 низкое'), ('Vyklyucheny', 'Array of Actor Object Reference', 'Лампы, которые погасил выключатель. Окно этой комнаты тогда светит ярче'), ('Okna', 'Array of LocalLightComponent Object Reference', 'Свет из окон'), ('Televizory', 'Array of LocalLightComponent Object Reference', 'Свет от телевизоров'), ('Nebo_mnozh', 'r', 'Во сколько раз небо ярче обычного, задаёт BP_Sutki'), ('Okna_sila', 'r', 'Сила света из окон, канделы, задаёт BP_Sutki'), ('Okna_temp', 'r', 'Температура света из окон, задаёт BP_Sutki'), ('Generator_rabotaet', 'b', 'Генератор на нижнем ярусе запущен'), ('Schyot', 'r', 'Секунды до следующей проверки ламп'), ('Nadpis', 'UserWidget Object Reference', 'Надпись про уровень графики'), ('Nadpis_sek', 'r', 'Сколько секунд надпись ещё видна'), ('Nebo', 'SkyLightComponent Object Reference', 'Рассеянный свет неба')): var(b, *a)
for a in (('Luchi', 'Array of MaterialInstanceDynamic Object Reference', 'Луч под каждой лампой, порядок как в Lampy. Пусто, если луча нет'), ('Plafony', 'Array of MaterialInstanceDynamic Object Reference', 'Стекло плафона каждой лампы'), ('Goryat', 'Array of LocalLightComponent Object Reference', 'Лампы, которые горят прямо сейчас'),
          ('Nayden_luch', 'MaterialInstanceDynamic Object Reference', 'Для сборки списка Luchi'), ('Nayden_plafon', 'MaterialInstanceDynamic Object Reference', 'Для сборки списка Plafony'), ('Kapriz', 'LocalLightComponent Object Reference', 'Лампа, которая сейчас мигает или потускнела'), ('Kapriz_t', 'r', 'Сколько секунд она уже капризничает'), ('Kapriz_s', 'r', 'Сколько секунд она будет капризничать'), ('Kapriz_mig', 'b', 'Да: мигает, нет: тускнеет'), ('Pauza', 'r', 'Секунды до следующего каприза'), ('Proshlo', 'r', 'Секунды с прошлой проверки ламп')): var(b, *a)
for a in (('Pauza_ot', 'r', 'Не раньше чем через столько секунд какая-нибудь лампа мигнёт или потускнеет'), ('Pauza_do', 'r', 'И не позже чем через столько'), ('Sila_lucha', 'r', 'Яркость видимого луча под лампой'), ('Tusklee', 'r', 'На какую долю лампа тускнеет: 0.15 это 15 процентов')): var(b, *a, True)
for a in (('Tusklye', 'Array of Actor Object Reference', 'Лампы соседних комнат: горят вполсилы. Список ведёт BP_Komnaty'), ('Sila_seychas', 'Array of Float (double-precision)', 'Доля силы каждой лампы прямо сейчас, порядок как в Lampy')): var(b, *a)
for a in (('Obshchiy_svet', 'r', 'Множитель всех ламп и неба сразу'), ('Sila_tv', 'r', 'Сила света от телевизора, канделы')): var(b, *a, True)
var(b, 'V_polumrake', 'r', 'Доля силы ламп в соседних комнатах', True)
var(b, 'Dalnost_sm', 'r', 'Дальше этого лампы не горят, их всё равно не видно', True)
B.compile_blueprint(b); unreal.get_default_object(unreal.load_object(None, ob(P)+'_C')).set_editor_property('Dalnost_sm', 1000.0); d = unreal.get_default_object(unreal.load_object(None, ob(P)+'_C')); [d.set_editor_property(k, v) for k, v in dict(Pauza_ot=9.0, Pauza_do=22.0, Tusklee=.15, Sila_lucha=.4, V_polumrake=.4, Obshchiy_svet=.9, Sila_tv=24.0, Nebo_mnozh=1.0, Okna_sila=9.0, Okna_temp=7500.0).items()]
C = lambda *c: ''.join(f'      (`KismetSystemLibrary.ExecuteConsoleCommand` "{x}" null)\n' for x in c)
MAX = ('sg.GlobalIlluminationQuality 2', 'sg.ReflectionQuality 2', 'sg.ShadowQuality 3', 'sg.PostProcessQuality 3', 'sg.TextureQuality 3', 'sg.EffectsQuality 3', 'sg.ShadingQuality 3', 'r.Lumen.DiffuseIndirect.Allow 1', 'r.Lumen.Reflections.Allow 1', 'r.ScreenPercentage 0')
SLAB = ('sg.GlobalIlluminationQuality 0', 'sg.ReflectionQuality 0', 'sg.ShadowQuality 1', 'sg.PostProcessQuality 1', 'sg.TextureQuality 1', 'sg.EffectsQuality 1', 'sg.ShadingQuality 1', 'r.Lumen.DiffuseIndirect.Allow 0', 'r.Lumen.Reflections.Allow 0', 'r.ScreenPercentage 60')
SREDN = ('sg.GlobalIlluminationQuality 2', 'sg.ReflectionQuality 1', 'sg.ShadowQuality 2', 'sg.PostProcessQuality 2', 'sg.TextureQuality 2', 'sg.EffectsQuality 2', 'sg.ShadingQuality 2', 'r.Lumen.DiffuseIndirect.Allow 1', 'r.Lumen.Reflections.Allow 0', 'r.ScreenPercentage 70')
DSL = """(event `Primenit_grafiku`
    (if (== (`self.Kachestvo`) 2)
"""+C(*SLAB)+"""      (elif (== (`self.Kachestvo`) 1)
"""+C(*SREDN)+"""      (else
"""+C(*MAX)+"""      )))
    ; Тени, картинку и текстуры в настройках можно выбрать отдельно от общего качества
    (`KismetSystemLibrary.ExecuteConsoleCommand` (`KismetStringLibrary.Concat_StrStr` "sg.ShadowQuality " (`KismetStringLibrary.Conv_IntToString` (- 3 (`self.Teni`)))) null)
    (`KismetSystemLibrary.ExecuteConsoleCommand` (`KismetStringLibrary.Concat_StrStr` "sg.PostProcessQuality " (`KismetStringLibrary.Conv_IntToString` (- 3 (`self.Kartinka`)))) null)
    (`KismetSystemLibrary.ExecuteConsoleCommand` (`KismetMathLibrary.SelectString` "r.ScreenPercentage 0" (`KismetMathLibrary.SelectString` "r.ScreenPercentage 70" "r.ScreenPercentage 60" (== (`self.Kartinka`) 1)) (== (`self.Kartinka`) 0)) null)
    (`KismetSystemLibrary.ExecuteConsoleCommand` (`KismetStringLibrary.Concat_StrStr` "sg.TextureQuality " (`KismetStringLibrary.Conv_IntToString` (- 3 (`self.Tekstury`)))) null)
    (set `self.Schyot` 0.0)
    (set `self.Nadpis_sek` 6.0)
    (bind (_w _wok) (cast `/Game/NashaIgra/Korabl/WBP_Grafika` (`self.Nadpis`) :!pure true))
    (if _wok
      (`TextBlock.SetText` (`/Game/NashaIgra/Korabl/WBP_Grafika.Zagolovok` _w) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` (`KismetMathLibrary.SelectString` "Качество: высокое" (`KismetMathLibrary.SelectString` "Качество: среднее" "Качество: низкое" (== (`self.Kachestvo`) 1)) (== (`self.Kachestvo`) 0)) "Качество: своё" (and (== (`self.Teni`) (`self.Kachestvo`)) (and (== (`self.Kartinka`) (`self.Kachestvo`)) (== (`self.Tekstury`) (`self.Kachestvo`)))))))
      (`TextBlock.SetText` (`/Game/NashaIgra/Korabl/WBP_Grafika.Nadpis` _w) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`/Game/NashaIgra/Nastroyki/Klavishi.Podpis` "Grafika") ": сменить")))
      (`Widget.SetRenderOpacity` _w 1.0)))

; Общее качество: ставит всё сразу и запоминает. Зовут клавиша G и меню настроек
(event `Zadat_kachestvo` (params (Kakoe :type Integer))
  (set `self.Kachestvo` Kakoe)
  (set `self.Teni` Kakoe)
  (set `self.Kartinka` Kakoe)
  (set `self.Tekstury` Kakoe)
  (`self.Primenit_grafiku`)
  (`self.Zapisat_grafiku`))

(event `Zapisat_grafiku`
  (bind (_n _nok) (cast `/Game/NashaIgra/Korabl/Zapis_grafiki` (`GameplayStatics.CreateSaveGameObject` "/Game/NashaIgra/Korabl/Zapis_grafiki.Zapis_grafiki_C") :!pure true))
  (if _nok
    (set `/Game/NashaIgra/Korabl/Zapis_grafiki.Kachestvo` _n (`self.Kachestvo`))
    (set `/Game/NashaIgra/Korabl/Zapis_grafiki.Teni` _n (`self.Teni`))
    (set `/Game/NashaIgra/Korabl/Zapis_grafiki.Kartinka` _n (`self.Kartinka`))
    (set `/Game/NashaIgra/Korabl/Zapis_grafiki.Tekstury` _n (`self.Tekstury`))
    (`GameplayStatics.SaveGameToSlot` _n "Grafika" 0)))

(event `self.ReceiveBeginPlay`
  (set `self.Nadpis` (`|CreateWidget` "/Game/NashaIgra/Korabl/WBP_Grafika.WBP_Grafika_C" (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` (`self.Nadpis`) 5)
  (`Widget.SetVisibility` (`self.Nadpis`) "HitTestInvisible")
  (`UserWidget.SetPositionInViewport` (`self.Nadpis`) (28.0 96.0) false)
  (set `self.Avariya` 1.0)
  (`GameplayStatics.GetAllActorsWithTag` "Lampa_yarusa" (:`then`
    (for _a _outactors
      (bind _c (`Actor.GetComponentByClass` :self _a :ComponentClass "/Script/Engine.LocalLightComponent"))
      (if (`KismetSystemLibrary.IsValid` _c)
        (`KismetArrayLibrary.Array_Add` (`self.Lampy`) _c)
        (`KismetArrayLibrary.Array_Add` (`self.Sila`) (`LightComponentBase.Intensity` _c))
        (`KismetArrayLibrary.Array_Add` (`self.Sila_seychas`) 1.0)
        (set `self.Nayden_luch` null)
        (set `self.Nayden_plafon` null)
        (for _p (`Actor.GetAttachedActors` :self _a)
          (bind _pc (`Actor.GetComponentByClass` :self _p :ComponentClass "/Script/Engine.StaticMeshComponent"))
          (if (`KismetSystemLibrary.IsValid` _pc)
            (set `self.Nayden_luch` (`PrimitiveComponent.CreateDynamicMaterialInstance` _pc (`PrimitiveComponent.GetMaterialIndex` _pc "Luch") null "None"))
            (set `self.Nayden_plafon` (`PrimitiveComponent.CreateDynamicMaterialInstance` _pc (`PrimitiveComponent.GetMaterialIndex` _pc "Lampa") null "None"))))
        (`KismetArrayLibrary.Array_Add` (`self.Luchi`) (`self.Nayden_luch`))
        (`KismetArrayLibrary.Array_Add` (`self.Plafony`) (`self.Nayden_plafon`))))))
  (`GameplayStatics.GetAllActorsWithTag` "Svet_okna" (:`then` (for _ao _outactors (`KismetArrayLibrary.Array_Add` (`self.Okna`) (`Actor.GetComponentByClass` :self _ao :ComponentClass "/Script/Engine.LocalLightComponent")))))
  (`GameplayStatics.GetAllActorsWithTag` "Televizor" (:`then` (for _at _outactors (`KismetArrayLibrary.Array_Add` (`self.Televizory`) (`Actor.GetComponentByClass` :self _at :ComponentClass "/Script/Engine.LocalLightComponent")))))
  (bind _nb (`GameplayStatics.GetActorOfClass` "/Script/Engine.SkyLight"))
  (if (`KismetSystemLibrary.IsValid` _nb) (set `self.Nebo` (`Actor.GetComponentByClass` :self _nb :ComponentClass "/Script/Engine.SkyLightComponent")))
  (if (`GameplayStatics.DoesSaveGameExist` "Grafika" 0)
    (bind (_z _ok) (cast `/Game/NashaIgra/Korabl/Zapis_grafiki` (`GameplayStatics.LoadGameFromSlot` "Grafika" 0) :!pure true))
    (if _ok
      (set `self.Kachestvo` (`/Game/NashaIgra/Korabl/Zapis_grafiki.Kachestvo` _z))
      ; В старом сохранении частей нет, там -1: берём общее качество
      (set `self.Teni` (`KismetMathLibrary.SelectInt` (`self.Kachestvo`) (`/Game/NashaIgra/Korabl/Zapis_grafiki.Teni` _z) (< (`/Game/NashaIgra/Korabl/Zapis_grafiki.Teni` _z) 0)))
      (set `self.Kartinka` (`KismetMathLibrary.SelectInt` (`self.Kachestvo`) (`/Game/NashaIgra/Korabl/Zapis_grafiki.Kartinka` _z) (< (`/Game/NashaIgra/Korabl/Zapis_grafiki.Kartinka` _z) 0)))
      (set `self.Tekstury` (`KismetMathLibrary.SelectInt` (`self.Kachestvo`) (`/Game/NashaIgra/Korabl/Zapis_grafiki.Tekstury` _z) (< (`/Game/NashaIgra/Korabl/Zapis_grafiki.Tekstury` _z) 0)))))
  (`self.Primenit_grafiku`))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (> (`self.Nadpis_sek`) -1.0)
    (set `self.Nadpis_sek` (- (`self.Nadpis_sek`) DeltaSeconds))
    (if (`KismetSystemLibrary.IsValid` (`self.Nadpis`)) (`Widget.SetRenderOpacity` (`self.Nadpis`) (`KismetMathLibrary.FClamp` (`self.Nadpis_sek`) 0.0 1.0))))
  (if (`PlayerController.WasInputKeyJustPressed` (`GameplayStatics.GetPlayerController` 0) (`/Game/NashaIgra/Nastroyki/Klavishi.Klavisha` "Grafika"))
    (`self.Zadat_kachestvo` (`KismetMathLibrary.SelectInt` 0 (+ (`self.Kachestvo`) 1) (>= (`self.Kachestvo`) 2))))
  (if (not (`self.Generator_rabotaet`))
    (bind (_g _gok) (cast `/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie` (`GameplayStatics.GetActorOfClass` "/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie.BP_Generator_zadanie_C") :!pure true))
    (if _gok (set `self.Generator_rabotaet` (`/Game/NashaIgra/Resursy/Generator/BP_Generator_zadanie.Rabotaet` _g)) (else (set `self.Generator_rabotaet` true))))
  (if (`self.Generator_rabotaet`) (set `self.Avariya` (`KismetMathLibrary.FMax` (- (`self.Avariya`) (* DeltaSeconds 0.4)) 0.0)))
  (set `self.Schyot` (- (`self.Schyot`) DeltaSeconds))
  (if (<= (`self.Schyot`) 0.0)
    (set `self.Proshlo` (- 0.05 (`self.Schyot`)))
    (set `self.Schyot` 0.05)
    (bind _geroy (`GameplayStatics.GetPlayerPawn` 0))
    (if (`KismetSystemLibrary.IsValid` _geroy)
      (bind (_gx _gy _gz) (`KismetMathLibrary.BreakVector` (`Actor.K2_GetActorLocation` :self _geroy)))
      (bind _t (`GameplayStatics.GetTimeSeconds`))
      (bind _drozh (`KismetMathLibrary.SelectFloat` 0.35 1.0 (and (> (`self.Avariya`) 0.05) (> (`KismetMathLibrary.Sin` (* _t 31.0)) 0.2))))
      (if (`KismetSystemLibrary.IsValid` (`self.Nebo`)) (`SkyLightComponent.SetIntensity` (`self.Nebo`) (* (`KismetMathLibrary.SelectFloat` 0.65 1.7 (< _gz 20.0)) (* (* (`self.Obshchiy_svet`) (`self.Nebo_mnozh`)) (`KismetMathLibrary.SelectFloat` 1.5 1.0 (== (`self.Kachestvo`) 2))))))
      ; Иногда одна из горящих ламп коротко мигает или на несколько секунд плавно тускнеет
      (set `self.Pauza` (- (`self.Pauza`) (`self.Proshlo`)))
      (set `self.Kapriz_t` (+ (`self.Kapriz_t`) (`self.Proshlo`)))
      (if (<= (`self.Pauza`) 0.0)
        (set `self.Pauza` (`KismetMathLibrary.RandomFloatInRange` (`self.Pauza_ot`) (`self.Pauza_do`)))
        (if (> (`KismetArrayLibrary.Array_Length` (`self.Goryat`)) 0)
          (set `self.Kapriz` (`KismetArrayLibrary.Array_Get` (`self.Goryat`) (`KismetMathLibrary.RandomIntegerInRange` 0 (- (`KismetArrayLibrary.Array_Length` (`self.Goryat`)) 1))))
          (set `self.Kapriz_t` 0.0)
          (set `self.Kapriz_mig` (< (`KismetMathLibrary.RandomFloat`) 0.4))
          (set `self.Kapriz_s` (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.RandomFloatInRange` 0.4 1.1) (`KismetMathLibrary.RandomFloatInRange` 3.0 7.0) (`self.Kapriz_mig`)))))
      (bind _kt (`KismetMathLibrary.FClamp` (/ (`self.Kapriz_t`) (`KismetMathLibrary.FMax` (`self.Kapriz_s`) 0.1)) 0.0 1.0))
      (bind _mig (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.12 0.8 (> (`KismetMathLibrary.Sin` (* (`self.Kapriz_t`) 27.0)) 0.1)) (>= _kt 1.0)))
      (bind _tusk (- 1.0 (* (`self.Tusklee`) (`KismetMathLibrary.FClamp` (* 5.0 (`KismetMathLibrary.FMin` _kt (- 1.0 _kt))) 0.0 1.0))))
      (bind _kapriz_k (`KismetMathLibrary.SelectFloat` _mig _tusk (`self.Kapriz_mig`)))
      ; Окна светят луной или солнцем. В комнате с погашенным светом этот свет заметнее
      (for _ok1 (`self.Okna`)
        (if (not (`Actor.bHidden` (`ActorComponent.GetOwner` _ok1)))
          (`LightComponent.SetIntensity` _ok1 (* (`self.Okna_sila`) (`KismetMathLibrary.SelectFloat` 1.5 1.0 (`KismetArrayLibrary.Array_Contains` (`self.Vyklyucheny`) (`ActorComponent.GetOwner` _ok1)))))
          (`LightComponent.SetTemperature` _ok1 (`self.Okna_temp`))))
      ; Телевизор: цвет кадра такой же, как в материале M_Ekran_tv
      (bind _kadr (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.FFloor` (/ _t 2.6))))
      (for _tv1 (`self.Televizory`)
        (if (not (`Actor.bHidden` (`ActorComponent.GetOwner` _tv1)))
          (`LightComponent.SetLightColor` _tv1 (`KismetMathLibrary.MakeColor` (+ 0.5 (* 0.5 (`KismetMathLibrary.Sin` (* _kadr 2.4)))) (+ 0.55 (* 0.45 (`KismetMathLibrary.Sin` (+ 2.0 (* _kadr 1.7))))) (+ 0.7 (* 0.3 (`KismetMathLibrary.Sin` (+ 4.0 (* _kadr 3.1))))) 1.0) true)
          (`LightComponent.SetIntensity` _tv1 (* (`self.Sila_tv`) (+ 0.9 (* 0.1 (* (`KismetMathLibrary.Sin` (* _t 9.0)) (`KismetMathLibrary.Sin` (* _t 5.3)))))))))
      (`KismetArrayLibrary.Array_Clear` (`self.Goryat`))
      (for _l (`self.Lampy`)
        (bind (_lx _ly _lz) (`KismetMathLibrary.BreakVector` (`SceneComponent.K2_GetComponentLocation` _l)))
        (bind _dx (`KismetMathLibrary.Abs` (- _lx _gx)))
        ; Лампы закрытых комнат спрятаны (BP_Komnaty) и не светят
        (bind _gorit (and (not (`Actor.bHidden` (`ActorComponent.GetOwner` _l))) (and (< _dx (`self.Dalnost_sm`)) (and (> (- _lz _gz) -70.0) (< (- _lz _gz) 385.0)))))
        (if (!= _gorit (`SceneComponent.bVisible` _l)) (`SceneComponent.SetVisibility` _l _gorit false))
        (if _gorit
          (`KismetArrayLibrary.Array_Add` (`self.Goryat`) _l)
          (bind _nom (`KismetArrayLibrary.Array_Find` (`self.Lampy`) _l))
          (`KismetArrayLibrary.Array_Set` (`self.Sila_seychas`) _nom (`KismetMathLibrary.FInterpTo_Constant` (`KismetArrayLibrary.Array_Get` (`self.Sila_seychas`) _nom) (`KismetMathLibrary.SelectFloat` 0.0 (`KismetMathLibrary.SelectFloat` (`self.V_polumrake`) 1.0 (`KismetArrayLibrary.Array_Contains` (`self.Tusklye`) (`ActorComponent.GetOwner` _l))) (`KismetArrayLibrary.Array_Contains` (`self.Vyklyucheny`) (`ActorComponent.GetOwner` _l))) (`self.Proshlo`) 5.0) false)
          (bind _dolya (`KismetArrayLibrary.Array_Get` (`self.Sila_seychas`) _nom))
          (bind _s (* (* (`KismetArrayLibrary.Array_Get` (`self.Sila`) _nom) _dolya) (`self.Obshchiy_svet`)))
          (bind _avar (and (< _lz -360.0) (not (`self.Generator_rabotaet`))))
          (bind _vkl (`KismetMathLibrary.SelectFloat` (* (- 1.0 (`self.Avariya`)) _drozh) 1.0 (and (< _lz -360.0) (> (`self.Avariya`) 0.0))))
          (bind _k (`KismetMathLibrary.SelectFloat` (+ 1.8 (* 0.4 (`KismetMathLibrary.Sin` (* _t 2.2)))) (* _vkl (`KismetMathLibrary.SelectFloat` _kapriz_k 1.0 (== _l (`self.Kapriz`)))) _avar))
          (if (< _lz -360.0)
            (`LightComponent.SetUseTemperature` _l (not _avar))
            (`LightComponent.SetLightColor` _l (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 1.0 0.1 0.04 1.0) (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 1.0) _avar) true))
          (`LightComponent.SetIntensity` _l (* _s _k))
          (bind _luch (`KismetArrayLibrary.Array_Get` (`self.Luchi`) _nom))
          (if (`KismetSystemLibrary.IsValid` _luch)
            (bind _cvet (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 1.0 0.07 0.03 1.0) (`KismetMathLibrary.MakeColor` 1.0 0.56 0.24 1.0) _avar))
            (`MaterialInstanceDynamic.SetVectorParameterValue` _luch "Tsvet" _cvet)
            (`MaterialInstanceDynamic.SetScalarParameterValue` _luch "Yarkost" (* (* _k _dolya) (`self.Sila_lucha`)))
            (bind _pl (`KismetArrayLibrary.Array_Get` (`self.Plafony`) _nom))
            (`MaterialInstanceDynamic.SetVectorParameterValue` _pl "Tsvet" _cvet)
            (`MaterialInstanceDynamic.SetScalarParameterValue` _pl "Yarkost" (* (* _k _dolya) 7.0))))))))
"""
def zapisat(dsl):
    r = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Write', json.dumps(dict(assetPath=ob(P), scope='EventGraph', dsl=dsl))); print('ERR', str(r.get_editor_property('error'))[:1500], str(r.get_editor_property('value'))[:700]); B.compile_blueprint(b)

i = DSL.index('(event `self.ReceiveBeginPlay`'); SOB = DSL[:i]
if 'Zadat_kachestvo' not in str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(P), scope='EventGraph'))).get_editor_property('value')): zapisat(SOB)
zapisat(DSL)
B.set_blueprint_variable_instance_editable(b, 'Kachestvo', True); B.remove_unused_variables(b); B.compile_blueprint(b); EAL.save_asset(P); print(bad)
