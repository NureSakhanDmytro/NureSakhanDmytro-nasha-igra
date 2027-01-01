# После сцены с фотографией администратор сам заговаривает с героем (Г-7): учит этому BP_Razgovory. Запускать после bp_stsena_foto.py, можно повторно. Слова лежат в dannye/dialogi.csv, строки Administrator_foto
import unreal, os, json
KOREN = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), '..'))
exec(open(os.path.join(KOREN, 'blender', 'korabl', 'unreal', 'bp_obshchee.py'), encoding='utf8').read())
R = '/Game/NashaIgra/Razgovory/BP_Razgovory'; CH = '/Game/NashaIgra/Razgovory/BP_ChlenEkipazha'; DT = '/Game/NashaIgra/Razgovory/DT_Dialogi'
if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_file(unreal.load_asset(DT), os.path.join(KOREN, 'dannye', 'dialogi.csv')): raise Exception('dialogi.csv ne prochitan')
EAL.save_asset(DT)
b = unreal.load_asset(R)
var(b, 'Administrator_zhdet', 'b', 'Сцена с фотографией была, а администратор про фотографию ещё не спросил')
var(b, 'Posle_stseny', 'r', 'Сколько секунд прошло после сцены, пока администратор молчит')
var(b, 'Pauza_administratora', 'r', 'Через сколько секунд после сцены администратор заговаривает. Первые 1,6 секунды экран ещё светлеет', True)
B.compile_blueprint(b); unreal.get_default_object(gen(R)).set_editor_property('Pauza_administratora', 1.8)
def chitat(p, graf): return json.loads(str(unreal.ToolsetRegistry.execute_tool('BlueprintToolsets.BlueprintDslToolset', 'Read', json.dumps(dict(assetPath=ob(p), scope=graf))).get_editor_property('value')))['returnValue']['dsl']
def pravka(graf, *zameny):
    s = chitat(R, graf)
    if 'Administrator_zhdet' in s: print('uzhe est', graf); return
    for a, n in zameny: assert s.count(a) == 1, (graf, a, s.count(a)); s = s.replace(a, n)
    zapisat(R, s, graf)
F = 'AdministratorPosleStseny'
if F not in [str(g.get_name()) for g in B.list_graphs(b)]: B.add_function_graph(b, F)
zapisat(R, f"""(fn `{F}`
  (params (Dt :type "Float (double-precision)"))
  ; После сцены с фотографией администратор один раз заговаривает сам, без E. Дальше это обычный разговор с ним: BPC_Zhizn бросает дело и поворачивается, знакомство считает Poznakomilis
  (if (and (`self.Administrator_zhdet`) (not (or (`self.Stsena_vedet`) (or (`self.Idet`) (`self.Obyavlenie`)))))
    (set `self.Posle_stseny` (+ (`self.Posle_stseny`) Dt))
    (if (> (`self.Posle_stseny`) (`self.Pauza_administratora`))
      (for _chelovek (`self.Lyudi`)
        (if (and (`self.Administrator_zhdet`) (and (== (`{CH}.Kto` _chelovek) "Administrator") (< (`self.GetDistanceTo` (`GameplayStatics.GetPlayerPawn` 0) _chelovek) (`self.DalnostRazgovora`))))
          (`self.Nachat` "Administrator_foto" _chelovek)))
      ; Герой сразу убежал из каюты: вдогонку про фотографию уже не спрашивает
      (if (> (`self.Posle_stseny`) 20.0)
        (set `self.Administrator_zhdet` false)))))
""", F)
pravka('Nachat', ("    (`self.ProKurtku` _stroka Kto)", """    ; Герой сам нажал E раньше, чем администратор спросил про фотографию: слова те же
    (if (and (== _stroka "Administrator") (`self.Administrator_zhdet`))
      (`self.ProKurtku` "Administrator_foto" Kto)
      (else
        (`self.ProKurtku` _stroka Kto)))"""))
pravka('Zapomnit', ("  (if (== Stroka \"Generator_filtr\")", "  (if (== Stroka \"Administrator_foto\")\n    (set `self.Administrator_zhdet` false))\n  (if (== Stroka \"Generator_filtr\")"))
pravka('EventGraph', ("(set `self.Stsena_vedet` true)", "(set `self.Stsena_vedet` true)\n      (set `self.Administrator_zhdet` true)"), ("    (`self.MyslVseZnakomy`)", "    (`self.MyslVseZnakomy`)\n    (`self." + F + "` DeltaSeconds)"))
B.compile_blueprint(b); EAL.save_asset(R); print('ADMINISTRATOR GOTOV' if not bad else bad)