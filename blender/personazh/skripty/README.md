# Как делать людей экипажа

Каждый человек лежит в своей папке рядом с этой, папка называется по нему: `povar`, `mekhanik`, `vrach_1`. В ней модель, фото, текстуры (если есть) и одежда. Основа тела и скелет у всех как у героя, но лицо, телосложение и один яркий цвет у каждого свои.

## Собрать заново

Нужен Blender 5.3. Команды запускаются из папки `blender/personazh`, на примере повара.

1. Скачать Human Base Meshes 1.4.1 с blender.org и распаковать в `osnova/human-base-meshes-bundle-v1.4.1`. В репозиторий эта папка не попадает.
2. `blender -b --factory-startup -P povar/povar.py` создаёт `povar/povar.blend`.
3. `blender -b --factory-startup povar/povar.blend -P skripty/skelet.py` ставит повара на скелет из `geroy_bez_litsa.blend`.
4. `blender -b --factory-startup povar/povar_skelet.blend -P skripty/eksport.py` пишет FBX в `povar/fbx`.
5. `blender -b povar/povar.blend -P skripty/foto.py -- lico` делает фото. Вместо `lico` можно `rost`, `kurtka`, `odezhda`, `igra`.

Имя человека скрипты берут из названия папки. Объекты в файле должны начинаться с него же: `Povar_fartuk`.

Перед отправкой на GitHub файлы `.blend` пересохраняем через `skripty/chisto.py`, иначе внутри остаётся путь к папке пользователя: `blender -b --factory-startup -P skripty/chisto.py -- ОТКУДА.blend КУДА.blend`, пути полные.

## Новый человек

`skripty/chelovek.py` собирает человека из коротких настроек: фигура, лицо, волосы, борода, очки, свитер, жилет, комбинезон, карманы, тёплая куртка. Проще всего скопировать папку похожего человека, например `mekhanik`, и поменять настройки в его `.py`. Повар сделан раньше и собирается своим длинным скриптом.

`blender -b --factory-startup -P skripty/gruppa.py` снимает всех рядом с героем.

## Перенести в Unreal

Импортировать FBX на скелет `SK_Geroy_Skeleton`. Экспорт нужен именно через `eksport.py`: у скелета героя размеры в сантиметрах, а корень повёрнут на 90 градусов. При обычном экспорте фигура в игре сжимается.

1. Сделать дочерний Blueprint от `Personazh/Ekipazh/BP_Ekipazh_vid`.
2. В `Kto` вписать имя точки без `Mesto_`, например `Mekhanik`.
3. В компоненте `Model` выбрать модель и движение `A_Stoit`.
4. Поставить его на уровень на место точки `Mesto_…`.

Он сам прячет фигуру из кубиков, во время разговора поворачивается к герою, а потом обратно.
