# Наша игра

Рабочее название: «Долгая зима». Игра про выживание в снежных бурях для ПК, 2D с видом сверху, движок Unreal Engine 5.9, модели и текстуры делаем в Блендере.

Игрок застрял в горной долине. Бури приходят одна за другой, и каждая сильнее прошлой. В затишье надо успеть собрать дрова, еду и построить укрытие, а потом дойти до станции на вершине и остановить то, что вызывает бури.

Сейчас идёт этап **прототип на квадратиках**: одна локация, один шторм. Пока люди не скажут, что в него интересно играть, арт и акты не начинаем.

## Где что лежит

| Что | Где |
| --- | --- |
| План игры: сюжет, акты, 10 пунктов, задачи | [docs/PLAN.md](docs/PLAN.md) |
| Как скачать и запустить | [docs/KAK-NACHAT.md](docs/KAK-NACHAT.md) |
| Инструкция и задачи для ba3ilick | [docs/BA3ILICK.md](docs/BA3ILICK.md) |
| Сила погоды | [dannye/pogoda.csv](dannye/pogoda.csv) |
| Тепло, голод, костёр, цены | [dannye/vyzhivanie.csv](dannye/vyzhivanie.csv) |
| Проект Unreal | `NashaIgra/NashaIgra.uproject` |
| Правила для Клодов | [CLAUDE.md](CLAUDE.md) |

Папка `blender/` появится, когда начнём арт.

## Кто делает

Дима ([NureSakhanDmytro](https://github.com/NureSakhanDmytro)), Лёша ([Prorokiller005](https://github.com/Prorokiller005)) и [ba3ilick](https://github.com/ba3ilick), каждый вместе со своим Клодом.

1. Человек выбирает [задачу](https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues) и говорит своему Клоду: «сделай задачу номер 21».
2. Клод делает её в отдельной ветке и открывает pull request.
3. Человек запускает игру, проверяет и нажимает Merge.

## Старая версия

До 25 декабря 2026 здесь был пробник: поляна, пещера, снег и звуки. Он целиком остался в истории: [посмотреть](https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/tree/662b5dbfabaa5792eebf7793b94e75efe1752fb2). Забрать оттуда файл можно так: `git checkout 662b5dbfabaa5792eebf7793b94e75efe1752fb2 -- путь/к/файлу`, потом `git lfs pull`.
