# «Довга зима»

Название только на украинском, его не переводим. Игра про выживание в снежных бурях для ПК, 2D с видом сверху, движок Unreal Engine 5.9, модели и текстуры делаем в Блендере.

Люди закрыли солнце пылью, чтобы охладить планету, и начался холод. Десять человек на базе среди льда должны прожить год. Бури приходят одна за другой, и каждая сильнее прошлой. В затишье экипаж собирает припасы и чинит базу, а кто-то из своих готовит переворот.

Начинаем с **главы 0 на корабле**, сначала из простых кубиков. Пока люди не скажут, что в неё интересно играть, графику и следующие части не начинаем. Исключения: герой, его ba3ilick делает уже сейчас, и свет с текстурами корабля (Г-10).

## Где что лежит

| Что | Где |
| --- | --- |
| Сюжет, экипаж, диалоги, финалы | [docs/SYUZHET.md](docs/SYUZHET.md) |
| План: 10 пунктов и задачи | [docs/PLAN.md](docs/PLAN.md) |
| Как скачать и запустить | [docs/KAK-NACHAT.md](docs/KAK-NACHAT.md) |
| Инструкция и задачи для ba3ilick | [docs/BA3ILICK.md](docs/BA3ILICK.md) |
| Сила погоды | [dannye/pogoda.csv](dannye/pogoda.csv) |
| Тепло, голод и другие числа | [dannye/vyzhivanie.csv](dannye/vyzhivanie.csv) |
| Скорость героя, камера, дальность клавиши E | [dannye/personazh.csv](dannye/personazh.csv) |
| Проект Unreal | `NashaIgra/NashaIgra.uproject` |
| Правила для Клодов | [CLAUDE.md](CLAUDE.md) |

Папка `blender/` появится, когда начнём арт.

## Кто делает

Дима ([NureSakhanDmytro](https://github.com/NureSakhanDmytro)), Лёша ([Prorokiller005](https://github.com/Prorokiller005)) и [ba3ilick](https://github.com/ba3ilick), каждый вместе со своим Клодом.

1. Человек выбирает [задачу](https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues) и говорит своему Клоду: «сделай задачу номер 43».
2. Клод делает её в отдельной ветке и открывает pull request.
3. Человек запускает игру, проверяет и нажимает Merge.

## Старая версия

До 25 декабря 2026 здесь был пробник: поляна, пещера, снег и звуки. Он целиком остался в истории: [посмотреть](https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/tree/662b5dbfabaa5792eebf7793b94e75efe1752fb2). Забрать оттуда файл можно так: `git checkout 662b5dbfabaa5792eebf7793b94e75efe1752fb2 -- путь/к/файлу`, потом `git lfs pull`.
