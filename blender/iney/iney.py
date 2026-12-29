# Тонкий лёд по краям экрана: прозрачная белёсая плёнка, в ней еле видны перья и снежинки. Рисует сам, чужих картинок нет.
# python blender/iney/iney.py ПАПКА    (нужен numpy, подойдёт python из Блендера)
# Пишет T_Iney.png: R тонкий рисунок, G когда лёд сюда дорастает (0 сразу у края, 1 последним), B толщина льда.
import sys, os, math, zlib, struct
import numpy as np
OUT = sys.argv[-1]
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 900
rnd = np.random.default_rng(12)
ris = np.zeros((H, W), np.float32)
kogda = np.ones((H, W), np.float32)


def otrezok(x0, y0, x1, y1, tol, yark, t0, t1):     # ледяная игла: к концу тоньше
    r = tol + 2
    a, b = max(int(min(x0, x1) - r), 0), min(int(max(x0, x1) + r) + 1, W)
    c, d = max(int(min(y0, y1) - r), 0), min(int(max(y0, y1) + r) + 1, H)
    if a >= b or c >= d:
        return
    X, Y = np.meshgrid(np.arange(a, b), np.arange(c, d))
    dx, dy = x1 - x0, y1 - y0
    u = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
    s = np.hypot(X - x0 - u * dx, Y - y0 - u * dy)
    v = np.clip(tol * (1 - .65 * u) + .5 - s, 0, 1) * yark
    kus, kk = ris[c:d, a:b], kogda[c:d, a:b]
    kk[v > .04] = np.minimum(kk[v > .04], (t0 + (t1 - t0) * u)[v > .04])
    np.maximum(kus, v, out=kus)


def kray(x, y):                                     # 0 у края экрана, 1 в середине; в углах инея больше
    a, b = min(x, W - x) / (W / 2), min(y, H - y) / (H / 2)
    return min(max(min(a * 1.25, b) + .22 * (max(a, b) - .5), 0), 1)


def vremya(x, y):
    return min(kray(x, y) * 1.9, 1)


def pero(x, y, ug, dl, tol, yark, glub):
    n = max(int(dl / 9), 2)
    for i in range(n):
        ug += rnd.normal(0, .035)
        x1, y1 = x + math.cos(ug) * dl / n, y + math.sin(ug) * dl / n
        k = 1 - i / n
        otrezok(x, y, x1, y1, tol * (.45 + .55 * k), yark, vremya(x, y), vremya(x1, y1))
        if glub and i:
            for z in (-1, 1):
                pero(x1, y1, ug + z * math.radians(58), dl * (.10 + .30 * k) * rnd.uniform(.7, 1.15), tol * .6, yark * .85, glub - 1)
        x, y = x1, y1


def snezhinka(x, y, r):
    ug, t = rnd.uniform(0, math.pi), vremya(x, y)
    vetki = [(p, rnd.uniform(.22, .42) * (1.15 - p)) for p in (.35, .55, .75)]
    for k in range(6):
        a = ug + k * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        otrezok(x, y, x + c * r, y + s * r, max(r * .035, 1.1), 1, t, t)
        for p, d in vetki:
            for z in (-1, 1):
                b = a + z * math.pi / 3
                px, py = x + c * r * p, y + s * r * p
                otrezok(px, py, px + math.cos(b) * r * d, py + math.sin(b) * r * d, max(r * .026, .9), .95, t, t)
        b = ug + (k + 1) * math.pi / 3
        otrezok(x + c * r * .2, y + s * r * .2, x + math.cos(b) * r * .2, y + math.sin(b) * r * .2, max(r * .025, .9), .8, t, t)


for storona in range(4):                            # перья растут от всех краёв
    dlina = W if storona < 2 else H
    q = 0
    while q < dlina:
        x, y, ug = [(q, 0, math.pi / 2), (q, H, -math.pi / 2), (0, q, 0), (W, q, math.pi)][storona]
        ugol = abs(q / dlina - .5) * 2              # ближе к углам перья длиннее
        pero(x, y, ug + rnd.normal(0, .38), rnd.uniform(45, 105) * (.75 + 1.1 * ugol ** 2), rnd.uniform(1.5, 2.6), rnd.uniform(.55, .9), 2)
        q += rnd.uniform(17, 34)
sn = []
for _ in range(6000):
    x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(9, 34)
    k = kray(x, y)
    if k < .40 and rnd.random() < (1 - k / .40) ** .8 and all(math.hypot(x - a, y - b) > (r + c) * 1.05 for a, b, c in sn):
        sn.append((x, y, r))
    if len(sn) > 70:
        break
for s in sn:
    snezhinka(*s)


def pyatna(n):                                      # плавные пятна
    g = rnd.random((n * 9 // 16 + 3, n + 3))
    y, x = np.linspace(0, g.shape[0] - 2.001, H), np.linspace(0, g.shape[1] - 2.001, W)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx) * (1 - fy) + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx) * fy


def shum(n, sloi=4):                                # пятна разного размера вместе
    z = sum(pyatna(n * 2 ** i) * .5 ** i for i in range(sloi))
    return z / sum(.5 ** i for i in range(sloi))


def oskolki(n, X, Y):                               # плоские осколки: номер ближайшей точки и расстояние до границы
    t = np.stack([rnd.uniform(-60, W + 60, n), rnd.uniform(-60, H + 60, n)], 1)
    d1, d2, nom = np.full((H, W), 1e9, np.float32), np.full((H, W), 1e9, np.float32), np.zeros((H, W), int)
    for k, (x, y) in enumerate(t):
        d = np.hypot(X - x, Y - y).astype(np.float32)
        blizhe = d < d1
        d2 = np.where(blizhe, d1, np.minimum(d2, d))
        nom[blizhe] = k
        d1 = np.minimum(d1, d)
    return rnd.random(n)[nom], d2 - d1


X, Y = np.meshgrid(np.arange(W), np.arange(H))
a, b = np.minimum(X, W - X) / (W / 2), np.minimum(Y, H - Y) / (H / 2)
K = np.clip(1 - np.sqrt(np.clip(1 - a * 1.15, 0, 1) ** 5 + np.clip(1 - b, 0, 1) ** 5), 0, 1)     # края плавные, углы круглые
Xs, Ys = X + 46 * (shum(9) - .5), Y + 46 * (shum(9) - .5)
c1, g1 = oskolki(260, Xs, Ys)
kogda = np.clip(K * 2.5 + .30 * (shum(7) - .5) + .10 * (c1 - .5) + .04, 0, 1)                   # граница неровная, как у настоящего льда
treshchiny = np.exp(-(g1 / 1.6) ** 2) * np.clip(shum(8) * 2.4 - .9, 0, 1)
lyod = .52 + .55 * (shum(5) - .5) + .20 * (c1 - .5) + .30 * (shum(40, 3) - .5)
ris = np.clip(ris * .8 + treshchiny * .7, 0, 1)
tuman = np.clip(lyod, 0, 1)
im = (np.clip(np.stack([ris, kogda, tuman], -1), 0, 1) * 255 + .5).astype(np.uint8)
syr = b"".join(b"\0" + im[i].tobytes() for i in range(H))
kus = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
open(os.path.join(OUT, "T_Iney.png"), "wb").write(b"\x89PNG\r\n\x1a\n" + kus(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + kus(b"IDAT", zlib.compress(syr, 9)) + kus(b"IEND", b""))
print("GOTOVO")
