# Волна для выхода на палубу. Запуск: blender -b --factory-startup -P blender/volna/volna.py
# Делает fbx/SM_Volna.fbx (сетка воды), fbx/SM_Bryzgi.fbx (капли) и звуки из шума: fbx/Volna_podkhod.wav (волна подходит) и fbx/Volna.wav (удар).
# Форму волны и полёт капель считают материалы M_Volna и M_Bryzgi в Unreal, здесь только заготовки.
import bpy, os, random, wave
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fbx'); os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

def save(name, verts, faces, uvs):
    "verts в сантиметрах, uvs: список карт, в каждой пара чисел на вершину"
    me = bpy.data.meshes.new(name); me.from_pydata([(x/100, y/100, z/100) for x, y, z in verts], [], faces)
    for k, uv in enumerate(uvs):
        lay = me.uv_layers.new(name=f'UV{k}')
        for l in me.loops: u, v = uv[l.vertex_index]; lay.data[l.index].uv = (u, 1-v)   # Unreal переворачивает V
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/SM_{name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, path_mode='STRIP')
    print('MODEL', name, len(verts), len(faces))

# Вода: сетка, где U идёт вдоль борта, а V от подошвы волны до кончика гребня
NU, NV = 160, 120
verts = [(0, (i/NU-.5)*100, j/NV*100) for j in range(NV+1) for i in range(NU+1)]
uv = [(i/NU, j/NV) for j in range(NV+1) for i in range(NU+1)]
W = NU+1
faces = [(j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i) for j in range(NV) for i in range(NU)]
save('Volna', verts, faces, [uv])

# Капли: все лежат в нуле, у каждой четыре случайных числа в двух картах UV
random.seed(7); verts, faces, u0, u1 = [], [], [], []
for _ in range(900):
    b = len(verts); a, c = (random.random(), random.random()), (random.random(), random.random())
    verts += [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    faces += [(b+p, b+q, b+r) for p, q, r in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    u0 += [a]*6; u1 += [c]*6
save('Bryzgi', verts, faces, [u0, u1])

# Звук удара: он в самом начале записи, потом шипит стекающая вода
SR = 44100; T = 7.5; n = int(SR*T); t = np.arange(n)/SR; rng = np.random.default_rng(3)
def band(lo, hi):
    f = np.fft.rfftfreq(n, 1/SR); s = np.fft.rfft(rng.standard_normal(n))
    s *= 1/(1+(lo/np.maximum(f, 1))**4) * 1/(1+(f/hi)**4); x = np.fft.irfft(s, n); return x/np.abs(x).max()
UDAR = 0
after = np.maximum(t-UDAR, 0); hit = (t >= UDAR)*(1-np.exp(-after*90))
crash = band(90, 1800)*hit*np.exp(-after*3.2)
fizz = band(1800, 8000)*hit*(np.exp(-after*1.5)+.32*np.exp(-after*.45))*(.75+.25*np.sin(2*np.pi*(3*t+.4*np.sin(5*t))))
stok = band(300, 2400)*hit*np.clip(after/1.2, 0, 1)*np.exp(-after*.5)   # вода стекает по борту
thump = np.sin(2*np.pi*(62*after-9*after**2))*hit*np.exp(-after*9)
x = 1.0*crash+.38*fizz+.5*thump+.3*stok
x *= np.clip((T-t)/2, 0, 1); x = np.tanh(1.3*x/np.abs(x).max())*.85
def zapisat(name, x):
    with wave.open(f'{OUT}/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
zapisat('Volna', x)

# Звук приближения: гул и шум воды растут PODKHOD секунд, в момент удара самые громкие и быстро стихают
PODKHOD = 2.4   # столько же стоит в BP_Volna, функция Kadr
k = np.clip(t/PODKHOD, 0, 1); stikh = np.where(t < PODKHOD, 1, np.exp(-(t-PODKHOD)*14))
gul = band(45, 260)*k**1.5; voda = band(250, 1500)*k**2.6; pena = band(1500, 6000)*k**4.5
y = (.9*gul+.75*voda+.4*pena)*(.85+.15*np.sin(2*np.pi*1.3*t))*np.clip(t/.15, 0, 1)*stikh
y = np.tanh(1.2*y/np.abs(y).max())*.8; zapisat('Volna_podkhod', y[:int(SR*(PODKHOD+.35))])
print('GOTOVO')
