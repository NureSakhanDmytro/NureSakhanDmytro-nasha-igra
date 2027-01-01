# Смена клавиш: даёт каждой клавише имя для настроек Enhanced Input и собирает библиотеку Klavishi, у которой спрашивают клавишу и её название.
# Запускать до nastroyki.py. Можно запускать сколько угодно раз
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender'))
exec(open(os.path.join(KOR, 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
N = '/Game/NashaIgra/Nastroyki'
# Ходьба и прыжок лежали в шаблоне Epic, его файлы не меняем. Берём копию себе, BP_Nastroyki ставит её вместо шаблонной
if not EAL.does_asset_exist(N+'/IMC_Khodba'): EAL.duplicate_asset('/Game/Input/IMC_Default', N+'/IMC_Khodba')
for n, kl in (('Grafika', 'G'), ('Inventar', 'I')):
    if not EAL.does_asset_exist(f'{N}/IA_{n}'): EAL.duplicate_asset('/Game/NashaIgra/Personazh/IA_Kurtka', f'{N}/IA_{n}')
    EAL.save_asset(f'{N}/IA_{n}', False)
    if not EAL.does_asset_exist(f'{N}/IMC_{n}'): AT.create_asset('IMC_'+n, N, unreal.InputMappingContext, unreal.InputMappingContext_Factory())
    g = unreal.load_asset(f'{N}/IMC_{n}'); G = unreal.Key(); G.import_text(kl)
    if any(not m.get_editor_property('action') for m in g.get_editor_property('default_key_mappings').get_editor_property('mappings')): g.unmap_all()
    if not g.get_editor_property('default_key_mappings').get_editor_property('mappings'): g.map_key(unreal.load_asset(f'{N}/IA_{n}'), G)
IMENA = {N+'/IMC_Khodba': dict(W='Vverkh', S='Vniz', A='Vlevo', D='Vpravo', SpaceBar='Pryzhok'), '/Game/NashaIgra/Personazh/IMC_Personazh': dict(LeftShift='Beg', E='Ispolzovat', RightMouseButton='Kamera', P='Kurtka'),
         '/Game/NashaIgra/Vyzhivanie/IMC_Bez_kurtki': dict(P='Kurtka_pusto'), N+'/IMC_Grafika': dict(G='Grafika'), N+'/IMC_Inventar': dict(I='Inventar')}
for p, im in IMENA.items():
    a = unreal.load_asset(p); d = a.get_editor_property('default_key_mappings'); ms = list(d.get_editor_property('mappings')); est = 0
    for m in ms:
        k = m.get_editor_property('key').export_text().strip('"')
        if k in im:
            o = m.get_editor_property('player_mappable_key_settings') or unreal.new_object(unreal.PlayerMappableKeySettings, a, 'Klavisha_'+im[k])
            o.set_editor_property('name', im[k]); o.set_editor_property('display_name', im[k]); m.set_editor_property('setting_behavior', unreal.PlayerMappableKeySettingBehaviors.OVERRIDE_SETTINGS); m.set_editor_property('player_mappable_key_settings', o); est += 1
    d.set_editor_property('mappings', ms); a.set_editor_property('default_key_mappings', d); EAL.save_asset(p, False); print(p, est, 'iz', len(im))

L = N+'/Klavishi'; 
if not EAL.does_asset_exist(L): AT.create_asset('Klavishi', N, unreal.Blueprint, unreal.BlueprintFunctionLibraryFactory())
KEY = lambda k: f'(struct :`KeyName` {k})'
NAZV = dict(SpaceBar='Пробел', LeftShift='Shift', RightShift='Правый Shift', LeftControl='Ctrl', RightControl='Правый Ctrl', LeftAlt='Alt', RightAlt='Правый Alt', Enter='Enter', BackSpace='Backspace', CapsLock='Caps Lock',
            LeftMouseButton='Левая кнопка мыши', RightMouseButton='Правая кнопка мыши', MiddleMouseButton='Средняя кнопка мыши', ThumbMouseButton='Боковая кнопка мыши', ThumbMouseButton2='Вторая боковая кнопка')
tel = '(return (`KismetTextLibrary.Conv_TextToString` (`KismetInputLibrary.Key_GetDisplayName` Klavisha)))'
for k, v in reversed(list(NAZV.items())): tel = f'(if (`KismetInputLibrary.EqualEqual_KeyKey` Klavisha {KEY(k)}) (return "{v}") (else {tel}))'
zap = '(return (struct))'
for n, k in dict(Vverkh='W', Vniz='S', Vlevo='A', Vpravo='D', Beg='LeftShift', Pryzhok='SpaceBar', Ispolzovat='E', Kurtka='P', Kamera='RightMouseButton', Grafika='G', Inventar='I').items(): zap = f'(if (== Imya "{n}") (return {KEY(k)}) (else {zap}))'
DSL = f"""(fn `Klavisha` (params (Imya :type Name)) (returns (Klavisha :type "Key Structure"))
  ; Какую клавишу игрок назначил этому делу. Имена: Vverkh, Vniz, Vlevo, Vpravo, Beg, Pryzhok, Ispolzovat, Kurtka, Kamera, Grafika, Inventar
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (if (`KismetSystemLibrary.IsValid` _pc)
    (bind _n (`EnhancedInputLocalPlayerSubsystem.GetUserSettings` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc)))
    (if (`KismetSystemLibrary.IsValid` _n)
      (bind _p (`EnhancedInputUserSettings.GetActiveKeyProfile` _n))
      (if (`KismetSystemLibrary.IsValid` _p)
        (bind (_klavishi _skolko) (`EnhancedPlayerMappableKeyProfile.GetMappedKeysInRow` _p Imya))
        (for _k _klavishi
          (if (`KismetInputLibrary.Key_IsValid` _k) (return _k))))))
  ; Меню настроек на этом уровне нет: обычная клавиша
  {zap})

(fn `Nazvanie` (params (Klavisha :type "Key Structure")) (returns (Slovo :type String))
  ; Как показать клавишу на экране
  {tel})

(fn `Podpis` (params (Imya :type Name)) (returns (Slovo :type String))
  ; Название клавиши для этого дела. Берите его в подсказки вместо букв E, P и G
  (return (`self.Nazvanie` (`self.Klavisha` Imya))))
"""
F = lambda t, a: unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintToolset', t, json.dumps(a))
for f in ('Klavisha', 'Nazvanie', 'Podpis'):
    if f not in [str(x) for x in B.list_graph_names(unreal.load_asset(L))]: B.add_function_graph(unreal.load_asset(L), f)
r = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Write', json.dumps(dict(assetPath=ob(L), dsl=DSL))); print(str(r.get_editor_property('error') or 'ok')[:1800])
for f in ('Klavisha', 'Nazvanie', 'Podpis'): F('SetFunctionFlags', dict(blueprint=dict(refPath=ob(L)), functionName=f, flags=dict(bIsPure=True)))
B.compile_blueprint(unreal.load_asset(L)); EAL.save_asset(L)
print('gotovo', bad)
