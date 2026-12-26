# Экипаж: модели людей на корабле

Людей экипажа делаем в Блендере по образцу героя: та же основа тела, тот же скелет `SK_Geroy_Skeleton`, но у каждого своё лицо, телосложение и один яркий цвет. Пока готов повар.

## Повар

Мужчина, 50 лет, крепкий, с усами, в белом фартуке и с черпаком. Рабочая одежда и тёплая куртка это отдельные вещи.

![Повар: лицо с трёх сторон и рост](kartinki/povar.png)

![Тёплая куртка](kartinki/kurtka.png)

![Повар разговаривает с героем](kartinki/razgovor_s_povarom.png)

## Файлы

- `povar.blend`: повар без скелета, вещи отдельными объектами
- `povar_skelet.blend`: он же на скелете героя
- `skripty/povar.py` собирает повара, общие инструменты для всех людей лежат в `skripty/telo.py`

## Как собрать заново

Нужен Blender 5.3. Все команды запускаются из папки `blender/ekipazh`.

1. Скачать Human Base Meshes 1.4.1 с blender.org и распаковать в `osnova/human-base-meshes-bundle-v1.4.1`. Эту папку в репозиторий не добавляем.
2. `blender -b --factory-startup -P skripty/povar.py` создаёт `povar.blend`.
3. `blender -b --factory-startup povar.blend -P skripty/skelet.py` ставит повара на скелет из `blender/personazh/geroy_bez_litsa.blend`.
4. `blender -b --factory-startup povar_skelet.blend -P skripty/eksport.py` пишет FBX в папку `fbx`.

В Unreal импортировать на скелет `SK_Geroy_Skeleton`. Экспорт должен идти через `eksport.py`: у скелета героя размеры в сантиметрах, а корень повёрнут на 90 градусов. При обычном экспорте из Блендера фигура в игре сжимается.

## Как поставить в игру нового человека

1. Сделать дочерний Blueprint от `Personazh/Ekipazh/BP_Ekipazh_vid`.
2. В `Kto` вписать имя точки без `Mesto_`, например `Mekhanik`.
3. В компоненте `Model` выбрать модель и движение `A_Stoit`.
4. Поставить его на уровень на место точки `Mesto_…`.

Он сам прячет фигуру из кубиков, во время разговора поворачивается к герою, а потом обратно.

## Откуда основа

Тело и голова: Blender Human Base Meshes 1.4.1, лицензия CC0. Лицо, одежда, волосы и усы свои.
