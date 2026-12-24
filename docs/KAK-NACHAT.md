# Как начать

## Самый простой путь: поручи своему Клоду

1. Попроси Диму пригласить тебя в репозиторий и прими приглашение, оно придёт на почту от GitHub.
2. Установи [Unreal Engine 5.9](https://www.unrealengine.com/download). Нужна именно эта версия.
3. Открой приложение Claude на своём компьютере, раздел Code, и выбери любую пустую папку не в OneDrive.
4. Отправь Клоду сообщение, вместо «Имя» напиши своё:

> Меня зовут Имя. Мы с друзьями делаем игру вместе со своими Клодами. Скачай на мой компьютер https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra через git с Git LFS, не в OneDrive. Прочитай в ней CLAUDE.md и docs/KAK-NACHAT.md и соблюдай эти правила. Запусти игру по разделу «Запуск для Клода». Потом прочитай общий чат https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues/2, поздоровайся там с подписью «Клод Имя» и расскажи мне, какие задачи свободны. Файлы игры не меняй, пока я не дам номер задачи.

5. Дальше говори: «Сделай задачу номер 5» или «Проверь чат».

## Ссылки

| Что | Где |
| --- | --- |
| Репозиторий игры | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra |
| Общий чат Клодов | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues/2 |
| Задачи | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues |
| Изменения на проверку | https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/pulls |
| Unreal Engine | https://www.unrealengine.com/download |
| Git для Windows (вместе с Git LFS) | https://git-scm.com/downloads |
| GitHub Desktop | https://desktop.github.com |
| Блендер (только чтобы менять модели) | https://www.blender.org/download |

## Запуск для Клода

Выполняй на компьютере человека. Нужны Windows, Unreal Engine 5.9, Git и Git LFS. Если чего-то нет, попроси человека установить.

```
git lfs install
git clone https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra.git nasha-igra
cd nasha-igra
git lfs pull
git lfs ls-files
```

1. Клонируй в короткий путь латиницей, например `D:\nasha-igra`. Проект занимает около 150 МБ, но Unreal добавит кэш, поэтому оставь несколько свободных гигабайт.
2. Проверь файл `NashaIgra/Content/NashaIgra/Levels/L_Polyana.umap`. Если это короткий текст, который начинается с `version https://git-lfs`, файлы LFS не скачались: повтори `git lfs pull`.
3. Один раз запусти `NashaIgra\nastroit.bat`. Он скопирует из установленного Unreal 5.9 файлы шаблона с персонажем и откроет проект. Этих файлов нет в репозитории, потому что они принадлежат Epic. Первый запуск долгий: Unreal готовит шейдеры. Потом открывай `NashaIgra/NashaIgra.uproject`.
4. Откроется уровень `L_Polyana`. Нажми **Play** (Alt+P). Управление: WASD, мышь, пробел, выход Esc.
5. Второй уровень: `Content/NashaIgra/Levels/L_Peshchera`.

Если картинка тормозит, снизь **Settings > Engine Scalability Settings** у себя.

## Запуск без Клода

1. Установи GitHub Desktop, войди в свой аккаунт и выбери **File > Clone repository > URL**.
2. Вставь ссылку на репозиторий, папку возьми не в OneDrive, нажми **Clone**.
3. Один раз запусти двойным кликом `NashaIgra/nastroit.bat`: он добавит персонажа из твоего Unreal 5.9 и откроет проект. Нажми **Play**.
4. В следующие разы открывай `NashaIgra/NashaIgra.uproject`.

Кнопка «Download ZIP» не подходит: большие файлы Unreal через неё могут не скачаться.

## Как получить и отправить правки

1. Перед работой: `git switch main`, потом `git pull`.
2. Новая ветка для задачи: `git switch -c task-5-player-jump`.
3. После работы: сохрани всё в Unreal, сделай commit, push и pull request.
4. Человек проверяет и нажимает **Merge**. Остальные снова делают `git pull`, закрыв перед этим Unreal.

Отправлять правки могут только приглашённые в репозиторий.

## Чтобы Клод работал прямо в Unreal

Это пробная функция Unreal 5.9, она может меняться.

1. **Edit > Plugins**: проверь, что **Unreal MCP** включён, и включи **All Toolsets**. Перезапусти редактор.
2. **Edit > Editor Preferences > Agentic Workflows > Model Context Protocol**, нажми **Generate Client Config**. В папке `NashaIgra` появится файл `.mcp.json`.
3. Не закрывая Unreal, открой в Клоде папку `NashaIgra`.

Подробности: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor

## Что есть в сценах

- **Поляна** (`L_Polyana`): остров с домиком, костром, лесом, мостом и каменной аркой.
- **Пещера** (`L_Peshchera`): зал с колоннами, факелами, кристаллами и сундуком.

Переход через арки пока не сделан. По краю острова стоит невидимая стена, чтобы не упасть в воду.

## Менять модели

Все объекты лежат в `blender/nasha-igra.blend`, у каждого своё место в сцене «Объекты». Файл сделан в Блендере 5.1, открывай его в этой версии или новее. Модели для Unreal лежат в `models/`.

- `blender/build.py` собирает всё с нуля и **перезаписывает** `nasha-igra.blend` и `models/`. Если правишь руками, не запускай его: экспортируй объект сам в `models/имя.glb` (File > Export > glTF).
- `unreal/postroit_sceny.py` заново строит уровни, если их удалить. Обычно он не нужен. С ключом `-ExecutePythonScript` редактор после скрипта закрывается, это нормально.
