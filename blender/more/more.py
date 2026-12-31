# Море вокруг корабля и его шум. Запуск: blender -b --factory-startup -P blender/more/more.py
# Делает fbx/SM_More.fbx (частая сетка, волны считает материал M_More) и fbx/More.wav (шум моря, играет по кругу без щелчка).
import bpy, os, wave
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fbx'); os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
# Борт у воды: половина ширины корпуса (см) по длине корабля
BX = [-2760, -2700, -2640, -2580, -2520, -2460, -2400, -2340, -2280, -2160, -2100, 1320, 1500, 1620, 1740, 1860, 1980, 2100, 2220, 2340, 2460, 2580, 2700, 2740]; BY = [5, 60, 239, 326, 400, 451, 503, 531, 563, 595, 600, 600, 582, 557, 534, 495, 450, 384, 331, 267, 186, 95, 19, 3]   # снято с SM_Korpus_niz на высоте воды
def do_borta(x, y):
    "Сколько сантиметров до борта, внутри корпуса 0"
    px = np.array(BX+BX[::-1], float); py = np.array(BY+[-v for v in BY[::-1]], float); d = np.full(x.shape, 1e9)
    for i in range(len(px)):
        ax, ay, bx, by = px[i], py[i], px[(i+1) % len(px)], py[(i+1) % len(px)]; l = (bx-ax)**2+(by-ay)**2
        if l: k = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/l, 0, 1); d = np.minimum(d, np.hypot(x-ax-k*(bx-ax), y-ay-k*(by-ay)))
    vn = (x > BX[0]) & (x < BX[-1]) & (np.abs(y) < np.interp(x, BX, BY)); return np.where(vn, 0, d)
def os_(a, b, shag, dal):
    "Частые деления у корабля и редкие вдали"
    m = np.arange(a, b+1, shag, float); k = []; s = shag*1.3; p = b
    while p < dal: p += s; k.append(p); s *= 1.28
    return np.concatenate([-(np.array(k[::-1])-b)+a, m, k])
X = os_(-4990, 5210, 40, 22000); Y = os_(-3600, 3600, 40, 20000); x, y = np.meshgrid(X, Y); d = do_borta(x, y); W = len(X)
xm, ym = (x[:-1, :-1]+x[1:, 1:])/2, (y[:-1, :-1]+y[1:, 1:])/2; vnutri = (xm > -2010) & (xm < 1210) & (np.abs(ym) < 572)   # здесь нижний ярус, воды нет
j, i = np.nonzero(~vnutri); F = np.stack([j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i], 1)
me = bpy.data.meshes.new('More'); me.from_pydata(np.stack([x.ravel()/100, -y.ravel()/100, np.zeros(x.size)], 1).tolist(), [], F[:, ::-1].tolist())   # Unreal переворачивает Y
u = np.clip(d.ravel()/1000, 0, 1); dal = np.clip(np.maximum(np.maximum(-4600-x, x-4800)/6000, (np.abs(y)-3300)/6000), 0, 1).ravel(); lay = me.uv_layers.new(name='UV0'); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); lay.data.foreach_set('uv', np.stack([u[ix], 1-dal[ix]], 1).ravel())
for p in me.polygons: p.use_smooth = True
ob = bpy.data.objects.new('More', me); bpy.context.collection.objects.link(ob); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=f'{OUT}/SM_More.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, path_mode='STRIP'); print('MODEL More', len(me.vertices), len(F))

# Шум моря: 32 секунды стерео. Шум периодический, поэтому конец сходится с началом
import sys
if "--" in sys.argv and "setka" in sys.argv: sys.exit()      # только сетка, без звука
SR = 44100; T = 32; n = SR*T; t = np.arange(n)/SR; rng = np.random.default_rng(11)
def band(lo, hi, k=4):
    f = np.fft.rfftfreq(n, 1/SR); s = np.fft.rfft(rng.standard_normal(n))*1/(1+(lo/np.maximum(f, .5))**k)/(1+(f/hi)**k); s[0] = 0; x = np.fft.irfft(s, n); return x/x.std()
def ogib(k, seed, ostro):
    "Плавная огибающая из k накатов: быстро растёт, медленно спадает"
    r = np.random.default_rng(seed); z = np.zeros(n)
    for c in (np.arange(k)+r.uniform(-.3, .3, k))*T/k:
        d = (t-c+T/2) % T-T/2; z += r.uniform(.45, 1)*np.where(d < 0, np.exp(-(d/.9)**2), np.exp(-d/ostro))
    return z
L = []
for ch in range(2):
    nak = ogib(7, 5, 2.1)*.8+ogib(7, 20+ch, 1.8)*.35; plesk = ogib(17, 40+ch, .5)
    gul = band(32, 140)*(.5+.5*nak); voda = band(160, 900, 2)*(.22+.55*nak); pena = band(1400, 6500, 2)*(.04+.24*nak**1.3); hl = band(350, 2600, 2)*plesk*.3; veter = band(240, 520, 3)*(.16+.13*np.sin(2*np.pi*(3*t/T)+ch)+.07*np.sin(2*np.pi*7*t/T))
    L.append(.75*gul+.62*voda+pena+hl+.6*veter)
z = np.stack(L, 1); z = np.tanh(z/np.abs(z).max()*2.1)*.8
with wave.open(f'{OUT}/More.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((z*32767).astype('<i2').tobytes())
print('ZVUK', np.sqrt((z**2).mean()), abs(z[0]-z[-1]).max()); print('GOTOVO')
