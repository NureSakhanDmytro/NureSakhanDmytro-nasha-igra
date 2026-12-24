"""Создаёт все звуки игры с нуля. Чужих записей здесь нет, поэтому их можно хранить в открытом репозитории.

Запуск (нужен только обычный Python 3):
    python zvuki/sdelat_zvuki.py ПАПКА            все звуки
    python zvuki/sdelat_zvuki.py ПАПКА Veter      только те, чьё имя содержит Veter

Готовые звуки уже лежат в NashaIgra/Content/NashaIgra/Zvuki. Файлы wav в репозиторий не добавляй.
Чтобы заменить звук: создай wav, в Unreal нажми на звук правой кнопкой и выбери Reimport With New File.
"""
import array
import math
import os
import random
import sys
import wave

SR = 44100
TAU = math.tau


# ---------- кирпичики ----------

def noise(n, rng):
    return [rng.uniform(-1, 1) for _ in range(n)]


def band(src, freq, q, kind="bp", loop=False):
    """Фильтр: bp, lp или hp. freq: число или список частот по времени.
    loop=True: круговой проход, конец звука плавно переходит в начало."""
    n, out = len(src), [0.0] * len(src)
    x1 = x2 = y1 = y2 = 0.0
    fixed = not isinstance(freq, list)
    b0 = b1 = b2 = a1 = a2 = 0.0
    for turn in range(2 if loop else 1):
        for i in range(n):
            if i % 64 == 0 and (not fixed or i == 0):
                w = TAU * (freq if fixed else freq[i]) / SR
                c, al = math.cos(w), math.sin(w) / (2 * q)
                a0 = 1 + al
                if kind == "bp":
                    b0, b1, b2 = al, 0.0, -al
                elif kind == "lp":
                    b0, b1, b2 = (1 - c) / 2, 1 - c, (1 - c) / 2
                else:
                    b0, b1, b2 = (1 + c) / 2, -(1 + c), (1 + c) / 2
                b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, -2 * c / a0, (1 - al) / a0
            x = src[i]
            y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2, x1, y2, y1 = x1, x, y1, y
            out[i] = y
    return out


def wobble(n, cycles, rng):
    """Медленное колебание 0..1. Целое число периодов, поэтому петля не рвётся."""
    ph = [rng.uniform(0, TAU) for _ in cycles]
    k = 1 / len(cycles)
    return [.5 + .5 * k * sum(math.sin(TAU * c * i / n + p) for c, p in zip(cycles, ph)) for i in range(n)]


def tone(n, freq, phase=0.0):
    """Синус, частота подогнана под целое число периодов."""
    w = TAU * round(freq * n / SR) / n
    return [math.sin(w * i + phase) for i in range(n)]


def scale(src, peak):
    top = max(abs(v) for v in src) or 1
    return [v * peak / top for v in src]


def mix(*parts):
    n = max(len(p) for p, _ in parts)
    out = [0.0] * n
    for p, g in parts:
        for i, v in enumerate(p):
            out[i] += v * g
    return out


def add_wrapped(out, grain, at, gain):
    n = len(out)
    for i, v in enumerate(grain):
        out[(at + i) % n] += v * gain


def fade(src, start, end):
    """Плавные края у коротких звуков, время в секундах."""
    n, a, b = len(src), int(start * SR), int(end * SR)
    return [v * min(1, i / a if a else 1, (n - 1 - i) / b if b else 1) for i, v in enumerate(src)]


def decay(n, t):
    return [math.exp(-i / (t * SR)) for i in range(n)]


def sec(t):
    return int(t * SR)


# ---------- фон и точечные петли ----------

def veter(rng):
    """Зимний ветер, стерео."""
    n, sides = sec(18), []
    gust = wobble(n, (1, 2, 5), rng)
    for _ in range(2):
        src, move = noise(n, rng), wobble(n, (2, 3, 7), rng)
        body = scale(band(src, [260 + 420 * (.7 * g + .3 * m) for g, m in zip(gust, move)], .8, loop=True), 1)
        whistle = scale(band(src, [780 + 500 * m for m in move], 14, loop=True), 1)
        low = scale(band(src, 130, .7, "lp", loop=True), 1)
        sides.append([b * (.35 + .65 * g) + .22 * w * g * g + .45 * l
                      for b, w, l, g in zip(body, whistle, low, gust)])
    return sides, .6


def peshchera(rng):
    """Низкий гул пещеры, стерео."""
    n, sides = sec(16), []
    for _ in range(2):
        src, a = noise(n, rng), wobble(n, (1, 3), rng)
        air = scale(band(src, 170, .8, "lp", loop=True), 1)
        breath = scale(band(src, 420, 1.2, loop=True), 1)
        hum = mix((tone(n, 55, rng.uniform(0, 6)), .5), (tone(n, 82.5, rng.uniform(0, 6)), .25), (tone(n, 110.3), .12))
        sides.append([.6 * x + .16 * b * m + .4 * h * (.6 + .4 * m) for x, b, h, m in zip(air, breath, hum, a)])
    return sides, .5


def ogon(rng):
    """Треск огня: костёр и факелы."""
    n = sec(9)
    src = noise(n, rng)
    roar = scale(band(src, 190, .7, loop=True), 1)
    hiss = scale(band(src, 3800, .8, loop=True), 1)
    flick = wobble(n, (5, 11, 23), rng)
    out = [r * (.25 + .25 * f) + .05 * h * f for r, h, f in zip(roar, hiss, flick)]
    for _ in range(95):
        size = sec(rng.uniform(.004, .03))
        grain = scale(band(noise(size, rng), rng.uniform(900, 4200), 1.6), 1)
        env = decay(size, size / SR / 4)
        add_wrapped(out, [g * e for g, e in zip(grain, env)], rng.randrange(n), rng.uniform(.12, 1) ** 2)
    return [out], .7


def voda(rng):
    """Тихая вода у моста."""
    n = sec(10)
    src = noise(n, rng)
    wash = scale(band(src, 520, .7, loop=True), 1)
    swell = wobble(n, (2, 3, 5), rng)
    out = [.22 * w * (.4 + .6 * s) for w, s in zip(wash, swell)]
    for _ in range(170):
        size, f, up = sec(rng.uniform(.03, .1)), rng.uniform(380, 1300), rng.uniform(1.1, 1.7)
        ph, grain = 0.0, []
        for i in range(size):
            ph += TAU * f * (1 + (up - 1) * i / size) / SR
            grain.append(math.sin(ph) * math.sin(math.pi * i / size) ** 2)
        add_wrapped(out, grain, rng.randrange(n), rng.uniform(.03, .2))
    return [out], .55


def kristall(rng):
    """Тихое мерцание кристалла."""
    n = sec(10)
    out = [0.0] * n
    for f, g in ((523.3, .5), (784, .4), (1046.5, .35), (1569.8, .22), (2093, .14), (2637, .08)):
        for shift in (-.4, .5):
            a = wobble(n, (rng.randint(1, 3), rng.randint(3, 6)), rng)
            for i, v in enumerate(tone(n, f + shift, rng.uniform(0, 6))):
                out[i] += v * g * a[i] ** 2
    return [out], .45


def portal(rng):
    """Гул портала."""
    n = sec(8)
    out = mix((tone(n, 73.4), .6), (tone(n, 74.1, 1), .5), (tone(n, 110), .35), (tone(n, 146.8, 2), .25), (tone(n, 220.4), .1))
    a = wobble(n, (2, 5), rng)
    swirl = scale(band(noise(n, rng), [500 + 900 * m for m in wobble(n, (3, 4), rng)], 3, loop=True), 1)
    return [[o * (.6 + .4 * m) + .4 * s * (1 - .5 * m) for o, m, s in zip(out, a, swirl)]], .55


# ---------- короткие звуки ----------

def kaplya(rng):
    """Капля с эхом пещеры."""
    n, f = sec(1.5), rng.uniform(900, 1500)
    out, ph, size = [0.0] * n, 0.0, sec(.09)
    drop = []
    for i in range(size):
        ph += TAU * f * (1 + .5 * i / size) / SR
        drop.append(math.sin(ph) * math.exp(-i / (.02 * SR)) * min(1, i / 60))
    at, gain = 0, 1.0
    for _ in range(9):
        for i, v in enumerate(drop):
            if at + i < n:
                out[at + i] += v * gain
        at += sec(rng.uniform(.06, .17))
        gain *= .52
        drop = band(drop, 2600, .7, "lp")
    return [fade(out, 0, .2)], .6


def shag_sneg(rng):
    """Шаг по снегу: хруст из мелких зёрен."""
    n = sec(.26)
    out = [0.0] * n
    for _ in range(70):
        t = rng.triangular(0, .2, .05)
        size = sec(rng.uniform(.003, .012))
        grain = scale(band(noise(size, rng), rng.uniform(1100, 4800), 1.3), 1)
        for i, v in enumerate(grain):
            if sec(t) + i < n:
                out[sec(t) + i] += v * math.sin(math.pi * i / size) * rng.uniform(.2, .8) * (1 - t * 3)
    press = scale(band(noise(n, rng), 330, .8), 1)
    env = [math.sin(math.pi * min(1, i / (n * .7))) for i in range(n)]
    return [fade([o + .55 * p * e for o, p, e in zip(out, press, env)], .004, .04)], .7


def shag_kamen(rng):
    """Шаг по камню: короткий удар и шорох."""
    n = sec(.2)
    hit = [v * e for v, e in zip(scale(band(noise(n, rng), rng.uniform(230, 310), 1.4), 1), decay(n, .022))]
    click = [v * e for v, e in zip(scale(band(noise(n, rng), rng.uniform(1900, 2700), 1.1), 1), decay(n, .009))]
    scuff = [v * e for v, e in zip(scale(band(noise(n, rng), 3400, .8), 1), decay(n, .045))]
    return [fade(mix((hit, 1), (click, .55), (scuff, .12)), .001, .03)], .7


def shag_derevo(rng):
    """Шаг по дереву: глухой отклик доски."""
    n, k = sec(.26), rng.uniform(.9, 1.12)
    out = [v * e * .5 for v, e in zip(scale(band(noise(n, rng), 750, .9), 1), decay(n, .012))]
    for f, g, t in ((118, .9, .05), (196, .7, .04), (327, .4, .028), (540, .22, .018)):
        w, p = TAU * f * k * rng.uniform(.97, 1.03) / SR, rng.uniform(0, 1)
        for i in range(n):
            out[i] += g * math.sin(w * i + p) * math.exp(-i / (t * SR))
    return [fade(out, .001, .04)], .7


def pryzhok(rng):
    """Прыжок: мягкий взмах."""
    n = sec(.28)
    src = band(noise(n, rng), [450 + 1100 * i / n for i in range(n)], 1.1)
    return [fade([v * math.sin(math.pi * i / n) ** 1.5 for i, v in enumerate(src)], .01, .05)], .5


def prizemlenie(rng):
    """Приземление: низкий удар. Поверх него играет шаг нужной поверхности."""
    n, ph, out = sec(.35), 0.0, []
    for i in range(n):
        ph += TAU * (62 + 70 * math.exp(-i / (.03 * SR))) / SR
        out.append(math.sin(ph) * math.exp(-i / (.07 * SR)))
    body = [v * e for v, e in zip(scale(band(noise(n, rng), 420, .8), 1), decay(n, .04))]
    return [fade(mix((out, 1), (body, .5)), .002, .06)], .75


def portal_perehod(rng):
    """Переход через портал: нарастает, вспыхивает и гаснет. Стерео, 1,8 секунды."""
    n, top, sides = sec(1.8), .62, []
    for side in range(2):
        env = [(i / n / top) ** 2 if i < n * top else math.exp(-(i / n - top) * 9) for i in range(n)]
        sweep = scale(band(noise(n, rng), [300 + 3200 * min(1, i / n / top) ** 2 for i in range(n)], 1.6), 1)
        out = [.7 * s * e for s, e in zip(sweep, env)]
        for f, g in ((146.8, .35), (220, .3), (293.7, .25), (440, .16), (880, .08)):
            ph = side * .7
            for i in range(n):
                ph += TAU * f * (.75 + .25 * min(1, i / n / top)) * (1 + .002 * side) / SR
                out[i] += g * math.sin(ph) * env[i]
        sides.append(fade(out, .02, .25))
    return sides, .75


SOUNDS = {"S_Veter": (veter, 11), "S_Peshchera": (peshchera, 12), "S_Ogon": (ogon, 13), "S_Voda": (voda, 14),
          "S_Kristall": (kristall, 15), "S_Portal": (portal, 16), "S_Pryzhok": (pryzhok, 17),
          "S_Prizemlenie": (prizemlenie, 18), "S_Portal_Perehod": (portal_perehod, 19)}
for _k in range(1, 4):
    SOUNDS[f"S_Kaplya_{_k}"] = (kaplya, 20 + _k)
for _k in range(1, 6):
    SOUNDS[f"S_Shag_Sneg_{_k}"] = (shag_sneg, 30 + _k)
    SOUNDS[f"S_Shag_Kamen_{_k}"] = (shag_kamen, 40 + _k)
    SOUNDS[f"S_Shag_Derevo_{_k}"] = (shag_derevo, 50 + _k)


def save(folder, name):
    make, seed = SOUNDS[name]
    sides, peak = make(random.Random(seed))
    k = peak * 32767 / max(abs(v) for s in sides for v in s)
    data = array.array("h", (int(s[i] * k) for i in range(len(sides[0])) for s in sides))
    with wave.open(os.path.join(folder, name + ".wav"), "wb") as f:
        f.setnchannels(len(sides))
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(data.tobytes())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    os.makedirs(sys.argv[1], exist_ok=True)
    for sound in SOUNDS:
        if len(sys.argv) < 3 or any(part in sound for part in sys.argv[2:]):
            save(sys.argv[1], sound)
            print(sound)
