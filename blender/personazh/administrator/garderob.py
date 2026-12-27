# Гардероб администратора: какие вещи надеты и какие части при этом видны.
# В Blender: панель «Гардероб» справа в 3D-окне (клавиша N).
import bpy
SLOTS = {"futbolka": "Футболка", "khudi": "Худі", "shtany": "Штани", "botinki": "Черевики", "ochki": "Окуляри", "naushniki": "Навушники", "remen": "Пояс з рацією й кабелем", "propusk": "Перепустка", "shapka": "Шапка", "kurtka": "Куртка", "rukavitsy": "Рукавиці"}
START = dict(futbolka=1, khudi=1, shtany=1, botinki=1, ochki=1, naushniki=1, remen=1, propusk=1, shapka=0, kurtka=0, rukavitsy=0, rasstegnuta=0.0)


def viden(o, s):
    slot, part = o.get("slot"), o.get("chast", "")
    if slot == "telo":
        if part in ("tors", "ruki"):
            return not s["khudi"]
        if part == "nogi":
            return not s["shtany"]
        if part == "stupni":
            return not s["botinki"]
        if part == "kisti":
            return not (s["rukavitsy"] and s["kurtka"])
        if part == "volosy":
            return not s["shapka"]
        if part == "volosy_pod":
            return bool(s["shapka"])
        return True
    if part == "kapyushon":        # капюшон худи под курткой не помещается
        return bool(s["khudi"] and not s["kurtka"])
    if slot == "naushniki":
        return bool(s["naushniki"] and not s["shapka"])
    if slot in ("remen", "propusk"):        # под курткой не помещаются
        return bool(s[slot] and s["khudi"] and not s["kurtka"])
    return bool(s.get(slot, 0))


def odet(**kw):
    s = dict(START, **kw)
    for o in bpy.data.objects:
        if o.type != "MESH" or "slot" not in o:
            continue
        v = viden(o, s)
        o.hide_render = o.hide_viewport = not v
        k = o.data.shape_keys
        if k and "Rasstegnuta" in k.key_blocks:
            k.key_blocks["Rasstegnuta"].value = s["rasstegnuta"]
    return s


def _upd(self, ctx):
    p = ctx.scene.garderob
    odet(rasstegnuta=p.rasstegnuta, **{k: int(getattr(p, k)) for k in SLOTS})


class GarderobProps(bpy.types.PropertyGroup):
    rasstegnuta: bpy.props.FloatProperty(name="Розстебнути куртку", min=0, max=1, default=0, subtype="FACTOR", update=_upd)


for _k, _l in SLOTS.items():
    GarderobProps.__annotations__[_k] = bpy.props.BoolProperty(name=_l, default=bool(START[_k]), update=_upd)


class GARDEROB_PT_panel(bpy.types.Panel):
    bl_label, bl_space_type, bl_region_type, bl_category = "Гардероб", "VIEW_3D", "UI", "Гардероб"

    def draw(self, ctx):
        p, c = ctx.scene.garderob, self.layout.column()
        for k in SLOTS:
            c.prop(p, k)
        c.separator()
        c.prop(p, "rasstegnuta")


def register():
    if not hasattr(bpy.types.Scene, "garderob"):
        bpy.utils.register_class(GarderobProps)
        bpy.utils.register_class(GARDEROB_PT_panel)
        bpy.types.Scene.garderob = bpy.props.PointerProperty(type=GarderobProps)


if __name__ == "__main__":
    register()
