# Как делать людей экипажа

Каждый человек лежит в своей папке рядом с этой, папка называется по нему: `povar`, `mekhanik`, `vrach_1`. В ней модель, фото, текстуры (если есть) и одежда. Основа тела и скелет у всех как у героя, но лицо, телосложение и один яркий цвет у каждого свои.

## Собрать заново

Нужен Blender 5.3. Команды запускаются из папки `blender/personazh`, на примере повара.

1. Скачать Human Base Meshes 1.4.1 с blender.org и распаковать в `osnova/human-base-meshes-bundle-v1.4.1`. В репозиторий эта папка не попадает.
2. `blender -b --factory-startup -P povar/povar.py` создаёт `povar/povar.blend`.
3. `blender -b --factory-startup povar/povar.blend -P skripty/skelet.py` ставит повара на скелет из `geroy/geroy_bez_litsa.blend`.
4. `blender -b --factory-startup povar/povar_skelet.blend -P skripty/eksport.py` пишет FBX в `povar/fbx`.
5. `blender -b povar/povar.blend -P skripty/foto.py -- lico` делает фото. Вместо `lico` можно `rost`, `kurtka`, `odezhda`, `igra`.

Имя человека скрипты берут из названия папки. Объекты в файле должны начинаться с него же: `Povar_fartuk`.

Перед отправкой на GitHub файлы `.blend` пересохраняем через `skripty/chisto.py`, иначе внутри остаётся путь к папке пользователя: `blender -b --factory-startup -P skripty/chisto.py -- ОТКУДА.blend КУДА.blend`, пути полные.

## Перенести в Unreal

Импортировать FBX на скелет `SK_Geroy_Skeleton`. Экспорт нужен именно через `eksport.py`: у скелета героя размеры в сантиметрах, а корень повёрнут на 90 градусов. При обычном экспорте фигура в игре сжимается.

1. Сделать дочерний Blueprint от `Personazh/Ekipazh/BP_Ekipazh_vid`.
2. В `Kto` вписать имя точки без `Mesto_`, например `Mekhanik`.
3. В компоненте `Model` выбрать модель и движение `A_Stoit`.
4. Поставить его на уровень на место точки `Mesto_…`. Место и дела человека при этом задают строки в `ekipazh_dela.csv`, точка для них только начало.

Он сам прячет фигуру из кубиков, ходит за ней и делает её дела, а во время разговора поворачивается к герою.

## Чтобы человек ходил и работал

Дела каждого лежат в `dannye/ekipazh_dela.csv`, как они устроены, написано в `docs/PLAN.md`. Для `Uchenyy_1`, `Uchenyy_2` и `Uchenyy_3` строки уже есть, их фигуры ходят и сейчас. Модели достаточно четырёх шагов выше, движения она возьмёт общие, `A_Obshchee_…`.

Общие движения сделаны под рост и руки повара. Если у нового человека руки проходят мимо вещей или сквозь одежду, сделайте ему свои:

`blender -b --factory-startup mekhanik/mekhanik.blend -P skripty/dela.py -- Mekhanik mekhanik/fbx Idet,Topchetsya,Klyuch`

1. Последнее слово это список дел, без него получатся все. Длину рук скрипт берёт из скелета человека.
2. Импортировать `A_…` на `SK_Geroy_Skeleton` в `Ekipazh/Dela`.
3. В Blueprint человека добавить их в `Dvizheniya` с именем вида `Mekhanik_Klyuch`. Своё движение важнее общего.

Новое дело добавляется в `DELA` в `dela.py`. Вещи для рук делает `veshchi_dela.py`. Если бельё протыкает одежду в движении, впишите его материал в `Spryatat`.

## Подробные модели с одеждой из файла героя

Дизелист и врачи сделаны на основе файла героя. У них процедурные материалы, а у дизелиста ещё миллионы волосков, поэтому для Unreal их готовит другой скрипт, `v_unreal.py`. Он упрощает сетку, убирает то, чего не видно под одеждой, превращает волосы в плоские ленты и запекает текстуры. Исходный файл не меняется. Запускать из папки `blender/personazh`:

`blender -b --factory-startup dizelist/dizelist.blend -P skripty/v_unreal.py -- Dizelist dizelist/fbx`

Для врачей: `vrach_1/likarka.blend` и `Vrach_1`, `vrach_2/likar.blend` и `Vrach_2`. Для администратора: `administrator/administrator.blend` и `Administrator`, для механика: `mekhanik/mekhanik.blend` и `Mekhanik`. Для учёных: `uchenyy_1/uchenyy_1.blend` и `Uchenyy_1`, так же второй и третий. Для нового человека добавьте строку в `NASTR` в начале скрипта.

- В папке `fbx` появятся модель, стойка и шесть текстур. В репозиторий она не попадает
- Модель и стойку импортировать на `SK_Geroy_Skeleton`. Стойка у каждого своя, потому что рост и длина рук у людей разные
- Материалы: копии `MI_…` от `M_Geroy` с параметрами `Tsvet`, `Normali`, `ORM`, для волос `M_Volosy`. У одежды включён Two Sided
- Поворот на уровне задавайте сразу, когда ставите человека: он запоминает его в начале игры и возвращается к нему после разговора
