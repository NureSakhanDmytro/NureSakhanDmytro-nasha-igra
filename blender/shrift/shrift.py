# Шрифт «Льдинка» для надписей на экране: узкие буквы со скошенными, как у льда, углами. Рисует сам, чужих шрифтов нет.
# Запуск: python shrift.py <папка> [имя толщина наклон], без них получится Ldinka.ttf. Строчные буквы такие же, как заглавные.
# Жирная для подсказки про инвентарь: python shrift.py <папка> Ldinka_zhirnaya 112 0. Наклонная: Ldinka_kosaya 112 0.16
import math, struct, sys, os

IMYA = sys.argv[2] if len(sys.argv) > 2 else 'Ldinka'; NAKLON = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
H, TOL, C = 620, int(sys.argv[3]) if len(sys.argv) > 3 else 80, 105          # высота по осевой линии, толщина линии, скос угла
W = 290


def okr(w=W, x=0):                # «круглая» буква: прямоугольник со срезанными углами
    return [(x + C, 0), (x + w - C, 0), (x + w, C), (x + w, H - C), (x + w - C, H), (x + C, H), (x, H - C), (x, C), (x + C, 0)]


M = H / 2 + 10
S = [(W, H - C), (W - C, H), (C, H), (0, H - C), (0, C), (C, 0), (W - C, 0), (W, C)]
R = [(0, 0), (0, H), (W - C, H), (W, H - C), (W, M - 40 + C - 30), (W - C, M - 70), (0, M - 70)]
MYAG = [(0, M + 20), (W - C, M + 20), (W, M + 20 - C), (W, C), (W - C, 0), (0, 0)]
E3 = [[(0, H - C), (C, H), (W - C, H), (W, H - C), (W, M + 70), (W - 70, M)], [(W - 70, M), (W, M - 70), (W, C), (W - C, 0), (C, 0), (0, C)], [(95, M), (W - 70, M)]]
B = {
    'А': (W, [[(0, 0), (0, H - C), (C, H), (W - C, H), (W, H - C), (W, 0)], [(0, 210), (W, 210)]]),
    'Б': (W, [[(W - 20, H), (0, H), (0, 0)], MYAG]),
    'В': (W, [[(0, 0), (0, H), (W - C, H), (W - 15, H - 90), (W - 15, M + 75), (W - 80, M)], [(0, M), (W - 80, M), (W, M - 80), (W, C), (W - C, 0), (0, 0)]]),
    'Г': (W - 30, [[(0, 0), (0, H), (W - 30, H)]]),
    'Д': (W + 60, [[(0, -95), (0, 0), (W + 60, 0), (W + 60, -95)], [(50, 0), (90, H), (W + 10, H), (W + 10, 0)]]),
    'Е': (W - 20, [[(W - 20, H), (0, H), (0, 0), (W - 20, 0)], [(0, M), (W - 60, M)]]),
    'Ж': (W + 130, [[(210, 0), (210, H)], [(0, H), (0, H - 90), (110, M), (0, 90), (0, 0)], [(420, H), (420, H - 90), (310, M), (420, 90), (420, 0)], [(110, M), (310, M)]]),
    'З': (W, E3),
    'И': (W, [[(0, H), (0, 0)], [(0, 40), (W, H - 40)], [(W, H), (W, 0)]]),
    'К': (W, [[(0, 0), (0, H)], [(0, M), (110, M), (W, H - 90), (W, H)], [(110, M), (W, 90), (W, 0)]]),
    'Л': (W + 10, [[(0, 0), (110, H), (W - 100, H), (W + 10, 0)]]),
    'М': (W + 70, [[(0, 0), (0, H)], [(0, H - 30), (180, 215), (360, H - 30)], [(360, H), (360, 0)]]),
    'Н': (W, [[(0, 0), (0, H)], [(W, 0), (W, H)], [(0, M), (W, M)]]),
    'О': (W, [okr()]),
    'П': (W, [[(0, 0), (0, H), (W, H), (W, 0)]]),
    'Р': (W, [R]),
    'С': (W, [S]),
    'Т': (W + 10, [[(0, H), (W + 10, H)], [((W + 10) / 2, H), ((W + 10) / 2, 0)]]),
    'У': (W, [[(0, H), (0, M + 30), (C, M - 75), (W, M - 75)], [(W, H), (W, C), (W - C, 0), (30, 0)]]),
    'Ф': (W + 110, [[(200, -40), (200, H + 40)], [(C, 90), (400 - C, 90), (400, 90 + C), (400, H - 90 - C), (400 - C, H - 90), (C, H - 90), (0, H - 90 - C), (0, 90 + C), (C, 90)]]),
    'Х': (W, [[(0, H), (0, H - 80), (W, 80), (W, 0)], [(W, H), (W, H - 80), (0, 80), (0, 0)]]),
    'Ц': (W + 60, [[(0, H), (0, 0), (W + 60, 0), (W + 60, -95)], [(W, H), (W, 0)]]),
    'Ч': (W, [[(0, H), (0, M + 30), (C, M - 75), (W, M - 75)], [(W, H), (W, 0)]]),
    'Ш': (W + 130, [[(0, H), (0, 0), (420, 0), (420, H)], [(210, 0), (210, H)]]),
    'Щ': (W + 190, [[(0, H), (0, 0), (480, 0), (480, -95)], [(210, 0), (210, H)], [(420, 0), (420, H)]]),
    'Ъ': (W + 80, [[(0, H), (80, H), (80, 0)], [(x + 80, y) for x, y in MYAG]]),
    'Ы': (W + 130, [[(0, H), (0, 0)], MYAG, [(420, H), (420, 0)]]),
    'Ь': (W, [[(0, H), (0, 0)], MYAG]),
    'Э': (W, [[(W - x, y) for x, y in S], [(70, M), (W, M)]]),
    'Ю': (W + 150, [[(0, 0), (0, H)], [(0, M), (150, M)], okr(W, 150)]),
    'Я': (W, [[(W - x, y) for x, y in R], [(120, M - 70), (0, 100), (0, 0)]]),
    'D': (W, [[(0, 0), (0, H), (W - C, H), (W, H - C), (W, C), (W - C, 0), (0, 0)]]),
    'F': (W - 20, [[(W - 20, H), (0, H), (0, 0)], [(0, M), (W - 60, M)]]),
    'G': (W, [[(W, H - C), (W - C, H), (C, H), (0, H - C), (0, C), (C, 0), (W - C, 0), (W, C), (W, M - 20), (150, M - 20)]]),
    'I': (0, [[(0, 0), (0, H)]]),
    'J': (W - 30, [[(W - 30, H), (W - 30, C), (W - 30 - C, 0), (C, 0), (0, C)]]),
    'L': (W - 30, [[(0, H), (0, 0), (W - 30, 0)]]),
    'N': (W, [[(0, 0), (0, H)], [(0, H - 40), (W, 40)], [(W, H), (W, 0)]]),
    'Q': (W, [okr(), [(W - 120, 130), (W + 20, -30)]]),
    'R': (W, [R, [(140, M - 70), (W, 100), (W, 0)]]),
    'S': (W, [[(W, H - C), (W - C, H), (C, H), (0, H - C), (0, M + 75), (75, M), (W - 75, M), (W, M - 75), (W, C), (W - C, 0), (C, 0), (0, C)]]),
    'U': (W, [[(0, H), (0, C), (C, 0), (W - C, 0), (W, C), (W, H)]]),
    'V': (W, [[(0, H), (0, 230), (W / 2, 0), (W, 230), (W, H)]]),
    'W': (W + 130, [[(0, H), (0, 0), (420, 0), (420, H)], [(210, 0), (210, H)]]),
    'Y': (W, [[(0, H), (0, H - 110), (W / 2, M - 40), (W, H - 110), (W, H)], [(W / 2, M - 40), (W / 2, 0)]]),
    'Z': (W, [[(0, H), (W, H), (W, H - 90), (0, 90), (0, 0), (W, 0)]]),
    '1': (110, [[(0, H - 110), (110, H), (110, 0)]]),
    '2': (W, [[(0, H - C), (C, H), (W - C, H), (W, H - C), (W, M + 40), (0, 100), (0, 0), (W, 0)]]),
    '4': (W, [[(W - 60, 0), (W - 60, H), (0, 190), (0, 150), (W, 150)]]),
    '5': (W, [[(W, H), (0, H), (0, M + 40), (W - C, M + 40), (W, M + 40 - C), (W, C), (W - C, 0), (C, 0), (0, C)]]),
    '6': (W, [[(W, H - C), (W - C, H), (C, H), (0, H - C), (0, C), (C, 0), (W - C, 0), (W, C), (W, M + 20 - C), (W - C, M + 20), (0, M + 20)]]),
    '7': (W, [[(0, H), (W, H), (W, H - 100), (90, 0)]]),
    '8': (W, [okr(), [(0, M), (W, M)]]),
    '.': (0, [[(0, -40), (0, 40)]]), ',': (20, [[(20, 40), (20, -40), (0, -130)]]),
    ':': (0, [[(0, 40), (0, 120)], [(0, H - 180), (0, H - 100)]]),
    '!': (0, [[(0, H), (0, 190)], [(0, -40), (0, 40)]]),
    '?': (W, [[(0, H - C), (C, H), (W - C, H), (W, H - C), (W, M + 60), (W / 2, M - 60), (W / 2, 180)], [(W / 2, -40), (W / 2, 40)]]),
    '-': (150, [[(0, M), (150, M)]]), '—': (420, [[(0, M), (420, M)]]),
    '[': (90, [[(90, H + 60), (0, H + 60), (0, -60), (90, -60)]]), ']': (90, [[(0, H + 60), (90, H + 60), (90, -60), (0, -60)]]),
    '(': (80, [[(80, H + 60), (0, H - 40), (0, 40), (80, -60)]]), ')': (80, [[(0, H + 60), (80, H - 40), (80, 40), (0, -60)]]),
    '↓': (W, [[(W / 2, H + 40), (W / 2, 60)], [(0, 250), (W / 2, 20), (W, 250)], [(W / 2, 20), (W / 2, 160)]]),
    '«': (210, [[(90, M + 120), (0, M), (90, M - 120)], [(210, M + 120), (120, M), (210, M - 120)]]),
    '»': (210, [[(0, M + 120), (90, M), (0, M - 120)], [(120, M + 120), (210, M), (120, M - 120)]]),
}
B['3'] = B['З']; B['0'] = B['О']; B['9'] = (W, [[(W - x, H - y) for x, y in B['6'][1][0]]])
B['Ё'] = (B['Е'][0], B['Е'][1] + [[(65, H + 95), (65, H + 165)], [(205, H + 95), (205, H + 165)]])
B['Й'] = (W, B['И'][1] + [[(70, H + 160), (100, H + 110), (190, H + 110), (220, H + 160)]])
for k, r in zip('ABCEHKMOPTX', 'АВСЕНКМОРТХ'):
    B[k] = B[r]


def obolochka(p):                                   # выпуклая оболочка, обход по часовой стрелке, как ждёт TrueType
    p = sorted(set(p))
    def pol(q):
        o = []
        for a in q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (a[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (a[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(a)
        return o[:-1]
    return (pol(p) + pol(p[::-1]))[::-1]


def kontury(linii):
    r = []
    for l in linii:
        k = []
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(l, l[1:])):
            d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d; nx, ny = -uy * TOL / 2, ux * TOL / 2
            # свободные концы срезаны наискось
            a = 26 if i == 0 and l[0] != l[-1] else 0; b = 26 if i == len(l) - 2 and l[0] != l[-1] else 0
            k.append([(x0 + nx - ux * a, y0 + ny - uy * a), (x0 - nx + ux * a, y0 - ny + uy * a), (x1 + nx - ux * b, y1 + ny - uy * b), (x1 - nx + ux * b, y1 - ny + uy * b)])
        for q in k:
            r.append(obolochka([(round(x), round(y)) for x, y in q]))
        styk = list(zip(k, k[1:])) + ([(k[-1], k[0])] if l[0] == l[-1] else [])
        for q, s in styk:                           # стык двух отрезков: скошенный уголок
            r.append(obolochka([(round(x), round(y)) for x, y in q[2:] + s[:2]]))
    return [k for k in r if len(k) > 2]


def glif(shir, linii):
    ks = [[(round(x + 40 + OTST + (y - H / 2) * NAKLON), y + 40) for x, y in k] for k in kontury(linii)]
    P = [p for k in ks for p in k]; xs, ys = [p[0] for p in P], [p[1] for p in P]
    o = struct.pack('>hhhhh', len(ks), min(xs), min(ys), max(xs), max(ys)); n = -1
    for k in ks:
        n += len(k); o += struct.pack('>H', n)
    o += struct.pack('>H', 0) + bytes([1 | 0x40] + [1] * (len(P) - 1))
    for v in (xs, ys):
        o += b''.join(struct.pack('>h', b - a) for a, b in zip([0] + v, v))
    return o + b'\0' * (-len(o) % 4), min(xs), (min(xs), min(ys), max(xs), max(ys)), len(P), len(ks)


OTST = 34                                           # просвет по бокам буквы
znaki = sorted(B); glify = [b'']; meriki = [(420, 0)]; kart = {32: 1, 160: 1}; glify.append(b''); meriki.append((230, 0)); ram = []; mp = mk = 0
for z in znaki:
    d, lsb, bb, np_, nk = glif(*B[z]); kart[ord(z)] = len(glify)
    if z.lower() != z:
        kart[ord(z.lower())] = len(glify)
    glify.append(d); meriki.append((round(B[z][0]) + 80 + 2 * OTST, lsb)); ram.append(bb); mp, mk = max(mp, np_), max(mk, nk)
n = len(glify); bb = (min(b[0] for b in ram), min(b[1] for b in ram), max(b[2] for b in ram), max(b[3] for b in ram))
loca, p = b'', 0
for g in glify:
    loca += struct.pack('>I', p); p += len(g)
loca += struct.pack('>I', p)
VERH, NIZ = 900, -200
kody = sorted(kart); seg = [[c, c, kart[c]] for c in kody] + [[0xFFFF, 0xFFFF, 0]]; sc = len(seg); st = 2 ** int(math.log2(sc))
sub = struct.pack('>HHHH', sc * 2, st * 2, int(math.log2(st)), (sc - st) * 2) + b''.join(struct.pack('>H', s[1]) for s in seg) + b'\0\0' + b''.join(struct.pack('>H', s[0]) for s in seg) + b''.join(struct.pack('>H', (s[2] - s[0]) & 0xFFFF if s[2] else 1) for s in seg) + b'\0\0' * sc
cmap = struct.pack('>HHHHI', 0, 1, 3, 1, 12) + struct.pack('>HHH', 4, len(sub) + 6, 0) + sub
imya = {1: IMYA, 2: 'Regular', 3: 'Nasha igra: ' + IMYA, 4: IMYA, 5: 'Version 1.0', 6: IMYA}
zap, tx = b'', b''
for i, t in imya.items():
    t = t.encode('utf-16-be'); zap += struct.pack('>HHHHHH', 3, 1, 0x409, i, len(t), len(tx)); tx += t
T = {
    b'head': struct.pack('>IIIIHHqqhhhhHHhhh', 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, 1000, 3800000000, 3800000000, *bb, 0, 8, 2, 1, 0),
    b'hhea': struct.pack('>IhhhHhhhhhhhhhhhH', 0x10000, VERH, NIZ, 0, max(m[0] for m in meriki), 0, 0, bb[2], 1, 0, 0, 0, 0, 0, 0, 0, n),
    b'maxp': struct.pack('>IHHHHHHHHHHHHHH', 0x10000, n, mp, mk, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0),
    b'OS/2': struct.pack('>HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHII', 4, 400, 600, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 300, 0, b'\0' * 10, 0x201, 0, 0, 0, b'NIGR', 0x40, 32, 0x2014, VERH, NIZ, 0, VERH, -NIZ, 5, 0) + struct.pack('>hhHHH', 700, 700, 0, 32, 0),
    b'hmtx': b''.join(struct.pack('>Hh', *m) for m in meriki), b'cmap': cmap, b'loca': loca, b'glyf': b''.join(glify),
    b'name': struct.pack('>HHH', 0, len(imya), 6 + 12 * len(imya)) + zap + tx, b'post': struct.pack('>IIhhIIIII', 0x30000, 0, -100, 50, 0, 0, 0, 0, 0)}


def summa(d):
    d += b'\0' * (-len(d) % 4)
    return sum(struct.unpack('>%dI' % (len(d) // 4), d)) & 0xFFFFFFFF


k = len(T); st = 2 ** int(math.log2(k)); shapka = struct.pack('>IHHHH', 0x10000, k, st * 16, int(math.log2(st)), (k - st) * 16); telo = b''; p = 12 + 16 * k
for t in sorted(T):
    d = T[t]; shapka += t + struct.pack('>III', summa(d), p + len(telo), len(d)); telo += d + b'\0' * (-len(d) % 4)
f = shapka + telo; i = f.index(T[b'head']); f = f[:i + 8] + struct.pack('>I', (0xB1B0AFBA - summa(f)) & 0xFFFFFFFF) + f[i + 12:]
open(os.path.join(sys.argv[1], IMYA + '.ttf'), 'wb').write(f); print('GOTOVO', n, 'znakov', len(f), 'bayt')
