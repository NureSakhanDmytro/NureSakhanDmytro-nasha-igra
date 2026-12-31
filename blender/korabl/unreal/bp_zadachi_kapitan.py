# Порядок первых заданий в BP_Zadachi (просьба Димы): стрелки сразу ведут к капитану, куртка остаётся вторым пунктом списка. Можно запускать повторно
import unreal, os, json
exec(open(os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..', 'blender', 'korabl', 'unreal', 'bp_obshchee.py')), encoding='utf8').read())
P = '/Game/NashaIgra/Obshchee/Zadachi/BP_Zadachi'; R = unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=P+'.BP_Zadachi', scope='Vybrat')))
s = json.loads(str(R.get_editor_property('value')))['returnValue']['dsl']
KURTKA = '(`self.Dobavit` "Возьмите куртку в своей каюте" (`self.K2_GetActorLocation` (`self.Kurtka`)) true)'
i = s.index('(`self.Dobavit` (select `bool` (`/Game/NashaIgra/Razgovory/BP_Razgovory.Kapitan_soglasen`'); g, j, kav = 0, i, False
while True:
    c = s[j]; kav ^= c == '"'
    if not kav: g += (c == '(')-(c == ')')
    j += 1
    if g == 0: break
KAP = s[i:j]; assert s.count(KURTKA) == 1
if KAP+'\n    '+KURTKA in s: print('uzhe sdelano')
else: s = s.replace(KURTKA, KAP+'\n    '+KURTKA).replace('Собирает задания по порядку важности: сначала куртка и первый разговор с капитаном', 'Собирает задания по порядку важности: сначала капитан, к нему ведут стрелки, куртка в списке ниже'); zapisat(P, s, 'Vybrat'); print('gotovo')
