# Подсказки в игре спрашивают клавишу у библиотеки Klavishi, а не пишут букву сами. Запускать после klavishi.py, можно сколько угодно раз.
# В новых подсказках тоже берите Klavishi.Podpis("Ispolzovat") вместо буквы E. Имена дел перечислены в klavishi.py
import unreal, json
B = unreal.BlueprintEditorLibrary; EAL = unreal.EditorAssetLibrary; UM = unreal.get_editor_subsystem(unreal.WidgetBlueprintEditorSubsystem)
V = '/Game/NashaIgra/'; KV = V+'Nastroyki/Klavishi'; ob = lambda p: f'{p}.{p.rsplit("/", 1)[1]}'
podpis = lambda i: f'(`{KV}.Podpis` "{i}")'; klav = lambda i: f'(`{KV}.Klavisha` "{i}")'
skl = lambda *a: a[0] if len(a) == 1 else f'(`KismetStringLibrary.Concat_StrStr` {a[0]} {skl(*a[1:])})'
T = lambda *a: f'(`KismetTextLibrary.Conv_StringToText` {skl(*a)})'
E, P = podpis('Ispolzovat'), podpis('Kurtka')
def zadanie(put, *zameny):
    t = lambda n, **a: unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', n, json.dumps(dict(assetPath=ob(put), **a)))
    v = json.loads(str(t('Read').get_editor_property('value'))); v = v.get('returnValue', v); s = v['dsl']; nado = [z for z in zameny if z[0] in s]
    if not nado: return print('uzhe', put)
    e = str(t('Edit', revision=v['revision'], edits=[dict(oldString=a, newString=b, bReplaceAll=True) for a, b in nado]).get_editor_property('error') or '')
    print('OSHIBKA '+e[:1200] if e else 'GOTOV', put, len(nado), 'iz', len(zameny)); B.compile_blueprint(unreal.load_asset(put)); EAL.save_asset(put)

zadanie(V+'Personazh/WBP_Klavisha', ('"[P] Надеть куртку"', T('"["', P, '"] Надеть куртку"')), ('"[P] Снять куртку"', T('"["', P, '"] Снять куртку"')))
zadanie(V+'Personazh/WBP_Podskazka', ('(`|FormatText` "[E] {T}" Tekst)', T('"["', E, '"] "', '(`KismetTextLibrary.Conv_TextToString` Tekst)')),
        ('(`self.SetVisibility` (`self.Poloska`) (select `bool` Vidna_poloska :`false` "Collapsed" :`true` "HitTestInvisible" :!type "ESlateVisibility Enum"))',      # то же самое, но так, как это умеет записать редактор
         '(`Widget.SetVisibility` (`self.Poloska`) (select `bool` Vidna_poloska :`false` (enumliteral `ESlateVisibility` "Collapsed") :`true` (enumliteral `ESlateVisibility` "HitTestInvisible")))'))
zadanie(V+'Razgovory/BP_Razgovory', ('"[E] Дальше"', skl('"["', E, '"] Дальше"')), ('"[E] Поговорить"', T('"["', E, '"] Поговорить"')), ('(struct :`KeyName` E)', klav('Ispolzovat')))
zadanie(V+'Obshchee/Zadachi/BP_Zadachi', ('"Смените фильтр на генераторе: удерживайте E"', skl('"Смените фильтр на генераторе: удерживайте "', E)))
zadanie(V+'Resursy/Gruz/BP_Gruz', ('"Волна! Не отпускайте E"', T('"Волна! Не отпускайте "', E)), ('"Верёвка соскочила. Удерживайте E"', T('"Верёвка соскочила. Удерживайте "', E)))
w = unreal.load_asset(V+'Vyzhivanie/WBP_Nadet_kurtku'); UM.toggle_widget_as_variable(w, unreal.load_object(None, ob(V+'Vyzhivanie/WBP_Nadet_kurtku')+':WidgetTree.Nadpis'), True); UM.compile_widget_blueprint(w); EAL.save_asset(V+'Vyzhivanie/WBP_Nadet_kurtku')
VID = '(`Widget.SetRenderOpacity` (`self.Okno_P`) (`self.Okno_P_vidno`))'; NAD = f'(`TextBlock.SetText` (`{V}Vyzhivanie/WBP_Nadet_kurtku.Nadpis` (`self.Okno_P`)) '
teplo = str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(V+'Vyzhivanie/BP_Teplo_korablya')))).get_editor_property('value'))
zadanie(V+'Vyzhivanie/BP_Teplo_korablya', ('"Нажмите P, чтобы снять куртку"', skl('"Нажмите "', P, '", чтобы снять куртку"')), ('"Нажмите P, чтобы надеть куртку"', skl('"Нажмите "', P, '", чтобы надеть куртку"')),
        *([] if 'WBP_Nadet_kurtku.Nadpis' in teplo else [(VID, VID+'\n    '+NAD+T('"Надеть куртку: "', P)+')')]))
