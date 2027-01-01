# Собирает меню настроек с вкладками «Звук», «Изображение», «Управление»: окно WBP_Nastroyki, BP_Nastroyki, сохранение Zapis_nastroek и громкость музыки отдельно от звуков.
# Запуск из редактора, плагины ToolsetRegistry, EditorToolset, BlueprintToolsets. Можно запускать сколько угодно раз: окно собирается заново. Сначала klavishi.py, korabl/unreal/bp_svet.py и inventar/unreal/inventar.py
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
r = vid(u.SizeBox, 'Razmer', menyu, horizontal_alignment=HA.H_ALIGN_CENTER, vertical_alignment=VA.V_ALIGN_CENTER); shirina(r, 760.0)
l = vid(u.Border, 'List', r); l.set_editor_property('brush_color', u.LinearColor(.012, .02, .032, .94)); l.set_editor_property('padding', u.Margin(40, 28, 40, 30))
st = vid(u.VerticalBox, 'Stolbik', l)
tekst('Zagolovok', st, 'Настройки', 30, True, padding=u.Margin(0, 0, 0, 14))
vkl = vid(u.HorizontalBox, 'Vkladki', st, padding=u.Margin(0, 0, 0, 16))
vys = vid(u.SizeBox, 'Vysota', st); vys.set_editor_property('override_height_override', True); vys.set_editor_property('height_override', 506.0)     # одна высота у всех вкладок, чтобы окно не прыгало
sw = vid(u.WidgetSwitcher, 'Stranitsy', vys, True); zvuk, ekran, upr = (vid(u.VerticalBox, 'Stranitsa_'+n, sw) for n in ('zvuk', 'ekran', 'upravlenie')); st_okna = st; st = zvuk
PAD = 9
def ryad(n, nazvanie):
    h = vid(u.HorizontalBox, 'Ryad_'+n, st, n == 'Ekran', padding=u.Margin(0, PAD, 0, PAD)); tekst('Imya_'+n, h, nazvanie, size=FILL, vertical_alignment=VA.V_ALIGN_CENTER); return h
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
for i, t in enumerate(('Звук', 'Изображение', 'Управление')): knopka(f'Vkladka_{i}', vkl, t, 18, size=FILL, padding=u.Margin(0, 0, 0 if i == 2 else 8, 0))
[polzunok(*a) for a in (('Obshchaya', 'Общая громкость'), ('Muzyka', 'Музыка'), ('Zvuki', 'Звуки'))]
st = vid(u.VerticalBox, 'Grafika', ekran, True); vybor('Kachestvo', 'Общее качество'); tekst('Pro_kachestvo', st, '', 14, cvet=(.6, .68, .78), peremennaya=True, padding=u.Margin(0, 0, 0, 12))
CHASTI = (('Teni', 'Тени', 'ие'), ('Kartinka', 'Качество картинки', 'ое'), ('Tekstury', 'Текстуры', 'ие')); [vybor(*a[:2]) for a in CHASTI]
st = ekran; vybor('Ekran', 'Экран')
# Управление. Имена дел те же, что в klavishi.py. InputKeySelector ловит клавишу, а её название пишет наш текст поверх него
DELA = (('Vverkh', 'Идти вверх'), ('Vniz', 'Идти вниз'), ('Vlevo', 'Идти влево'), ('Vpravo', 'Идти вправо'), ('Beg', 'Бежать'), ('Pryzhok', 'Прыгнуть'), ('Ispolzovat', 'Взять, поговорить, чинить'), ('Kurtka', 'Надеть или снять куртку'), ('Inventar', 'Открыть инвентарь'), ('Kamera', 'Повернуть камеру'), ('Grafika', 'Сменить качество графики'))
NELZYA = ('One', 'Two', 'Three', 'Escape', 'Tab', 'Up', 'Down', 'Left', 'Right', 'MouseScrollUp', 'MouseScrollDown', 'MouseWheelAxis')
def klyuch(k): x = u.Key(); x.import_text(k); return x
st = upr; PAD = 2
for n, t in DELA:
    b = vid(u.SizeBox, 'Shir_kl_'+n, ryad('kl_'+n, t), vertical_alignment=VA.V_ALIGN_CENTER); shirina(b, 270.0); b.set_editor_property('override_height_override', True); b.set_editor_property('height_override', 32.0); o = vid(u.Overlay, 'Sloy_'+n, b)
    k = vid(u.InputKeySelector, 'Klavisha_'+n, o, True, horizontal_alignment=HA.H_ALIGN_FILL, vertical_alignment=VA.V_ALIGN_FILL)
    for a, v in dict(allow_modifier_keys=True, allow_gamepad_keys=False, key_selection_text=' ', no_key_specified_text=' ', escape_keys=[klyuch('Escape'), klyuch('Tab')]).items(): k.set_editor_property(a, v)
    y = k.get_editor_property('widget_style').copy()
    for a, c in (('normal', (.07, .11, .17)), ('hovered', (.14, .22, .32)), ('pressed', (.05, .08, .12))): q = y.get_editor_property(a).copy(); q.set_editor_property('tint_color', cv(*c)); y.set_editor_property(a, q)
    k.set_editor_property('widget_style', y)
    c = tekst('Nazvana_'+n, o, '', 16, True, peremennaya=True, horizontal_alignment=HA.H_ALIGN_CENTER, vertical_alignment=VA.V_ALIGN_CENTER); c.set_editor_property('visibility', u.SlateVisibility.HIT_TEST_INVISIBLE)
tekst('Soobshchenie', upr, '', 15, True, GOL, peremennaya=True, padding=u.Margin(0, 10, 0, 8))
h = vid(u.HorizontalBox, 'Niz_upravleniya', upr); c = tekst('Pro_klavishi', h, 'Стрелки: тоже идти. Колёсико: ближе и дальше.\n1, 2, 3: ответы. Esc или Tab: эти настройки.', 14, cvet=(.6, .68, .78), size=FILL, vertical_alignment=VA.V_ALIGN_CENTER)
knopka('Kak_bylo', h, 'Вернуть как было', 15, vertical_alignment=VA.V_ALIGN_CENTER)
# Новое дело создаётся в самом низу. Ставит строки по порядку DELA, под ними сообщение и подсказку
for n in ['Ryad_kl_'+x for x, _ in DELA]+['Soobshchenie', 'Niz_upravleniya']:
    o = u.load_object(None, TR+n); bylo = {k: o.slot.get_editor_property(k) for k in ('padding', 'size', 'horizontal_alignment', 'vertical_alignment')}; upr.add_child(o); [o.slot.set_editor_property(k, v) for k, v in bylo.items()]
knopka('Zakryt', st_okna, 'Вернуться в игру', 17, padding=u.Margin(0, 18, 0, 0))
for a in (('Obshchaya', 'r', 'Общая громкость, от 0 до 1'), ('Muzyka', 'r', 'Громкость музыки, от 0 до 1'), ('Zvuki', 'r', 'Громкость звуков, от 0 до 1'), ('Ekran', 'i', '0: весь экран, 1 и дальше: окно, чем больше число, тем больше окно'), ('Otkryto', 'b', 'Меню открыто, игра на паузе'), ('Dela', 'Array of Name', 'Дела, для которых можно выбрать клавишу'), ('Nazvaniya', 'Array of String', 'Как эти дела называются на экране, порядок как в Dela'), ('Staraya', 'Key Structure', 'Какая клавиша была у дела до смены'), ('Nelzya', 'Array of Key Structure', 'Клавиши, которые нужны самой игре: их назначить нельзя'),
          ('Kursor_byl', 'b', 'Был ли виден курсор до меню')): var(w, *a)
UM.compile_widget_blueprint(w)
KNOPKI = [a+x for x in ('Kachestvo', 'Teni', 'Kartinka', 'Tekstury', 'Ekran') for a in ('Nazad_', 'Vpered_')]+['Vkladka_0', 'Vkladka_1', 'Vkladka_2', 'Kak_bylo', 'Zakryt']
graf = str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(W), scope='EventGraph'))).get_editor_property('value'))
for n, e, c in [('Polzunok_'+x, e, u.Slider) for x in ('Obshchaya', 'Muzyka', 'Zvuki') for e in ('OnValueChanged', 'OnMouseCaptureEnd')]+[(x, 'OnClicked', u.Button) for x in KNOPKI]+[('Klavisha_'+x, e, u.InputKeySelector) for x, _ in DELA for e in ('OnKeySelected', 'OnIsSelectingKeyChanged')]:
    if f'{n}.{e}' not in graf: UM.bind_to_event_property(w, e, n, c)
UM.compile_widget_blueprint(w); d = D(gen(W)); d.set_editor_property('Dela', [a for a, _ in DELA]); d.set_editor_property('Nazvaniya', [b for _, b in DELA]); d.set_editor_property('Nelzya', [klyuch(k) for k in NELZYA])

KV = N+'/Klavishi'; TXT = lambda x: f'(`KismetTextLibrary.Conv_StringToText` {x})'; SKL = lambda *a: a[0] if len(a) == 1 else f'(`KismetStringLibrary.Concat_StrStr` {a[0]} {SKL(*a[1:])})'
SV = '/Game/NashaIgra/Korabl/BP_Svet_korablya'; GER = '/Game/NashaIgra/Personazh/BP_Personazh'; INV = '/Game/NashaIgra/Resursy/Inventar/BP_Inventar'; KLV = '/Game/NashaIgra/Personazh/WBP_Klavisha'; SHAG = '/Game/NashaIgra/Zvuki/S_Shag_Metall_1.S_Shag_Metall_1'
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
  (`self.Primenit_gromkost`)
  (`self.Otkryt_vkladku` 0))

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
    (bind (_i _iok) (cast `{INV}` (`GameplayStatics.GetActorOfClass` "{ob(INV)}_C") :!pure true))
    (if _iok (`{INV}.Zakryt` _i))
    (set `self.Kursor_byl` (`PlayerController.bShowMouseCursor` _pc))
    (`self.Uznat_ekran`)
    (`self.Pokazat_vybor`)
    (`self.Pokazat_klavishi`)
    (`TextBlock.SetText` (`self.Soobshchenie`) "Нажмите на клавишу справа, потом на новую")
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

(event `Otkryt_vkladku` (params (Kakuyu :type Integer))
  (`WidgetSwitcher.SetActiveWidgetIndex` (`self.Stranitsy`) Kakuyu)
{chr(10).join(f'  (`Button.SetBackgroundColor` (`self.Vkladka_{i}`) (`KismetMathLibrary.SelectColor` (`KismetMathLibrary.MakeColor` 0.2 0.42 0.68 1.0) (`KismetMathLibrary.MakeColor` 0.07 0.1 0.15 1.0) (== Kakuyu {i})))' for i in range(3))})

; Числа и команды лежат в BP_Svet_korablya, выбор в сохранении Grafika. Общее качество то же самое, что на клавише G, и ставит сразу всё
(event `Smenit_kachestvo` (params (Na :type Integer))
  (bind (_s _sok) (cast `{SV}` (`GameplayStatics.GetActorOfClass` "{ob(SV)}_C") :!pure true))
  (if _sok
    (`{SV}.Zadat_kachestvo` _s (`KismetMathLibrary.Percent_IntInt` (+ (`{SV}.Kachestvo` _s) Na) 3))
    (`self.Pokazat_vybor`)))

{''.join(f'''(event `Smenit_{x}` (params (Na :type Integer))
  (bind (_s _sok) (cast `{SV}` (`GameplayStatics.GetActorOfClass` "{ob(SV)}_C") :!pure true))
  (if _sok
    (set `{SV}.{x}` _s (`KismetMathLibrary.Percent_IntInt` (+ (`{SV}.{x}` _s) Na) 3))
    (`{SV}.Primenit_grafiku` _s)
    (`{SV}.Zapisat_grafiku` _s)
    (`self.Pokazat_vybor`)))

''' for x, _, _ in CHASTI)}; Размеры окна: 1280x720, 1600x900, 1920x1080, 2560x1440. Те, что не меньше монитора, не предлагаем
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
    (`TextBlock.SetText` (`self.Skolko_Kachestvo`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` (`KismetMathLibrary.SelectString` "высокое" (`KismetMathLibrary.SelectString` "среднее" "низкое" (== (`{SV}.Kachestvo` _s) 1)) (== (`{SV}.Kachestvo` _s) 0)) "своё" (and (== (`{SV}.Teni` _s) (`{SV}.Kachestvo` _s)) (and (== (`{SV}.Kartinka` _s) (`{SV}.Kachestvo` _s)) (== (`{SV}.Tekstury` _s) (`{SV}.Kachestvo` _s)))))))
{chr(10).join(f'    (`TextBlock.SetText` (`self.Skolko_{x}`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "высок{o}" (`KismetMathLibrary.SelectString` "средн{e}" "низк{o}" (== (`{SV}.{x}` _s) 1)) (== (`{SV}.{x}` _s) 0))))' for x, o, e in (('Teni', 'ие', 'ие'), ('Kartinka', 'ое', 'ее'), ('Tekstury', 'ие', 'ие')))}
    (else (`Widget.SetVisibility` (`self.Grafika`) "Collapsed")))
  (`TextBlock.SetText` (`self.Skolko_Ekran`) (`KismetTextLibrary.Conv_StringToText` (`KismetMathLibrary.SelectString` "весь экран" (`KismetStringLibrary.Concat_StrStr` (`KismetStringLibrary.Concat_StrStr` "окно " (`KismetStringLibrary.Conv_IntToString` {SHIR})) (`KismetStringLibrary.Concat_StrStr` " x " (`KismetStringLibrary.Conv_IntToString` (/ (* {SHIR} 9) 16)))) (== (`self.Ekran`) 0)))))

{polz('Obshchaya', True)}{polz('Muzyka', False)}{polz('Zvuki', True)}; Названия клавиш в меню и подсказка про куртку в углу
(event `Pokazat_klavishi`
{chr(10).join(f'  (`TextBlock.SetText` (`self.Nazvana_{x}`) {TXT(f"(`{KV}.Podpis` {chr(34)}{x}{chr(34)})")})' for x, _ in DELA)}
  (`TextBlock.SetText` (`self.Pro_kachestvo`) {TXT(SKL('"Меняет сразу всё, как клавиша "', f'(`{KV}.Podpis` "Grafika")', '". Ниже то же самое по отдельности"'))})
  (bind (_g _gok) (cast `{GER}` (`GameplayStatics.GetPlayerPawn` 0) :!pure true))
  (if _gok
    (if (`KismetSystemLibrary.IsValid` (`{GER}.Okno_klavishi` _g))
      (`{KLV}.PokazatKurtku` (`{GER}.Okno_klavishi` _g) (`{GER}.Kurtka_rasstegnuta` _g)))))

; Записать клавишу в настройки Enhanced Input. У куртки есть вторая запись: там, где куртки с собой нет
(event `Postavit` (params (Imya :type Name) (Novaya :type "Key Structure"))
  (bind _n (`EnhancedInputLocalPlayerSubsystem.GetUserSettings` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` (`GameplayStatics.GetPlayerController` 0))))
  (`EnhancedInputUserSettings.MapPlayerKey` _n (make `MapPlayerKeyArgs` :MappingName Imya :Slot "First" :NewKey Novaya))
  (if (== Imya "Kurtka")
    (`EnhancedInputUserSettings.MapPlayerKey` _n (make `MapPlayerKeyArgs` :MappingName "Kurtka_pusto" :Slot "First" :NewKey Novaya))))

; Игрок выбрал клавишу. Если она уже у другого дела, дела меняются клавишами: так ни одно не остаётся без своей
(event `Naznachit` (params (Imya :type Name) (Novaya :type "Key Structure"))
  (set `self.Staraya` (`{KV}.Klavisha` Imya))
  (if (`KismetInputLibrary.Key_IsValid` Novaya)
    (if (`KismetArrayLibrary.Array_Contains` (`self.Nelzya`) Novaya)
      (`TextBlock.SetText` (`self.Soobshchenie`) {TXT(SKL(f'(`{KV}.Nazvanie` Novaya)', '": эта клавиша нужна самой игре, выберите другую"'))})
      (else
        (`TextBlock.SetText` (`self.Soobshchenie`) "Готово, новая клавиша работает")
        (for (_d _i) (`self.Dela`)
          (if (and (!= _d Imya) (`KismetInputLibrary.EqualEqual_KeyKey` (`{KV}.Klavisha` _d) Novaya))
            (`self.Postavit` _d (`self.Staraya`))
            (`TextBlock.SetText` (`self.Soobshchenie`) {TXT(SKL('"Поменялись: «"', '(`KismetArrayLibrary.Array_Get` (`self.Nazvaniya`) _i)', '"» теперь "', f'(`{KV}.Nazvanie` (`self.Staraya`))'))})))
        (`self.Postavit` Imya Novaya)
        (`self.Zapomnit_klavishi`)))))

(event `Zapomnit_klavishi`
  (bind _n (`EnhancedInputLocalPlayerSubsystem.GetUserSettings` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` (`GameplayStatics.GetPlayerController` 0))))
  (`EnhancedInputUserSettings.ApplySettings` _n)
  (`EnhancedInputUserSettings.SaveSettings` _n)
  (`self.Pokazat_klavishi`))

(event `self.Kak_bylo.OnClicked`
  (bind _n (`EnhancedInputLocalPlayerSubsystem.GetUserSettings` (pcsubsystem `EnhancedInputLocalPlayerSubsystem` (`GameplayStatics.GetPlayerController` 0))))
  ; По одному делу: так игра сразу узнаёт о каждой смене. Сброс всего профиля разом она замечает только после перезапуска
  (for _d (`self.Dela`)
    (`EnhancedInputUserSettings.ResetAllPlayerKeysInRow` _n (make `MapPlayerKeyArgs` :MappingName _d :Slot "First")))
  (`EnhancedInputUserSettings.ResetAllPlayerKeysInRow` _n (make `MapPlayerKeyArgs` :MappingName "Kurtka_pusto" :Slot "First"))
  (`self.Zapomnit_klavishi`)
  (`TextBlock.SetText` (`self.Soobshchenie`) "Все клавиши снова как были"))

{''.join(f'''(event `self.Klavisha_{x}.OnIsSelectingKeyChanged`
  (if (`InputKeySelector.GetIsSelectingKey` (`self.Klavisha_{x}`))
    (`TextBlock.SetText` (`self.Nazvana_{x}`) "нажмите клавишу")
    (else
      (`self.Pokazat_klavishi`)
      ; Иначе Esc и Tab остались бы у кнопки и меню бы не закрылось
      (`WidgetBlueprintLibrary.SetFocusToGameViewport`))))

(event `self.Klavisha_{x}.OnKeySelected` (params (SelectedKey :type "Input Chord Structure"))
  (bind (_k _sh _ct _al _cm) (break `InputChord` SelectedKey))
  (if (`KismetInputLibrary.Key_IsValid` _k)
    (`self.Naznachit` "{x}" _k)
    (`InputKeySelector.SetSelectedKey` (`self.Klavisha_{x}`) (struct))
    (`WidgetBlueprintLibrary.SetFocusToGameViewport`)))

''' for x, _ in DELA)}{''.join(f'''(event `self.Vkladka_{i}.OnClicked` (`self.Otkryt_vkladku` {i}))

''' for i in range(3))}{''.join(f'''(event `self.{a}_{x}.OnClicked` (`self.Smenit_{y}` {k}))

''' for x, y in (('Kachestvo', 'kachestvo'), ('Teni', 'Teni'), ('Kartinka', 'Kartinka'), ('Tekstury', 'Tekstury')) for a, k in (('Nazad', 1), ('Vpered', 2)))}(event `self.Nazad_Ekran.OnClicked` (`self.Smenit_ekran` -1))

(event `self.Vpered_Ekran.OnClicked` (`self.Smenit_ekran` 1))

(event `self.Zakryt.OnClicked` (`self.Pereklyuchit`))
""")

# --- BP_Nastroyki: создаёт окно и слушает клавиши. Esc в редакторе останавливает игру, поэтому есть и Tab ---
P = N+'/BP_Nastroyki'; b = bpnew(P, unreal.Actor); var(b, 'Okno', 'UserWidget Object Reference', 'Окно меню WBP_Nastroyki'); B.compile_blueprint(b)
t = D(gen(P)).get_editor_property('primary_actor_tick'); t.set_editor_property('tick_even_when_paused', True); D(gen(P)).set_editor_property('primary_actor_tick', t)
zapisat(P, f"""(event `self.ReceiveBeginPlay`
  ; Рассказать настройкам Enhanced Input, какие клавиши можно менять. Выбор игрока они вспоминают сами, из сохранения EnhancedInputUserSettings
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (bind _sub (pcsubsystem `EnhancedInputLocalPlayerSubsystem` _pc))
  (bind _n (`EnhancedInputLocalPlayerSubsystem.GetUserSettings` _sub))
{chr(10).join(f'  (`EnhancedInputUserSettings.RegisterInputMappingContext` _n "{ob(k)}")' for k in (N+'/IMC_Khodba', N+'/IMC_Grafika', N+'/IMC_Inventar', '/Game/NashaIgra/Personazh/IMC_Personazh', '/Game/NashaIgra/Vyzhivanie/IMC_Bez_kurtki'))}
  (set `self.Okno` (`|CreateWidget` "{ob(W)}_C" (`GameplayStatics.GetPlayerController` 0)))
  (`UserWidget.AddToViewport` (`self.Okno`) 50)
  (bind (_w _ok) (cast `{W}` (`self.Okno`) :!pure true))
  (if _ok
    (`{W}.Nachat` _w)
    ; Ходьбу включает шаблон Epic со своими клавишами. Ставим вместо них наши: такие же, но их можно менять
    (`KismetSystemLibrary.Delay` 0.1)
    (`EnhancedInputSubsystemInterface.RemoveMappingContext` _sub "/Game/Input/IMC_Default.IMC_Default" (struct))
    (`EnhancedInputSubsystemInterface.AddMappingContext` _sub "{ob(N+'/IMC_Khodba')}" 0 (struct))
    (`KismetSystemLibrary.Delay` 12.0)
    (`Widget.SetVisibility` (`{W}.Podskazka` _w) "Collapsed")))

(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (if (or (`PlayerController.WasInputKeyJustPressed` _pc "Escape") (`PlayerController.WasInputKeyJustPressed` _pc "Tab"))
    (bind (_w _ok) (cast `{W}` (`self.Okno`) :!pure true))
    (if _ok (`{W}.Pereklyuchit` _w))))
""")
G = '/Game/NashaIgra/Obshchee/BP_IgraGameMode'      # меню и инвентарь появляются на любом уровне с этим режимом игры, сам уровень менять не нужно
zapisat(G, f"""(event `self.ReceiveBeginPlay`
  (`parent.ReceiveBeginPlay`)
{chr(10).join(f'  (`|SpawnActorFromClass` "{ob(x)}_C" (`KismetMathLibrary.MakeTransform` (0.0 0.0 0.0) (`KismetMathLibrary.MakeRotator` 0.0) (1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null)' for x in (P, INV))})
""")
print('gotovo', bad)
