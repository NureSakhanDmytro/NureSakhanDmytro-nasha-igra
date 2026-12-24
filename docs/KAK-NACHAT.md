# Как начать

## Ссылки

| Что | Где |
| --- | --- |
| Репозиторий игры | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra |
| Задачи | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues |
| Готовые изменения на проверку | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/pulls |
| GitHub Desktop (скачивать и отправлять файлы) | https://desktop.github.com |
| Unreal Engine | https://www.unrealengine.com/download |
| Блендер (только чтобы менять модели) | https://www.blender.org/download |
| Подключить GitHub к Клоду | https://claude.ai/connect-github |

## 1. Скачать игру (каждый)

1. Прими приглашение в репозиторий: оно придёт на почту от GitHub.
2. Установи GitHub Desktop и войди в свой аккаунт GitHub.
3. **File > Clone repository**, вкладка **URL**, вставь ссылку на репозиторий. Папку выбери простую, например `C:\Games`, не в OneDrive: он мешает Unreal.
4. Нажми **Clone**.

Кнопка «Download ZIP» на сайте не подходит: большие файлы Unreal через неё могут не скачаться.

## 2. Создать проект Unreal (один человек, один раз)

У всех должна быть одна и та же версия Unreal Engine. Скрипт рассчитан на 5.6 и новее, советуем 5.9: в ней Клод умеет работать прямо с редактором.

1. Открой Unreal Engine и выбери **Games > Third Person**, вариант **Blueprint**. В этом шаблоне уже есть персонаж, который бегает и прыгает.
2. **Project Location**: папка скачанного репозитория. **Project Name**: `NashaIgra`. Нажми **Create**.
3. **Edit > Plugins**, найди **Python Editor Script Plugin**. Если он выключен, включи и перезапусти редактор.
4. **Tools > Execute Python Script...** (в некоторых версиях это в меню **File**) и выбери `unreal/postroit_sceny.py` из папки репозитория.
5. Подожди несколько минут. Откроется уровень `L_Polyana`. Нажми **Play** (Alt+P) и бегай: WASD, мышь, пробел.
6. Второй уровень: Content Browser, `Content/NashaIgra/Levels/L_Peshchera`, двойной клик, **Play**.
7. **File > Save All**. В GitHub Desktop создай ветку `unreal-project`, нажми **Commit**, потом **Publish branch** и **Create Pull Request**. На сайте нажми **Merge**.

Если скрипт написал ошибку красным, открой **Window > Output Log**, скопируй строки с ошибкой и отдай своему Клоду.

## 3. Запустить игру (остальные, после шага 2)

1. GitHub Desktop: **Fetch origin**, потом **Pull origin**.
2. Открой `NashaIgra/NashaIgra.uproject` двойным кликом.
3. Открой уровень `L_Polyana` и нажми **Play**.

## 4. Подключить своего Клода

1. Открой приложение Claude, раздел Code, и выбери папку репозитория на своём компьютере.
2. Отправь ему это сообщение:

> Мы делаем игру вместе с друзьями и их Клодами. Прочитай CLAUDE.md, README.md и docs/KAK-NACHAT.md в этой папке и соблюдай эти правила. Потом посмотри открытые Issues и pull request и коротко расскажи мне, что уже сделано и кто чем занят. Ничего не меняй, пока я не дам тебе номер задачи.

3. Дальше давай задачи так: «Сделай задачу номер 5».

### Чтобы Клод работал прямо в Unreal (версия 5.9)

Это пробная функция самого Unreal, она может меняться.

1. **Edit > Plugins**: проверь, что **Unreal MCP** включён, и включи **All Toolsets**. Перезапусти редактор.
2. **Edit > Editor Preferences > Agentic Workflows > Model Context Protocol**, нажми **Generate Client Config**. В папке `NashaIgra` появится файл `.mcp.json`.
3. Не закрывая Unreal, открой в Клоде папку `NashaIgra`.

Подробности: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor

## Что есть в сценах

- **Поляна** (`L_Polyana`): остров с домиком, костром, лесом, мостом и каменной аркой.
- **Пещера** (`L_Peshchera`): зал с колоннами, факелами, кристаллами и сундуком.

Арки пока только украшение: переход между уровнями не сделан. По краю острова стоит невидимая стена, чтобы не упасть в воду.

## Менять модели

Все объекты лежат в `blender/nasha-igra.blend`, у каждого своё место в сцене «Объекты». Файл сделан в Блендере 5.1, открывай его в этой версии или новее. Отдельные модели для Unreal лежат в `models/`.

`blender/build.py` собирает всё с нуля и **перезаписывает** `nasha-igra.blend` и `models/`. Правишь руками в Блендере, не запускай его: экспортируй изменённый объект сам в `models/имя.glb` (File > Export > glTF).
