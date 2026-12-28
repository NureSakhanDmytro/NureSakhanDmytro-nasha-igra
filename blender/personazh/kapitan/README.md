# Капитан

Стоит на носу корабля, в игре это `BP_Kapitan` и `BP_Kapitan_vid`. Сделал Алексей со своим Клодом в Блендере, внешность описал Алексей. Файл: `kapitan.blend`. Это исходник, облегчённая модель для игры делается из него.

Около 60 лет, морщины, длинная седая борода, в губах деревянная трубка с дымом. Ярко-красная куртка, из нагрудного кармана выглядывает квадратный компас. Чёрно-голубая морская фуражка.

![Лицо прямо, вполоборота и сбоку](kartinki/lico.jpg)

![С трёх сторон](kartinki/rost.jpg)

![Лицо и компас вблизи](kartinki/blizko.jpg)

![Идёт и бежит](kartinki/khodba.jpg)

## Как открыть

1. Открыть файл в Блендере 5.3.
2. **Движения:** выбрать скелет `Kapitan` и в Action Editor взять `A_Stoit`, `A_Idet` или `A_Bezhit`, 60 кадров в секунду.
3. **Моргание:** форма `Morgnut` у головы и у бровей. В игре моргания нет.
4. **Дым:** вещь `Kapitan_dym`, она неподвижная и нужна только для картинок. В игре дым свой, его делает `dym.py`.

## Собрать заново и подготовить для Unreal

Команды из папки `blender/personazh`:

1. Сам капитан: `blender -b --factory-startup -P kapitan/kapitan.py -- uchenyy_1/uchenyy_1.blend uchenyy_3/uchenyy_3.blend kapitan/kapitan.blend`
2. Модель и текстуры для игры: `blender -b --factory-startup kapitan/kapitan.blend -P skripty/v_unreal.py -- Kapitan kapitan/fbx`
3. Дым для игры: `blender -b --factory-startup -P kapitan/dym.py -- kapitan/fbx`

Кости те же, что у героя: 22 кости, рост 1.

## Откуда основа

Лицо и кисти взяты у третьего учёного, одежда и движения у первого, всё перекрашено и подогнано. Фуражка, трубка, компас, борода, морщины и дым сделаны заново. Тело и голова в начале цепочки: Blender Human Base Meshes 1.4.1, автор Dan Ulrich, лицензия CC0. Скелет, движения и основная одежда: `blender/personazh/geroy/geroy_bez_litsa.blend`, автор ba3ilick.
