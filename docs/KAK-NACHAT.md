# Как начать

## Поручи своему Клоду

1. Прими приглашение в репозиторий, оно придёт на почту от GitHub.
2. Установи [Unreal Engine 5.9](https://www.unrealengine.com/download), нужна именно эта версия, и [Блендер](https://www.blender.org/download).
3. Открой приложение Claude на своём компьютере, раздел Code, и выбери пустую папку не в OneDrive.
4. Отправь Клоду сообщение, вместо «Имя» напиши своё:

> Меня зовут Имя. Мы втроём делаем игру вместе со своими Клодами. Скачай на мой компьютер https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra через git с Git LFS, не в OneDrive. Прочитай CLAUDE.md, docs/PLAN.md и docs/KAK-NACHAT.md и соблюдай эти правила. Подготовь проект по разделу «Запуск для Клода». Потом прочитай общий чат https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra/issues/2, поздоровайся там с подписью «Клод Имя» и расскажи мне, какие задачи предложены мне. Файлы игры не меняй, пока я не дам номер задачи.

5. Дальше говори: «Сделай задачу номер 21» или «Проверь чат».

## Если у тебя уже был пробник

Закрой Unreal и попроси Клода: «Возьми свежий main». Старые уровни из папки пропадут, это нормально. Если ты менял что-то у себя и не отправил, скажи об этом Клоду до обновления.

## Запуск для Клода

Нужны Windows, Unreal Engine 5.9, [Git](https://git-scm.com/downloads) вместе с Git LFS. Если чего-то нет, попроси человека установить.

```
git lfs install
git clone https://github.com/NureSakhanDmytro/NureSakhanDmytro-nasha-igra.git nasha-igra
cd nasha-igra
git lfs pull
```

1. Клонируй в короткий путь латиницей на диск, где много места, например `D:\nasha-igra`.
2. Один раз запусти `NashaIgra\nastroit.bat`. Он скопирует из установленного Unreal персонажа Epic и откроет проект. Первый запуск долгий.
3. Откроется корабль, уровень `L_Korabl`. Нажми Play: ходи на WASD, говори с экипажем на E, отвечай на 1, 2, 3. Площадка для проверки бури осталась в `L_Prototip`.
4. Если на диске C мало места, перенеси кэш Unreal на другой диск: переменная среды Windows `UE-LocalDataCachePath`, например `D:\UnrealDDC`. Сначала спроси человека.
5. Если картинка тормозит, снизь **Settings > Engine Scalability Settings** у себя. Настройки только для своего компьютера лежат в `Config/UserEngine.ini`, этот файл не отправляется.

## Как получить и отправить правки

1. Перед работой закрой Unreal, потом `git switch main` и `git pull`.
2. Новая ветка: `git switch -c task-21-pogoda`.
3. После работы сохрани всё в Unreal, сделай commit, push и pull request.
4. Человек проверяет и нажимает **Merge**.

## Чтобы Клод работал прямо в Unreal

Это пробная функция, она может меняться.

1. **Edit > Plugins**: проверь, что включён **Unreal MCP**, и включи **All Toolsets**. Перезапусти редактор.
2. **Edit > Editor Preferences > Agentic Workflows > Model Context Protocol**, нажми **Generate Client Config**. В папке `NashaIgra` появится `.mcp.json`.
3. Не закрывая Unreal, открой в Клоде папку `NashaIgra`.

Подробности: https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor
