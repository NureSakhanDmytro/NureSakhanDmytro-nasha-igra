"""Строит сцены игры в открытом проекте Unreal Engine.

Как запустить (внутри редактора Unreal):
    File > Execute Python Script... (или Tools > Execute Python Script...) и выбрать этот файл.
Проект должен быть создан из шаблона Third Person: из него берётся персонаж, который бегает.

Скрипт импортирует models/*.glb в /Game/NashaIgra/Models и создаёт два уровня
в /Game/NashaIgra/Levels. Готовые уровни он не перезаписывает: чтобы построить
уровень заново, сначала удалите его в Content Browser.
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(os.path.dirname(HERE), "models")
GAME = "/Game/NashaIgra"

assets = unreal.EditorAssetLibrary
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mesh_tools = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def find_mesh(folder):
    for path in assets.list_assets(folder, True, False):
        asset = assets.load_asset(path)
        if isinstance(asset, unreal.StaticMesh):
            return asset
    return None


def import_mesh(name, solid):
    """Возвращает StaticMesh, при первом запуске импортирует его из models/."""
    folder = f"{GAME}/Models/{name}"
    mesh = find_mesh(folder) if assets.does_directory_exist(folder) else None
    if mesh:
        return mesh
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(MODELS_DIR, name + ".glb"))
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = find_mesh(folder)
    if not mesh:
        raise RuntimeError(f"Unreal не смог импортировать {name}.glb. Проверьте, что включён плагин Interchange.")
    if solid:                                    # столкновения точно по форме модели
        body = mesh.get_editor_property("body_setup")
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    nanite = mesh_tools.get_nanite_settings(mesh)
    nanite.set_editor_property("enabled", False)  # модели простые, Nanite не нужен
    mesh_tools.set_nanite_settings(mesh, nanite, True)
    assets.save_loaded_asset(mesh, False)
    return mesh


def turned_box(low, high, yaw):
    """Границы прямоугольника после поворота на yaw градусов вокруг вертикали."""
    c, s = round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw)))
    xs, ys = zip(*[(x * c - y * s, x * s + y * c) for x in (low[0], high[0]) for y in (low[1], high[1])])
    return [min(xs), min(ys), low[2], max(xs), max(ys), high[2]]


def calibrate(meshes, info):
    """Сравнивает импортированные модели с Блендером и находит поправку поворота и размера."""
    best = None
    for yaw in (0, 90, 180, 270):
        error, scales = 0, []
        for name in ("lantern", "sign", "house"):
            want_low, want_high = info[name]["min"], info[name]["max"]
            want = [want_low[0] * 100, -want_high[1] * 100, want_low[2] * 100,
                    want_high[0] * 100, -want_low[1] * 100, want_high[2] * 100]
            box = meshes[name].get_bounding_box()
            low, high = box.min, box.max
            scale = (want[5] - want[2]) / (high.z - low.z)
            got = turned_box((low.x * scale, low.y * scale, low.z * scale),
                             (high.x * scale, high.y * scale, high.z * scale), yaw)
            error += max(abs(a - b) for a, b in zip(want, got))
            scales.append(scale)
        if best is None or error < best[0]:
            best = (error, yaw, sum(scales) / len(scales))
    unreal.log(f"Наша игра: поправка поворота {best[1]}, размера {best[2]:.3f}, расхождение {best[0]:.1f} см")
    if best[0] > 30:
        unreal.log_warning("Наша игра: модели импортировались не так, как ожидалось, проверьте расстановку.")
    return best[1], best[2]


def to_unreal(pos, up=0.0):
    """Метры Блендера в сантиметры Unreal: ось Y смотрит в другую сторону."""
    return unreal.Vector(pos[0] * 100, -pos[1] * 100, pos[2] * 100 + up)


def spawn(actor_class, label, folder, location=None, rotation=None):
    actor = actors.spawn_actor_from_class(actor_class, location or unreal.Vector(0, 0, 0),
                                          rotation or unreal.Rotator(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    return actor


def add_sun(intensity, color, atmosphere):
    sun = spawn(unreal.DirectionalLight, "Солнце" if atmosphere else "Слабый свет", "Свет",
                unreal.Vector(0, 0, 2000), unreal.Rotator(roll=0, pitch=-38, yaw=-52))
    light = sun.light_component
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_intensity(intensity)
    light.set_light_color(unreal.LinearColor(*color, 1))
    light.set_atmosphere_sun_light(atmosphere)


def add_sky():
    spawn(unreal.SkyAtmosphere, "Небо", "Свет")
    sky = spawn(unreal.SkyLight, "Свет неба", "Свет", unreal.Vector(0, 0, 1500)).light_component
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.set_real_time_capture(True)
    spawn(unreal.ExponentialHeightFog, "Дымка", "Свет", unreal.Vector(0, 0, -100))


def build_level(name, level, meshes, info, fix_yaw, fix_scale):
    path = f"{GAME}/Levels/{name}"
    if assets.does_asset_exist(path):
        unreal.log_warning(f"Наша игра: уровень {name} уже есть, не трогаю его.")
        return False
    if not levels.new_level(path):
        raise RuntimeError(f"Не удалось создать уровень {path}")

    for item in level["actors"]:
        kind = item["mesh"]
        yaw = -math.degrees(item["rot"]) + fix_yaw
        actor = spawn(unreal.StaticMeshActor, kind, "Объекты/" + kind, to_unreal(item["pos"]),
                      unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        part = actor.static_mesh_component
        part.set_static_mesh(meshes[kind])
        size = item["scale"] * fix_scale
        actor.set_actor_scale3d(unreal.Vector(size, size, size))
        if kind == "barrier":                    # невидимая стена вдоль воды
            part.set_collision_profile_name("InvisibleWall")
            part.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,
                                                   unreal.CollisionResponseType.ECR_IGNORE)
            actor.set_actor_hidden_in_game(True)
            actor.set_is_temporarily_hidden_in_editor(True)
        else:
            part.set_collision_profile_name("BlockAll" if info[kind]["solid"] else "NoCollision")

    for item in level["lights"]:
        light = spawn(unreal.PointLight, item["name"], "Свет", to_unreal(item["pos"])).light_component
        light.set_mobility(unreal.ComponentMobility.MOVABLE)
        light.set_intensity_units(unreal.LightUnits.CANDELAS)
        light.set_intensity(item["watts"] / 6)
        light.set_light_color(unreal.LinearColor(*item["color"], 1))
        light.set_attenuation_radius(900)

    if name == "L_Polyana":
        add_sun(8, (1, .86, .68), True)
        add_sky()
    else:
        add_sun(.4, (.55, .62, 1), False)

    start, look = level["start"], level["look"]
    yaw = math.degrees(math.atan2(-(look[1] - start[1]), look[0] - start[0]))
    spawn(unreal.PlayerStart, "Старт игрока", "Игра", to_unreal(start, 110), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    levels.save_current_level()
    unreal.log(f"Наша игра: уровень {name} готов")
    return True


def main():
    with open(os.path.join(HERE, "sceny.json"), encoding="utf-8") as f:
        data = json.load(f)
    info = data["meshes"]
    meshes = {}
    with unreal.ScopedSlowTask(len(info), "Импорт моделей...") as progress:
        progress.make_dialog()
        for name, about in info.items():
            progress.enter_progress_frame(1, name)
            meshes[name] = import_mesh(name, about["solid"])
    fix_yaw, fix_scale = calibrate(meshes, info)
    for name in ("L_Peshchera", "L_Polyana"):    # поляна последней: она останется открытой
        build_level(name, data["levels"][name], meshes, info, fix_yaw, fix_scale)
    levels.load_level(f"{GAME}/Levels/L_Polyana")
    unreal.log("Наша игра: готово. Нажмите Play (Alt+P).")


main()
