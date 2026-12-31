# Текстуры корабля «Довга зима». Запуск: blender -b --factory-startup -P blender/korabl/tekstury.py -- [имена через пробел]
# Каждая поверхность рисуется здесь целиком, готовых картинок из сети нет. Все бесшовные.
# _C цвет относительно среднего (в материале умножается на Tsvet), _N рельеф, _M: R тени в щелях, G шероховатость, B где краска слабее.
import bpy, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tekstury'); os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
F = np.float32
class T:
    "Одна поверхность: n точек на s сантиметров"
    def __init__(t, n, s, seed): t.n, t.s, t.r = n, s, np.random.default_rng(seed); t.v, t.u = np.meshgrid(np.arange(n, dtype=F)*s/n, np.arange(n, dtype=F)*s/n, indexing='ij')
    def shum(t, big, small=None, beta=1.8, tyanut=1):
        "Бесшовный шум 0..1: пятна от big до small см, tyanut вытягивает вдоль u"
        n = t.n; f = np.fft.fftfreq(n, t.s/n).astype(F); fu = np.fft.rfftfreq(n, t.s/n).astype(F)
        k = np.sqrt((fu[None]*tyanut)**2+f[:, None]**2); k[0, 0] = 1
        a = np.where(k < 1/big, (k*big)**4, (k*big)**-beta); a[0, 0] = 0
        if small: a = a*np.exp(-(k*small)**2)
        z = np.fft.irfft2(np.fft.rfft2(t.r.standard_normal((n, n)).astype(F))*a, s=(n, n)).astype(F)
        z = (z-z.mean())/z.std(); return np.clip(z*.18+.5, 0, 1)
    def doski(t, w, l):
        "Доски вдоль u: номер, расстояние до шва поперёк и вдоль"
        m = round(t.s/w); row = np.floor(t.v/w).astype(int) % m; k = round(t.s/l); off = t.r.uniform(0, l, m)[row]
        x = (t.u+off) % t.s; col = np.floor(x/l).astype(int) % k; a = t.v % w; b = x % l
        return row*k+col, np.minimum(a, w-a), np.minimum(b, l-b)
    def po(t, idx, lo, hi): return t.r.uniform(lo, hi, idx.max()+1).astype(F)[idx]
    def carapiny(t, k, l, w=.06, vdol=None):
        "Царапины: k штук длиной до l см"
        z = np.zeros((t.n, t.n), F); q = t.n/t.s
        for _ in range(k):
            a = t.r.uniform(0, np.pi) if vdol is None else t.r.normal(0, vdol); L = t.r.uniform(.2, 1)*l; m = int(L*q*1.5)+2; s = np.linspace(-1, 1, m); c = t.r.uniform(-.12, .12)
            x = t.r.uniform(0, t.s)+s*L/2*np.cos(a)-c*L*s*s*np.sin(a); y = t.r.uniform(0, t.s)+s*L/2*np.sin(a)+c*L*s*s*np.cos(a)
            g = t.r.uniform(.3, 1)*(1-s**4)
            for d in range(max(1, round(w*q))): z[((y*q).astype(int)+d) % t.n, (x*q).astype(int) % t.n] = g
        return z
def st(x, a, b): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def mix(a, b, k): return a+(b-a)*k
def rgb(*c): return np.array(c, F)
def cvet(k, *stops):
    "Переход между цветами по k 0..1"
    p = np.linspace(0, 1, len(stops)); return np.stack([np.interp(k, p, [s[i] for s in stops]).astype(F) for i in range(3)], -1)
def blur(z, r):
    f = np.fft.fftfreq(z.shape[0]).astype(F); fu = np.fft.rfftfreq(z.shape[0]).astype(F)
    return np.fft.irfft2(np.fft.rfft2(z)*np.exp(-2*(np.pi*r)**2*(fu[None]**2+f[:, None]**2)), s=z.shape).astype(F)
def png(name, a):
    n = a.shape[0]; b = np.ones((n, n, 4), F); b[..., :3] = a[::-1]
    im = bpy.data.images.new(name, n, n); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.clip(b, 0, 1).ravel()); im.filepath_raw = os.path.join(OUT, name+'.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def save(t, name, c, h, rough, mask=None):
    "c линейный цвет, h высота в см"
    if c.ndim == 2: c = np.repeat(c[..., None], 3, -1)
    c = np.clip(c/c.reshape(-1, 3).mean(0)*.4, 0, 1); png(f'T_{name}_C', np.where(c < .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055))
    q = t.n/t.s; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*q/2; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*q/2
    l = 1/np.sqrt(dx*dx+dy*dy+1); png(f'T_{name}_N', np.stack([-dx*l*.5+.5, -dy*l*.5+.5, l*.5+.5], -1))
    ao = np.clip(1-sum(np.maximum(blur(h, r*q)-h, 0)*k for r, k in ((.4, 5), (1.5, 2.5))), .15, 1)
    png(f'T_{name}_M', np.stack([ao, rough, np.full_like(h, 0) if mask is None else mask], -1)); print('TEKSTURA', name, t.n, t.s)
def sloi(t):
    "Где краска держится хуже: крупные пятна с рваным краем. Порог задаёт Iznos в материале"
    return np.clip(t.shum(45, .3, 1.35)*.75+t.shum(6, .15, 1.2)*.25, 0, 1)
def volokna(t, idx, shag=1.3):
    "Рисунок дерева: годовые кольца, поры и волокна вдоль u"
    a = t.shum(26, 1.2, 2.8, 9)+t.po(idx, 0, 9); k = np.abs(((a*9/shag) % 1)-.5)*2; k = k**1.6; f = t.shum(1.2, .05, .9, 45); p = st(t.shum(.5, .04, .5, 30), .66, .8)
    return k, f, p

S = {}
def tex(n, s, seed):
    def d(fn): S[fn.__name__] = (fn, n, s, seed); return fn
    return d
@tex(2048, 160, 1)
def Derevo(t):          # мебель: лакированный шпон, рейки по 20 см
    i, a, b = t.doski(20, 160); k, f, p = volokna(t, i); g = t.po(i, .82, 1.15); sh = st(a, .03, .14); w = t.shum(30, .5)
    x = np.clip(.62-k*.42+(f-.5)*.8, 0, 1); c = cvet(x, (.16, .075, .032), (.33, .175, .085), (.5, .3, .165))*g[..., None]
    z = t.carapiny(90, 14); c = c*mix(.62, 1, 1-p*.8)[..., None]*mix(.35, 1, sh)[..., None]*mix(.86, 1.1, w)[..., None]; c = mix(c, c*1.45, z[..., None]*.5)
    save(t, 'Derevo', c, sh*.06-p*.012+f*.006-z*.008, np.clip(.36+(1-w)*.22+p*.2+z*.2+(1-sh)*.3, 0, 1), sloi(t))
@tex(2048, 400, 2)
def Paluba(t):          # палуба: доски 12,5 см, чёрные швы, пробки, соль и потёртости
    i, a, b = t.doski(12.5, 200); k, f, p = volokna(t, i, .8); g = t.po(i, .7, 1.22); sy = t.po(i, 0, 1); d = np.minimum(a, b); shov = 1-st(d, .28, .62)
    x = np.clip(.62-k*.4+(f-.5)*1, 0, 1); c = cvet(x, (.13, .07, .04), (.3, .175, .1), (.46, .3, .19))*g[..., None]
    w = st(t.shum(120, .6, 1.5)*.7+t.shum(9, .3, 1.2)*.3, .46, .66); ser = c.mean(-1, keepdims=True)*rgb(1.12, 1.1, 1.05); c = mix(c, ser, (.25+.5*sy*w)[..., None])
    prob = np.exp(-(((b-4)/.8)**2+((a-6.25)/.8)**2)*1.5); c = c*mix(1, .55, np.clip(prob, 0, 1))[..., None]
    sol = st(t.shum(70, 1, 1.8), .5, .95)*st(t.shum(6, .3, 1.2), .3, .75); c = mix(c, rgb(.5, .5, .48), sol[..., None]*.35); c = c*mix(.7, 1, st(a, .3, 2.2))[..., None]
    c = mix(c, rgb(.012, .012, .013), shov[..., None]); z = t.carapiny(160, 30); c = c*(1+z[..., None]*.35)
    save(t, 'Paluba', c, st(d, .25, .9)*.22+f*.03+(k-.5)*.02+t.po(i, -.04, .04)-z*.02, np.clip(.66+w*.15-shov*.12+(f-.5)*.3, 0, 1), sloi(t))
@tex(2048, 300, 3)
def Kraska(t):          # крашеная сталь: листы 150 см, сварка, заклёпки, подтёки, грязь
    a = t.u % 150; b = t.v % 150; a = np.minimum(a, 150-a); b = np.minimum(b, 150-b); d = np.minimum(a, b); val = np.exp(-(d/.55)**2)*(.6+.8*t.shum(1.2, .3, .6))
    r = np.zeros_like(a)
    for e, o in ((a, t.v), (b, t.u)): r = np.maximum(r, st(1-np.sqrt((e-4)**2+((o % 12.5)-6.25)**2)/1.15, 0, .55))
    kor = t.shum(1.3, .25, .8); vm = t.shum(60, 4, 2.4); gr = t.shum(80, .4, 1.5); pod = t.shum(9, .3, 1.2, .06); m = sloi(t)
    c = np.ones((t.n, t.n, 3), F)*mix(.88, 1.08, gr)[..., None]; g = st(gr, .45, 1)*.45+st(pod, .55, .85)*.35+np.exp(-(d/2.2)**2)*.3
    c = mix(c, rgb(.55, .48, .4), np.clip(g, 0, .75)[..., None]); z = t.carapiny(120, 20); c = c*(1-z[..., None]*.22)
    save(t, 'Kraska', c, val*.16+r*.28+kor*.012+vm*.5-z*.01, np.clip(.4+g*.4+(kor-.5)*.12+z*.2, 0, 1), np.clip(m+val*.1+r*.08+z*.12, 0, 1))
@tex(2048, 200, 4)
def Metall(t):          # голая сталь: прокат, царапины, разводы масла
    f = t.shum(.5, .04, .5, 60); g = t.shum(35, .3, 1.5); o = st(t.shum(40, 1.5, 2.2), .5, .95); z = t.carapiny(420, 25, vdol=.5)+t.carapiny(150, 12); z = np.clip(z, 0, 1)
    c = cvet(np.clip(.5+(g-.5)*1.2+(f-.5)*.5, 0, 1), (.43, .435, .445), (.52, .525, .53), (.6, .605, .61)); c = mix(c, c*rgb(.62, .55, .47), o[..., None]*.45); c = mix(c, c*1.35, z[..., None]*.6)
    save(t, 'Metall', c, f*.006-z*.012+t.shum(18, 2, 2.4)*.09, np.clip(.36+(g-.5)*.4+(f-.5)*.25-o*.1+z*.1, .08, 1), sloi(t))
@tex(2048, 300, 5)
def Linoleum(t):        # пол кают: линолеум с крошкой, стыки полос 150 см, следы обуви
    kr = t.shum(.75, .22, .5); k2 = t.shum(.9, .25, .5); a = np.minimum(t.v % 150, 150-t.v % 150); shov = 1-st(a, .1, .3); w = t.shum(90, .5, 1.6); m = t.shum(12, .4, 1.5)
    c = np.ones((t.n, t.n, 3), F)*mix(.9, 1.08, m)[..., None]; c = mix(c, rgb(.5, .44, .38), st(kr, .63, .7)[..., None]*.75); c = mix(c, rgb(1.45, 1.42, 1.36), st(k2, .65, .72)[..., None]*.7)
    g = st(w, .45, 1)*.5+np.exp(-(a/4)**2)*.22; c = c*(1-g[..., None]*rgb(.75, .85, 1)); s = np.clip(t.carapiny(110, 13, .5), 0, 1); s = blur(s, .5); c = c*(1-s[..., None]*.35)
    save(t, 'Linoleum', c, -shov*.09+t.shum(25, 3, 2.4)*.07+kr*.006, np.clip(.34+g*.55+(m-.5)*.3+s*.22+shov*.3, 0, 1), sloi(t))
@tex(2048, 200, 6)
def Plitka(t):          # плитка 20 см: фаска, затирка, трещины
    i = (np.floor(t.v/20)*10+np.floor(t.u/20)).astype(int); a = np.minimum(t.u % 20, 20-t.u % 20); b = np.minimum(t.v % 20, 20-t.v % 20); d = np.minimum(a, b)
    pl = st(d, .22, .55); g = t.po(i, .9, 1.07); w = t.shum(50, .4, 1.5); y = t.shum(5, .3, 1.4); kr = np.exp(-(np.abs(t.shum(30, 1.2, 3)-.5)/.0022)**2)*(t.po(i, 0, 1) > .9)
    c = np.ones((t.n, t.n, 3), F)*(g*mix(.95, 1.05, y))[..., None]; c = c*(1-(st(w, .45, 1)*.3+np.exp(-(d/1.3)**2)*.18)[..., None]*rgb(.7, .85, 1)); c = mix(rgb(.4, .37, .33)*mix(.6, 1.1, w)[..., None], c, pl[..., None]); c = c*(1-kr[..., None]*.6)
    nx = t.po(i, -.004, .004)*(t.u % 20-10)+t.po(i, -.004, .004)*(t.v % 20-10)
    save(t, 'Plitka', c, st(d, .18, .9)*.17+nx*pl-kr*.03+y*.008, np.clip(mix(.85, .16+st(w, .45, .8)*.28+(y-.5)*.12, pl), 0, 1), sloi(t))
@tex(2048, 120, 7)
def Rifl(t):            # рифлёная сталь: «чечевица» в шахматном порядке, стёртые верхушки, масло
    h = np.zeros_like(t.u)
    for ox, oy, s in ((0, 0, 1), (3, 3, -1)):
        x = (t.u+ox) % 6-3; y = (t.v+oy) % 6-3; p = (x+s*y)/1.414; q = (x-s*y)/1.414; h = np.maximum(h, st(1-(p/2.1)**2-(q/.55)**2, 0, .75))
    w = t.shum(50, .4, 1.5); f = t.shum(1, .06, .8); o = st(t.shum(45, 1.2, 2.2), .48, .95); z = np.clip(t.carapiny(260, 14), 0, 1)
    c = cvet(np.clip(.5+(w-.5)*.9+(f-.5)*.4, 0, 1), (.25, .25, .255), (.38, .38, .385), (.48, .48, .48)); c = c*(1+h[..., None]*st(w, .3, .7)[..., None]*.75); c = mix(c, c*rgb(.42, .36, .3), (o*(1-h*.6))[..., None]*.75); c = c*(1+z[..., None]*.35)
    save(t, 'Rifl', c, h*.24+f*.008-z*.008+t.shum(30, 4, 2.4)*.08, np.clip(.5-h*.16*st(w, .3, .7)+(w-.5)*.25-o*.2+(f-.5)*.2, .1, 1), np.clip(sloi(t)+h*.12, 0, 1))
@tex(2048, 100, 8)
def Tkan(t):            # шерстяное одеяло: саржа, ворс, мягкие складки
    p = .42; a = (t.u % 1.25)/1.25
    k = 100/240; x = t.u/k; y = t.v/k; n = np.sin(np.pi*2*(x+y)/2)*.5+.5; m = np.sin(np.pi*2*y)*.5+.5; vors = t.shum(.6, .05, .5); g = t.shum(22, .5, 1.7)
    sk = t.shum(45, 9, 2.8); c = np.ones((t.n, t.n, 3), F)*(mix(.72, 1.15, n*.6+m*.4)*mix(.85, 1.15, g)*mix(.9, 1.1, vors))[..., None]
    save(t, 'Tkan', c, (n*.6+m*.4)*.05+vors*.05+sk*1.6, np.clip(.86+(vors-.5)*.3, 0, 1), sloi(t))
@tex(1024, 100, 9)
def Kozha(t):           # кожа: зерно и складки
    g = np.abs(t.shum(1.6, .25, 1)-.5)*4; s = np.abs(t.shum(14, .5, 1.6)-.5); s = np.exp(-(s/.012)**2); w = t.shum(28, .6, 1.6)
    c = np.ones((t.n, t.n, 3), F)*(mix(.8, 1.2, w)*(1-s*.3)*mix(.85, 1.05, np.clip(g, 0, 1)))[..., None]; save(t, 'Kozha', c, np.clip(g, 0, 1)*.045-s*.07, np.clip(.42+w*.2-.1*np.clip(g, 0, 1)+s*.2, 0, 1), sloi(t))
@tex(2048, 200, 10)
def Panel(t):           # стены внутри: гладкие крашеные панели по 100 см, рейка в стыке, винты, следы рук
    a = t.u % 100; a = np.minimum(a, 100-a); r = st(2.6-a, 0, .25); sh = np.exp(-((a-2.75)/.2)**2); v = st(1-np.sqrt((a-0)**2+((t.v % 25)-12.5)**2)/.7, 0, .4)
    w = t.shum(60, .5, 1.6); kor = t.shum(1.1, .2, .8); gr = st(w, .48, 1)*.38+sh*.45; z = t.carapiny(70, 12)
    c = np.ones((t.n, t.n, 3), F)*mix(.95, 1.05, t.shum(20, 1))[..., None]; c = mix(c, rgb(.6, .52, .43), np.clip(gr, 0, .8)[..., None]); c = c*(1-v[..., None]*.35-z[..., None]*.15)
    save(t, 'Panel', c, r*.22+v*.1+kor*.008+t.shum(40, 6, 2.6)*.18-sh*.05, np.clip(.4+gr*.5+(kor-.5)*.15, 0, 1), np.clip(sloi(t)-.05, 0, 1))
@tex(1024, 400, 11)
def Pyatna(t):          # общая карта: R крупные пятна, G лужи, B мелкая грязь
    n = lambda z: np.clip((np.argsort(np.argsort(z.ravel())).reshape(z.shape)/z.size), 0, 1).astype(F)
    png('T_Pyatna_M', np.stack([n(t.shum(160, 3, 2.3)), n(t.shum(130, 1.5, 2.3)), n(t.shum(60, 2, 2.1))], -1)); print('TEKSTURA Pyatna')
@tex(1024, 100, 12)
def Iney(t):            # иней на стекле: перья от краёв, порог задаёт материал
    z = np.zeros((1024, 1024), F); r = t.r
    def vetka(x, y, a, l, g):
        if l < 9 or g < .12: return
        m = int(l); s = np.arange(m); aa = a+np.cumsum(r.normal(0, .025, m)); xs = x+np.cumsum(np.cos(aa)); ys = y+np.cumsum(np.sin(aa)); v = g*(1-s/m*.6)
        for d in (0, 1): np.maximum.at(z, ((ys+d).astype(int) % 1024, xs.astype(int) % 1024), v*(1-.35*d))
        for i in range(4, m, r.integers(5, 8)):
            for sg in (1, -1): vetka(xs[i], ys[i], aa[i]+sg*1.05, (l-i)*.38, g*.7)
    for _ in range(34): vetka(r.uniform(0, 1024), r.uniform(0, 1024), r.uniform(0, 6.28), r.uniform(110, 260), 1)
    m = np.clip(z*.6+blur(z, 3)*.6+blur(z, 14)*.35, 0, 1); k = t.shum(20, .3, 1.5); png('T_Iney_M', np.stack([m, k, z], -1)); print('TEKSTURA Iney')
@tex(1024, 900, 13)
def Volny(t):           # море: рябь и пологая волна, только рельеф
    h = t.shum(260, 25, 2.6, 1.8)*42+t.shum(45, 6, 2.4, 1.5)*7; save(t, 'Volny', np.ones((t.n, t.n), F), h, t.shum(200, 10, 2)); os.remove(os.path.join(OUT, 'T_Volny_C.png')); os.remove(os.path.join(OUT, 'T_Volny_M.png'))
def yacheyki(t, k, seed):
    "Ячейки Вороного без швов: расстояние до ближайшей точки и до границы ячейки, в сантиметрах"
    r = np.random.default_rng(seed); g = t.s/k; ox = r.uniform(0, 1, (k, k)).astype(F); oy = r.uniform(0, 1, (k, k)).astype(F); cx = np.floor(t.u/g).astype(int); cy = np.floor(t.v/g).astype(int); a = np.full_like(t.u, 1e9); b = a.copy()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            x, y = cx+i, cy+j; d = np.hypot((x+ox[y % k, x % k])*g-t.u, (y+oy[y % k, x % k])*g-t.v); b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
    return a, b-a
@tex(2048, 300, 14)
def Beton(t):           # бетон: следы опалубки, поры, волосяные трещины, сколы, потёки сырости и высолы
    dosk = np.floor(t.v/25).astype(int) % 12; b = t.v % 25; b = np.minimum(b, 25-b); a = t.u % 150; a = np.minimum(a, 150-a); g = t.r.uniform(-1, 1, 12).astype(F)[dosk]
    vol = t.shum(3, .15, 1.1, 22); obl = t.shum(75, 1.5, 2); mel = t.shum(9, .2, 1.3); zerno = t.shum(.7, .12, .4)
    d1, _ = yacheyki(t, 46, 5); d2, _ = yacheyki(t, 120, 6); por = st(t.shum(30, 2, 1.6), .38, .62)
    pora = np.maximum(st(1-d1/(1.05*mel+.12), 0, .5)*st(por, .3, .9), st(1-d2/(.62*mel+.05), 0, .6)*st(por, .1, .8))
    iz = [t.shum(90, 1.2, 2.1), t.shum(55, .8, 1.9)]; tr = np.maximum(np.exp(-(np.abs(iz[0]-.5)/.0011)**2)*st(t.shum(60, 5, 2), .47, .56), np.exp(-(np.abs(iz[1]-.52)/.0009)**2)*st(t.shum(50, 5, 2), .56, .63)*.8)
    skol = st(t.shum(26, .5, 1.7), .8, .84); shov = np.exp(-(b/.28)**2)*(.4+.9*mel); styk = np.exp(-(a/.4)**2)
    anker = np.hypot(a-20, (t.v % 75)-37.5); dyrka = st(1-anker/1.7, 0, .25); obod = np.exp(-((anker-2.6)/.7)**2)
    potek = st(t.shum(7, .4, 1.3, .035), .56, .84)*st(t.shum(90, 5, 2), .42, .68); vysol = st(t.shum(8, .3, 1.3, .05), .66, .86)*st(t.shum(70, 5, 2), .55, .75); mokro = st(obl, .56, .8)
    c = np.ones((t.n, t.n, 3), F)*(mix(.62, 1.3, obl)*mix(.86, 1.12, mel)*mix(.93, 1.06, zerno)*mix(.93, 1.05, vol)*(1+g*.055))[..., None]
    c = c*mix(rgb(1.03, 1, .95), rgb(.95, .99, 1.04), t.shum(120, 8, 2.2)[..., None]); c = c*(1-potek[..., None]*rgb(.36, .4, .46)); c = c*(1-mokro[..., None]*.3)
    c = mix(c, rgb(1.32, 1.3, 1.24), (vysol*.5)[..., None]); c = mix(c, rgb(.98, .93, .84)*mix(.65, 1.25, zerno)[..., None], (skol*.7)[..., None])
    c = c*(1-pora[..., None]*.38)*(1-tr[..., None]*.68)*(1-shov[..., None]*.24)*(1-styk[..., None]*.38)*(1-dyrka[..., None]*.75)*(1-obod[..., None]*.15); c = mix(c, c*rgb(.92, .62, .42), (st(1-np.abs(a-20)/2.4, 0, 1)*st((t.v % 75)-37.5, 0, 3)*st(37-((t.v % 75)-37.5), 0, 34)*.55)[..., None])
    h = g*.035-pora*.09-tr*.12-skol*(.14+zerno*.1)+vol*.03+mel*.05+zerno*.014-shov*.07-styk*.16-dyrka*.6+obl*.3
    save(t, 'Beton', c, h, np.clip(.78+(zerno-.5)*.2-mokro*.24-potek*.12+skol*.12, 0, 1), np.clip(sloi(t)-.12, 0, 1))
@tex(2048, 400, 15)
def Obshivka(t):        # обшивка корпуса: листы внахлёст, сварка, вмятины между шпангоутами, ржавые потёки, соль
    a = t.u % 200; b = t.v % 100; da = np.minimum(a, 200-a); db = np.minimum(b, 100-b); d = np.minimum(da, db); val = np.exp(-(d/.75)**2)*(.55+.9*np.abs(np.sin((t.u+t.v)*2.4))*t.shum(1.4, .3, .6))
    reb = np.cos(t.u/50*2*np.pi)*.5+.5; vm = t.shum(48, 7, 2.6); kor = t.shum(1.6, .15, .8); m = sloi(t); gr = t.shum(90, .5, 1.6)
    och = st(t.shum(16, .2, 1.25)*.8+np.exp(-(d/3)**2)*.2, .7, .8); vniz = np.zeros_like(och); z = och.copy(); q = t.n/t.s
    for i in range(1, 80): z = np.roll(z, max(1, round(q*.9)), 0)*.965; vniz = np.maximum(vniz, z)
    vniz = blur(vniz, 1.6); pot = vniz*st(t.shum(3.2, .25, .9, .03), .25, .6); sol = st(t.shum(10, .3, 1.2, .05), .56, .82)*st(gr, .4, .7)
    c = np.ones((t.n, t.n, 3), F)*(mix(.84, 1.12, gr)*mix(.95, 1.05, kor))[..., None]; c = mix(c, rgb(.62, .31, .15), np.clip(pot*.85, 0, 1)[..., None]); c = mix(c, rgb(.36, .15, .07)*mix(.6, 1.5, kor)[..., None], (och*.88)[..., None]); c = mix(c, rgb(1.22, 1.22, 1.18), (sol*.3)[..., None]); c = c*(1-np.exp(-(d/2.4)**2)*.22)[..., None]
    save(t, 'Obshivka', c, val*.2+reb*.35+vm*1.1+kor*.012-och*.05*(1+kor), np.clip(.36+och*.45+pot*.25+sol*.2+(kor-.5)*.14, 0, 1), np.clip(m-.1, 0, 1))
@tex(1024, 500, 16)
def Pena(t):            # пена: R кружево, G мелкие пузыри, B рваные пятна
    q = T(1024, 500, 61); wx = t.shum(110, 14, 2.6)-.5; wy = q.shum(110, 14, 2.6)-.5; u0, v0 = t.u, t.v; t.u = (u0+wx*45) % 500; t.v = (v0+wy*45) % 500
    _, e1 = yacheyki(t, 17, 3); _, e2 = yacheyki(t, 38, 4); d3, _ = yacheyki(t, 95, 8); t.u, t.v = u0, v0; p = t.shum(90, 1, 1.7)
    k = np.clip(np.exp(-(e1/3.4)**1.3)*.95+np.exp(-(e2/1.7)**1.2)*.5, 0, 1); png('T_Pena_M', np.stack([np.clip(k*(.45+p), 0, 1), np.clip(1-d3/3.6, 0, 1)*.6+t.shum(2, .5, .8)*.4, np.clip((np.argsort(np.argsort(p.ravel())).reshape(p.shape)/p.size), 0, 1)], -1)); print('TEKSTURA Pena')
@tex(2048, 300, 17)
def Stal(t):            # переборки кают: листы стали 150x100 внахлёст, двойной ряд заклёпок по краям, прокат, вмятины, царапины. Без ржавчины (решение Димы)
    a = t.u % 150; b = t.v % 100; da = np.minimum(a, 150-a); db = np.minimum(b, 100-b); d = np.minimum(da, db); idx = (t.u//150).astype(int)+2*(t.v//100).astype(int); ton = t.po(idx, .9, 1.1)
    shov = np.exp(-(d/.45)**2); nakhl = np.exp(-a/5)*st(a, 0, .4)+np.exp(-b/5)*st(b, 0, .4)                            # тёмный стык и край верхнего листа
    sa, sb = 90/7, 140/11; ua, ub = ((b-5+sa/2) % sa)-sa/2, ((a-5+sb/2) % sb)-sb/2; r = np.minimum(np.hypot(da-5, ua), np.hypot(db-5, ub)); shl = np.sqrt(np.clip(1-(r/2.1)**2, 0, 1)); ten = np.exp(-((r-2.5)/.7)**2)      # шляпка и тень вокруг неё
    gr = t.shum(110, .6, 1.8); vm = t.shum(42, 6, 2.6); prokat = t.shum(.9, .05, .5, 50); kor = t.shum(1.1, .12, .8); z = np.clip(t.carapiny(300, 14)+t.carapiny(90, 45, vdol=.2), 0, 1); m = sloi(t)
    c = np.ones((t.n, t.n, 3), F)*(ton*mix(.9, 1.08, gr)*mix(.9, 1.1, prokat)*mix(.98, 1.02, kor))[..., None]; c = c*(1-(shov*.62+ten*.34)[..., None]); c = mix(c, c*1.45, np.clip(z*.5+shl*.55, 0, 1)[..., None])
    save(t, 'Stal', c, -shov*.5+nakhl*.3+shl*1.1+vm*1.0+kor*.005-z*.012, np.clip(.5+(kor-.5)*.12+(prokat-.5)*.2+(gr-.5)*.12-z*.1-shl*.1, 0, 1), np.clip(m-.06, 0, 1))
@tex(1024, 100, 18)
def Emal(t):            # эмаль и керамика: чистая, чуть волнистая, еле заметные разводы
    p = t.shum(.8, .2, .6); v = t.shum(40, 4, 2.4); g = t.shum(60, 1, 1.8); c = np.ones((t.n, t.n, 3), F)*mix(.985, 1.015, g)[..., None]
    save(t, 'Emal', c, p*.004+v*.05, np.clip(.3+(g-.5)*.12, 0, 1), np.clip(sloi(t)-.3, 0, 1))
for k, (fn, n, s, seed) in S.items():
    if not ONLY or k in ONLY: fn(T(n, s, seed))
print('GOTOVO')
