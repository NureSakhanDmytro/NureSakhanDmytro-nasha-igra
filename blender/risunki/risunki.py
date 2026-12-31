# Рисунки и надписи в каютах: флаг Украины и фразы краской и фломастером по металлу. Запуск: blender -b --factory-startup -P blender/risunki/risunki.py
# Буквы рисует Блендер рукописным шрифтом Windows (Segoe Print, Segoe Script, Comic Sans), потёки и мазки считает numpy. Картинки ложатся в blender/risunki/png
import bpy, os, numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'png'); os.makedirs(OUT, exist_ok=True); W, H = 1024, 512; F = 'C:/Windows/Fonts/'; rng = np.random.default_rng(5)
SIN, ZHOL, BEL, CHER, KRAS = (.0, .22, .75), (1, .72, .02), (.95, .95, .9), (.03, .03, .04), (.5, .04, .03)
def shum(k, vyt=1):
    y = np.fft.fftfreq(H)[:, None]*vyt; x = np.fft.rfftfreq(W)[None]; f = np.hypot(x, y); s = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((H, W)))/(1+(f*k)**2)**1.3, (H, W)); s = np.argsort(np.argsort(s.ravel())).reshape(H, W)/(W*H); return s
def st(x, a, b): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def zapis(n, rgb, a):
    a = np.clip(a, 0, 1); i = bpy.data.images.new(n, W, H, alpha=True); p = np.dstack([np.clip(rgb, 0, 1)**(1/2.2), a]).astype(np.float32); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(p.ravel()); i.filepath_raw = f'{OUT}/T_Risunok_{n}.png'; i.file_format = 'PNG'; i.save(); print('RISUNOK', n, round(float(a.mean()), 3))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = True; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'MATERIAL'; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 10; cam.location = (0, 0, 5); sc.collection.objects.link(cam); sc.camera = cam
def bukvy(tekst, shrift, naklon=0, shir=9.2, vys=4.3, y=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = tekst; c.font = bpy.data.fonts.load(F+shrift); c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_line = .85; c.offset = .018; o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); bpy.context.view_layer.update()
    k = min(shir/o.dimensions.x, vys/o.dimensions.y); o.scale = (k, k, 1); o.rotation_euler[2] = np.radians(naklon); bpy.context.view_layer.update()
    b = np.array([o.matrix_world @ __import__('mathutils').Vector(v) for v in o.bound_box]); o.location.x -= (b[:, 0].max()+b[:, 0].min())/2; o.location.y += y-(b[:, 1].max()+b[:, 1].min())/2
    sc.render.filepath = f'{OUT}/_t.png'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f'{OUT}/_t.png'); p = np.empty(W*H*4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); bpy.data.objects.remove(o); os.remove(f'{OUT}/_t.png'); return p.reshape(H, W, 4)[..., 3]
def razmyt(a, k):
    for ax in (0, 1): a = sum(np.roll(a, d, ax) for d in range(-k, k+1))/(2*k+1)
    return a
def kist(a, sukho=.35):                      # кисть: рваный край, сухие места
    r = shum(9)*.5+shum(40)*.5; return st(razmyt(a, 2)+(shum(7)-.5)*.35, .38, .62)*(1-sukho*st(r, .6, .85))
def poteki(a, k=9, dl=90):                   # краска стекла вниз тонкими струйками
    z = np.zeros_like(a); q = np.argwhere((a > .8) & (np.roll(a, 3, 0) < .2))
    if len(q):
        for y, x in q[rng.choice(len(q), min(k, len(q)), False)]:
            l = int(rng.uniform(.3, 1)*dl); s = rng.uniform(1.4, 2.6)
            for d in range(l):
                if y-d < 2: break
                w = s*(1-.5*d/l)+(1.2 if d > l-6 else 0); x0, x1 = int(max(0, x-w)), int(min(W, x+w+1)); z[y-d, x0:x1] = 1
    return np.maximum(a, razmyt(z, 1))
yy, xx = np.mgrid[0:H, 0:W].astype(float)
def flag(x0, x1, y0, y1, marker=False):
    vol = (shum(260)-.5)*26; kr = lambda d: st(d+(shum(26)-.5)*22, -3, 4); a = kr(xx-x0)*kr(x1-xx)*kr(yy-y0+vol)*kr(y1-yy-vol); niz = yy < (y0+y1)/2+vol*.5+(shum(60)-.5)*9
    if marker: u = (yy+xx*.32+(shum(120)-.5)*14) % 13; sh = st(np.minimum(u, 13-u), .6, 2.4); a = a*np.clip(sh*.95+.12+st(shum(30), .75, .9)*.3, 0, 1)
    else: a = a*(1-.55*st(shum(5, 14)*.6+shum(60)*.4, .62, .85))
    c = np.where(niz[..., None], ZHOL, SIN)*(.82+.36*shum(4, 16))[..., None]; return c, a
def slozhit(c0, a0, col, a): k = np.where(a0 > .05, a, 1)*(a > .02); return c0*(1-k[..., None])+np.array(col)*k[..., None], np.maximum(a0, a)
c, a = flag(170, 854, 50, 462); a = np.maximum(a, poteki((a > .5)*1., 14, 46)*(yy < 90)); zapis('Flag_kraska', np.where((yy < 60)[..., None], ZHOL, c), a)
c, a = flag(250, 790, 190, 480, True); t = bukvy('Україна', 'segoeprb.ttf', 3, 6.4, 1.7, -1.55); c, a = slozhit(c, a, BEL, st(t, .3, .7)*.95); zapis('Flag_flomaster', c, a)
for n, tekst, sh, ug, col, kr in (('Slava', 'Слава\nУкраїні!', 'segoeprb.ttf', 3, ZHOL, 1), ('Vdoma', 'Ще трохи,\nі вдома', 'segoeprb.ttf', -3, BEL, 0), ('Mamo', 'Мамо,\nя повернусь', 'segoescb.ttf', 4, BEL, 0), ('Razom', 'Тримаємось\nразом', 'comicbd.ttf', 2, BEL, 1), ('Vesna', 'Зима довга,\nа весна буде', 'segoeprb.ttf', -2, BEL, 1), ('Nadiya', 'Надія є\nзавжди', 'segoeprb.ttf', 3, ZHOL, 1), ('Dim', 'Вдома\nнас чекають', 'segoeprb.ttf', -2, BEL, 0)):
    t = bukvy(tekst, sh, ug); t = poteki(kist(t), 7, 60) if kr else st(t+(shum(5)-.5)*.3, .35, .7)*(1-.3*st(shum(30), .6, .9)); zapis(n, np.ones((H, W, 3))*np.array(col)*(.85+.3*shum(20))[..., None], t)
# дни похода: чёрточки по пять и тризуб под ними не нужен, только счёт
a = np.zeros((H, W))
for g in range(9):
    gx, gy = 90+(g % 5)*180, 330 if g < 5 else 110
    for k in range(5 if g < 8 else 3):
        (x0, y0, x1, y1) = (gx+k*24, gy-60, gx+k*24+rng.uniform(-6, 6), gy+60) if k < 4 else (gx-18, gy-34, gx+92, gy+38); d = np.hypot(x1-x0, y1-y0); p = np.clip(((xx-x0)*(x1-x0)+(yy-y0)*(y1-y0))/d**2, 0, 1); a = np.maximum(a, st(4.4-np.hypot(xx-x0-p*(x1-x0), yy-y0-p*(y1-y0)), 0, 1.6))
zapis('Dni', np.ones((H, W, 3))*np.array(BEL), a*(1-.35*st(shum(16), .55, .9)))
# флаги городов: рисунок рендерит Блендер, края дрожат, краска местами сухая или заштрихована фломастером
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from flagi_gorodov import FLAGI, Risovalka
def gorod(n, imya, f, marker):
    g = Risovalka(sc); f(g); bpy.context.view_layer.update(); sc.render.filepath = f'{OUT}/_t.png'; bpy.ops.render.render(write_still=True); g.ubrat(); i = bpy.data.images.load(f'{OUT}/_t.png'); p = np.empty(W*H*4, np.float32); i.pixels.foreach_get(p); bpy.data.images.remove(i); os.remove(f'{OUT}/_t.png'); p = p.reshape(H, W, 4)
    dx, dy = (shum(60)-.5)*9+(shum(12)-.5)*1.5, (shum(60)-.5)*9+(shum(12)-.5)*1.5; p = p[np.clip(yy+dy, 0, H-1).astype(int), np.clip(xx+dx, 0, W-1).astype(int)]; c, a = p[..., :3]**2.2, p[..., 3]
    if marker: u = (yy+xx*.32+(shum(120)-.5)*14) % 13; a = a*np.clip(st(np.minimum(u, 13-u), .4, 2)*.6+.55, 0, 1)
    else: a = a*(1-.5*st(shum(5, 14)*.6+shum(60)*.4, .7, .9))
    c = c*(.85+.3*shum(4, 16))[..., None]; t = bukvy(imya, 'segoeprb.ttf', 2, 5.4, 1.15, -1.83); c, a = slozhit(c, a, BEL, st(t, .3, .7)*.95); zapis(n, c, a)
for q in FLAGI: gorod(*q)
print('GOTOVO')
