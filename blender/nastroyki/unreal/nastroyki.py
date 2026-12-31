# Собирает меню настроек: окно WBP_Nastroyki, BP_Nastroyki, сохранение Zapis_nastroek и громкость музыки отдельно от звуков.
# Запуск из редактора, плагины ToolsetRegistry, EditorToolset, BlueprintToolsets. Можно запускать сколько угодно раз: окно собирается заново
import unreal, os
KOR = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender'))
exec(open(os.path.join(KOR, 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
N = '/Game/NashaIgra/Nastroyki'; UM = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)

# --- звук: у музыки свой класс, всё остальное играет через Master движка ---
for n, c, f in (('SC_Muzyka', unreal.SoundClass, unreal.SoundClassFactory), ('Mix_Gromkost', unreal.SoundMix, unreal.SoundMixFactory)):
    if not EAL.does_asset_exist(f'{N}/{n}'): AT.create_asset(n, N, c, f())
muz = unreal.load_asset(N+'/SC_Muzyka'); q = muz.get_editor_property('properties'); q.set_editor_property('is_music', True); muz.set_editor_property('properties', q); EAL.save_asset(N+'/SC_Muzyka')
mix = unreal.load_asset(N+'/Mix_Gromkost'); [mix.set_editor_property(k, v) for k, v in dict(initial_delay=0.0, fade_in_time=0.0, duration=-1.0, fade_out_time=0.0).items()]; EAL.save_asset(N+'/Mix_Gromkost')
ZV = '/Game/NashaIgra/Zvuki/BP_Zvuki'; z = shablon(unreal.load_asset(ZV), 'Muzyka')
if z.get_editor_property('sound_class_override') != muz:      # is_ui_sound: музыка слышна и на паузе, иначе громкость не подобрать
    z.set_editor_property('sound_class_override', muz); z.set_editor_property('is_ui_sound', True); B.compile_blueprint(unreal.load_asset(ZV)); EAL.save_asset(ZV)

# --- что запоминаем. Качество графики лежит отдельно, в сохранении Grafika, размер окна хранит сам Unreal ---
Z = N+'/Zapis_nastroek'; z = bpnew(Z, unreal.SaveGame); D = unreal.get_default_object
for a in (('Obshchaya', 'Общая громкость, от 0 до 1'), ('Muzyka', 'Громкость музыки, от 0 до 1'), ('Zvuki', 'Громкость звуков, от 0 до 1')): var(z, a[0], 'r', a[1], True)
B.compile_blueprint(z); [D(gen(Z)).set_editor_property(k, 1.0) for k in ('Obshchaya', 'Muzyka', 'Zvuki')]; EAL.save_asset(Z)

# --- окно ---
W = N+'/WBP_Nastroyki'
if not EAL.does_asset_exist(W): UM.create_widget_blueprint(N, 'WBP_Nastroyki', unreal.UserWidget)
w = unreal.load_asset(W); u = unreal; HA = u.HorizontalAlignment; VA = u.VerticalAlignment; TR = ob(W)+':WidgetTree.'
def vid(cls, n, kuda=None, peremennaya=False, **slot):
    o = unreal.find_object(None, TR+n)
    if not o:
        UM.create_and_add_widget(w, cls, n, kuda); o = unreal.load_object(None, TR+n)
    UM.toggle_widget_as_variable(w, o, peremennaya)
    for k, v in slot.items(): o.slot.set_editor_property(k, v)
    return o
SH = unreal.load_object(None, '/Game/NashaIgra/Obshchee/Zadachi/WBP_Zadacha.WBP_Zadacha:WidgetTree.Nadpis').get_editor_property('font')
cv = lambda r, g, b, a=1.0: u.SlateColor(specified_color=u.LinearColor(r, g, b, a))
def tekst(n, kuda, t, razmer=17, zhirnyy=False, cvet=(1, 1, 1), **kw):
    o = vid(u.TextBlock, n, kuda, **kw); f = SH.copy(); f.set_editor_property('size', razmer); f.set_editor_property('typeface_font_name', 'Bold' if zhirnyy else 'Regular')
    o.set_editor_property('font', f); o.set_editor_property('text', t); o.set_editor_property('color_and_opacity', cv(*cvet)); return o
def shirina(o, x): o.set_editor_property('override_width_override', True); o.set_editor_property('width_override', x)
FILL = u.SlateChildSize(value=1.0, size_rule=u.SlateSizeRule.FILL); GOL = (.55, .78, 1.0)
koren = vid(u.Overlay, 'Koren'); koren.set_editor_property('visibility', u.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
tekst('Podskazka', koren, 'Esc или Tab: настройки', 15, True, peremennaya=True, horizontal_alignment=HA.H_ALIGN_LEFT, vertical_alignment=VA.V_ALIGN_TOP, padding=u.Margin(28, 158, 0, 0))
menyu = vid(u.Overlay, 'Menyu', koren, True, horizontal_alignment=HA.H_ALIGN_FILL, vertical_alignment=VA.V_ALIGN_FILL); menyu.set_editor_property('visibility', u.SlateVisibility.COLLAPSED)
t = vid(u.Border, 'Ten', menyu, horizontal_alignment=HA.H_ALIGN_FILL, vertical_alignment=VA.V_ALIGN_FILL); t.set_editor_property('brush_color', u.LinearColor(0, 0, 0, .45))
r = vid(u.SizeBox, 'Razmer', menyu, horizontal_alignment=HA.H_ALIGN_CENTER, vertical_alignment=VA.V_ALIGN_CENTER); shirina(r, 700.0)
l = vid(u.Border, 'List', r); l.set_editor_property('brush_color', u.LinearColor(.012, .02, .032, .94)); l.set_editor_property('padding', u.Margin(40, 28, 40, 30))
st = vid(u.VerticalBox, 'Stolbik', l)
tekst('Zagolovok', st, 'Настройки', 30, True, padding=u.Margin(0, 0, 0, 10))
razdel = lambda n, t: tekst(n, st, t, 15, True, GOL, padding=u.Margin(0, 16, 0, 6))
def ryad(n, nazvanie):
    h = vid(u.HorizontalBox, 'Ryad_'+n, st, n == 'Kachestvo', padding=u.Margin(0, 5, 0, 5)); tekst('Imya_'+n, h, nazvanie, size=FILL, vertical_alignment=VA.V_ALIGN_CENTER); return h
def polzunok(n, nazvanie):
    h = ryad(n, nazvanie); b = vid(u.SizeBox, 'Shir_'+n, h, vertical_alignment=VA.V_ALIGN_CENTER); shirina(b, 260.0)
    s = vid(u.Slider, 'Polzunok_'+n, b, True); [s.set_editor_property(k, v) for k, v in dict(value=1.0, step_size=.05, is_focusable=False, slider_bar_color=u.LinearColor(.25, .33, .42, 1), slider_handle_color=u.LinearColor(1, 1, 1, 1)).items()]
    y = s.get_editor_property('widget_style').copy(); y.set_editor_property('bar_thickness', 6.0)
    for im in ('normal_thumb_image', 'hovered_thumb_image'): i = y.get_editor_property(im).copy(); i.set_editor_property('image_size', u.DeprecateSlateVector2D(14, 24)); y.set_editor_property(im, i)
    s.set_editor_property('widget_style', y)
    b = vid(u.SizeBox, 'Shir2_'+n, h, vertical_alignment=VA.V_ALIGN_CENTER); shirina(b, 80.0); c = tekst('Skolko_'+n, b, '100%', peremennaya=True); c.set_editor_property('justification', u.TextJustify.RIGHT)
def knopka(n, kuda, t, razmer=17, **kw):
    k = vid(u.Button, n, kuda, True, **kw); k.set_editor_property('is_focusable', False); k.set_editor_property('background_color', u.LinearColor(.16, .24, .34, 1)); tekst('Znak_'+n, k, t, razmer, True, padding=u.Margin(12, 3, 12, 4)); return k
def vybor(n, nazvanie):
    h = ryad(n, nazvanie); knopka('Nazad_'+n, h, '<'); b = vid(u.SizeBox, 'Shir_'+n, h, vertical_alignment=VA.V_ALIGN_CENTER); shirina(b, 230.0)
    c = tekst('Skolko_'+n, b, '', peremennaya=True); c.set_editor_property('justification', u.TextJustify.CENTER); knopka('Vpered_'+n, h, '>')
razdel('Razdel_zvuk', 'ЗВУК'); [polzunok(*a) for a in (('Obshchaya', 'Общая громкость'), ('Muzyka', 'Музыка'), ('Zvuki', 'Звуки'))]
razdel('Razdel_ekran', 'ИЗОБРАЖЕНИЕ'); vybor('Kachestvo', 'Качество графики'); vybor('Ekran', 'Экран')
razdel('Razdel_klavishi', 'УПРАВЛЕНИЕ')
KL = (('W A S D или стрелки', 'Идти'), ('Shift', 'Бежать'), ('Пробел', 'Прыгнуть'), ('E', 'Взять, поговорить, чинить (держать)'), ('1, 2, 3', 'Выбрать ответ в разговоре'), ('P', 'Надеть или снять куртку'),
      ('Правая кнопка мыши', 'Повернуть камеру'), ('Колёсико мыши', 'Приблизить или отдалить'), ('G', 'Сменить качество графики'), ('Esc или Tab', 'Открыть или закрыть настройки'))
h = vid(u.HorizontalBox, 'Klavishi', st); tekst('Klavishi_kakie', h, '\n'.join(a for a, _ in KL), 15, True, padding=u.Margin(0, 0, 28, 0)); tekst('Klavishi_chto', h, '\n'.join(b for _, b in KL), 15, cvet=(.8, .84, .9))
knopka('Zakryt', st, 'Вернуться в игру', 17, padding=u.Margin(0, 24, 0, 0))
for a in (('Obshchaya', 'r', 'Общая громкость, от 0 до 1'), ('Muzyka', 'r', 'Громкость музыки, от 0 до 1'), ('Zvuki', 'r', 'Громкость звуков, от 0 до 1'), ('Ekran', 'i', '0: весь экран, 1 и дальше: окно, чем больше число, тем больше окно'), ('Otkryto', 'b', 'Меню открыто, игра на паузе'),
          ('Kursor_byl', 'b', 'Был ли виден курсор до меню')): var(w, *a)
UM.compile_widget_blueprint(w)
graf = str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(W), scope='EventGraph'))).get_editor_property('value'))
for n, e, c in [('Polzunok_'+x, e, u.Slider) for x in ('Obshchaya', 'Muzyka', 'Zvuki') for e in ('OnValueChanged', 'OnMouseCaptureEnd')]+[(x, 'OnClicked', u.Button) for x in ('Nazad_Kachestvo', 'Vpered_Kachestvo', 'Nazad_Ekran', 'Vpered_Ekran', 'Zakryt')]:
    if f'{n}.{e}' not in graf: UM.bind_to_event_property(w, e, n, c)
UM.compile_widget_blueprint(w)

SV = '/Game/NashaIgra/Korabl/BP_Svet_korablya'; ZG = '/Game/NashaIgra/Korabl/Zapis_grafiki'; SHAG = '/Game/NashaIgra/Zvuki/S_Shag_Metall_1.S_Shag_Metall_1'
SHIR = '(`KismetMathLibrary.SelectInt` 1280 (`KismetMathLibrary.SelectInt` 1600 (`KismetMathLibrary.SelectInt` 1920 2560 (== (`self.Ekran`) 3)) (== (`self.Ekran`) 2)) (== (`self.Ekran`) 1))'
polz = lambda n, proba: f"""(event `self.Polzunok_{n}.OnValueChanged` (params (Value :type "Float (single-precision)"))
  (set `self.{n}` Value)
  (`self.Primenit_gromkost`))

(event `self.Polzunok_{n}.OnMouseCaptureEnd`
  {f'(`GameplayStatics.PlaySound2D` "{SHAG}" 0.6)' if proba else ''}
  (`self.Zapisat`))

"""
zapisat(W, f"""; Вызывает BP_Nastroyki один раз в начале игры: вспоминает громкость и прячет меню
(event `Nachat`
  (set `self.Obshchaya` 1.0)
  (set `self.Muzyka` 1.0)
  (set `self.Zvuki` 1.0)
  (if (`GameplayStatics.DoesSaveGameExist` "Nastroyki" 0)
    (bind (_z _ok) (cast `{Z}` (`GameplayStatics.LoadGameFromSlot` "Nastroyki" 0) :!pure true))
    (if _ok
      (set `self.Obshchaya` (`{Z}.Obshchaya` _z))
      (set `self.Muzyka` (`{Z}.Muzyka` _z))
      (set `self.Zvuki` (`{Z}.Zvuki` _z))))
  (`Slider.SetValue` (`self.Polzunok_Obshchaya`) (`self.Obshchaya`))
  (`Slider.SetValue` (`self.Polzunok_Muzyka`) (`self.Muzyka`))
  (`Slider.SetValue` (`self.Polzunok_Zvuki`) (`self.Zvuki`))
  (`GameplayStatics.PushSoundMixModifier` "{ob(N+'/Mix_Gromkost')}")
  (`self.Primenit_gromkost`))

(event `Zapisat`
  (bind (_n _nok) (cast `{Z}` (`GameplayStatics.CreateSaveGameObject` "{ob(Z)}_C") :!pure true))
  (if _nok
    (set `{Z}.Obshchaya` _n (`self.Obshchaya`))
    (set `{Z}.Muzyka` _n (`self.Muzyka`))
    (set `{Z}.Zvuki` _n (`self.Zvuki`))
    (`GameplayStatics.SaveGameToSlot` _n "Nastroyki" 0)))

; Квадрат: так половина ползунка слышна примерно как половина громкости. Совсем до нуля нельзя, иначе звук по кругу может пропасть насовсем
(event `Primenit_gromkost`
  (`GameplayStatics.SetSoundMixClassOverride` "{ob(N+'/Mix_Gromkost')}" "{ob(N+'/SC_Muzyka')}" (`KismetMathLibrary.FMax` (`KismetMathLibrary.Square` (* (`self.Obshchaya`) (`self.Muzyka`))) 0.0005) 1.0 0.0 false)
  (`GameplayStatics.SetSoundMixClassOverride` "{ob(N+'/Mix_Gromkost')}" "/Engine/EngineSounds/Master.Master" (`KismetMathLibrary.FMax` (`KismetMathLibrary.Square` (* (`self.Obshchaya`) (`self.Zvuki`))) 0.0005) 1.0 0.0 false)
  (`TextBlock.SetText` (`self.Skolko_Obshchaya`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (* 100.0 (`self.Obshchaya`)))) "%")))
  (`TextBlock.SetText` (`self.Skolko_Muzyka`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (* 100.0 (`self.Muzyka`)))) "%")))
  (`TextBlock.SetText` (`self.Skolko_Zvuki`) (`KismetTextLibrary.Conv_StringToText` (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.Round` (* 100.0 (`self.Zvuki`)))) "%"))))

; Открыть или закрыть. Пока меню открыто, игра стоит на паузе
(event `Pereklyuchit`
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (set `self.Otkryto` (not (`self.Otkryto`)))
  (if (`self.Otkryto`)
    (`Widget.SetVisibility` (`self.Podskazka`) "Collapsed")
    (set `self.Kursor_byl` (`PlayerController.bShowMouseCursor` _pc))
    (`self.Uznat_ekran`)
    (`self.Pokazat_vybor`)
    (`Widget.SetVisibility` (`self.Menyu`) "Visible")
    (`GameplayStatics.SetGamePaused` true)
    (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` _pc null "DoNotLock" false false)
    (set `PlayerController.bShowMouseCursor` _pc true)
    (else
      (`Widget.SetVisibility` (`self.Menyu`) "Collapsed")
      (`self.Zapisat`)
      (set `PlayerController.bShowMouseCursor` _pc (`self.Kursor_byl`))
      (`WidgetBlueprintLibrary.SetInputMode_GameOnly` _pc false)
      (`GameplayStatics.SetGamePaused` false))))

; Качество то же самое, что на клавише G: число и команды лежат в BP_Svet_korablya, выбор в сохранении Grafika
(event `Smenit_kachestvo` (params (Na :type Integer))
  (bind (_s _sok) (cast `{SV}` (`GameplayStatics.GetActorOfClass` "{ob(SV)}_C") :!pure true))
  (if _sok
    (set `{SV}.Kachestvo` _s (`KismetMathLibrary.Percent_IntInt` (+ (`{SV}.Kachestvo` _s) Na) 3))
    (`{SV}.Primenit_grafiku` _s)
    (bind (_g _gok) (cast `{ZG}` (`GameplayStatics.CreateSaveGameObject` "{ob(ZG)}_C") :!pure true))
    (if _gok
      (set `{ZG}.Kachestvo` _g (`{SV}.Kachestvo` _s))
      (`GameplayStatics.SaveGameToSlot` _g "Grafika" 0))
    (`self.Pokazat_vybor`)))

; Размеры окна: 1280x720, 1600x900, 1920x1080, 2560x1440. Те, что не меньше монитора, не предлагаем
(event `Smenit_ekran` (params (Na :type Integer))
  (bind _gs (`GameUserSettings.GetGameUserSettings`))
  (bind _monitor (`GameUserSettings.GetDesktopResolution` _gs))
  (bind (_dx _dy) (break `IntPoint` _monitor))
  (bind _vsego (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` 5 4 (and (> _dx 2560) (> _dy 1440))) 3 (and (> _dx 1920) (> _dy 1080))) 2 (and (> _dx 1600) (> _dy 900))) 1 (and (> _dx 1280) (> _dy 720))))
  (set `self.Ekran` (`KismetMathLibrary.Percent_IntInt` (+ (+ (`KismetMathLibrary.Min` (`self.Ekran`) (- _vsego 1)) Na) _vsego) _vsego))
  (if (== (`self.Ekran`) 0)
    (`GameUserSettings.SetScreenResolution` _gs (`GameUserSettings.GetDesktopResolution` _gs))
    (`GameUserSettings.SetFullscreenMode` _gs "WindowedFullscreen")
    (else
      (`GameUserSettings.SetScreenResolution` _gs (make `IntPoint` {SHIR} (/ (* {SHIR} 9) 16)))
      (`GameUserSettings.SetFullscreenMode` _gs "Windowed")))
  (`GameUserSettings.ApplyResolutionSettings` _gs false)
  (`GameUserSettings.ConfirmVideoMode` _gs)
  (`GameUserSettings.SaveSettings` _gs)
  (`self.Pokazat_vybor`))

; Режим 2 это окно
(event `Uznat_ekran`
  (bind _gs (`GameUserSettings.GetGameUserSettings`))
  (bind (_x _y) (break `IntPoint` (`GameUserSettings.GetScreenResolution` _gs)))
  (set `self.Ekran` (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.SelectInt` 1 (`KismetMathLibrary.SelectInt` 2 (`KismetMathLibrary.SelectInt` 3 4 (<= _x 1920)) (<= _x 1600)) (<= _x 1280)) 0 (== (`GameUserSettings.GetFullscreenMode` _gs) 2))))

(event `Pokazat_vybor`
  (bind (_s _sok) (cast `{SV}` (`GameplayStatics.GetActorOfClass` "{ob(SV)}_C") :!pure true))
  (if _sok
    (`TextBlock.SetText` (`self.Skolko_Kachestvo`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "высокое" (`KismetMathLibrary.SelectString` "среднее" "низкое" (== (`{SV}.Kachestvo` _s) 1)) (== (`{SV}.Kachestvo` _s) 0))))
    (else (`Widget.SetVisibility` (`self.Ryad_Kachestvo`) "Collapsed")))
  (`TextBlock.SetText` (`self.Skolko_Ekran`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "весь экран" (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "окно " (`KismetStringLibrary.Conv_IntToString` {SHIR})) (`KismetStringLibrary.Concat_StrStr` " x " (`KismetStringLibrary.Conv_IntToString` (/ (* {SHIR} 9) 16)))) (== (`self.Ekran`) 0)))))

{polz('Obshchaya', True)}{polz('Muzyka', False)}{polz('Zvuki', True)}(event `self.Nazad_Kachestvo.OnClicked` (`self.Smenit_kachestvo` 1))

(event `self.Vpered_Kachestvo.OnClicked` (`self.Smenit_kachestvo` 2))

(event `self.Nazad_Ekran.OnClicked` (`self.Smenit_ekran` -1))

(event `self.Vpered_Ekran.OnClicked` (`self.Smenit_ekran` 1))

(event `self.Zakryt.OnClicked` (`self.Pereklyuchit`))
""")

# --- BP_Nastroyki: создаёт окно и слушает клавиши. Esc в редакторе останавливает игру, поэтому есть и Tab ---
P = N+'/BP_Nastroyki'; b = bpnew(P, unreal.Actor); var(b, 'Okno', 'UserWidget Object Reference', 'Окно меню WBP_Nastroyki'); B.compile_blueprint(b)
t = D(gen(P)).get_editor_property('primary_actor_tick'); t.set_editor_property('tick_even_when_paused', True); D(gen(P)).set_editor_property('primary_actor_tick', t)
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  (set `self.Okno` (`|CreateWidget` "{ob(W)}_C" (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` (`self.Okno`) 50)
  (bind (_w _ok) (cast `{W}` (`self.Okno`) :!pure true))
  (if _ok
    (`{W}.Nachat` _w)
    (`KismetSystemLibrary.Delay` 12.0)
    (`Widget.SetVisibility` (`{W}.Podskazka` _w) "Collapsed")))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (if (or (`PlayerController.WasInputKeyJustPressed` _pc "Escape") (`PlayerController.WasInputKeyJustPressed` _pc "Tab"))
    (bind (_w _ok) (cast `{W}` (`self.Okno`) :!pure true))
    (if _ok (`{W}.Pereklyuchit` _w))))
""")
G = '/Game/NashaIgra/Obshchee/BP_IgraGameMode'      # меню появляется на любом уровне с этим режимом игры, сам уровень менять не нужно
zapisat(G, f"""(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
  (`|SpawnActorFromClass` "{ob(P)}_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0) (`KismetMathLibrary.MakeRotator` 0.0) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))
""")
print('gotovo', bad)
