# Крики чаек, всё из формул, без чужих записей. Запуск: python blender/chayki/krik.py [ПАПКА]
# Krik: серия из четырёх криков, раскрытый клюв в A_Chayka_Krichit совпадает с ними. Odin_1, Odin_2: одиночные крики в полёте.
# Ispug: частое «кек-кек-кек» при взлёте от волны. Laskovo: тихое ворчание, пока чайку гладят.
import os, sys, wave
import numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fbx'); os.makedirs(OUT, exist_ok=True)
SR = 44100; rng = np.random.default_rng(11)

def shum(n, lo, hi):
    f = np.fft.rfftfreq(n, 1/SR); s = np.fft.rfft(rng.standard_normal(n)); s *= (f > lo)*(f < hi); x = np.fft.irfft(s, n); return x/(x.std()+1e-9)

def krik(T, vysota, hrip=.25, otkryt=1., ataka=.018, spad=.10):
    "vysota: точки (доля времени, герцы). otkryt: насколько раскрыт клюв, от него зависит яркость"
    n = int(T*SR); k = np.arange(n)/n; t = np.arange(n)/SR
    f0 = np.interp(k, *zip(*vysota)); f0 = np.convolve(np.pad(f0, 400, 'edge'), np.hanning(801)/np.hanning(801).sum(), 'valid')[:n]
    f0 = f0*(1+.006*shum(n, 5, 45)+.012*np.sin(2*np.pi*31*t)*hrip); faza = 2*np.pi*np.cumsum(f0)/SR
    rot = np.sin(np.pi*np.clip(k*1.15, 0, 1))**.6*otkryt               # клюв открывается и закрывается
    F = [(1150+650*rot, 420, 1.), (2300+900*rot, 620, .85), (4300+500*rot, 900, .33*(.4+.6*rot))]
    x = np.zeros(n)
    for h in range(1, 15):
        fh = f0*h; a = sum(g*np.exp(-((fh-c)/w)**2) for c, w, g in F)+.05/h; a = a*(fh < 12000)
        x += a*np.sin(faza*h+rng.uniform(0, 6.28))*(1+.10*shum(n, 20, 90))
        x += hrip*.5*a*np.sin(faza*(h-.5)+rng.uniform(0, 6.28))*np.clip((k-.35)/.3, 0, 1)   # хрипотца к концу крика
    x += .10*(1+hrip)*shum(n, 1500, 6500)*rot
    return x*np.clip(t/ataka, 0, 1)**.7*np.clip((T-t)/spad, 0, 1)**1.4

def sobrat(T, kuski, gromko=.8):
    x = np.zeros(int(T*SR))
    for t0, g, y in kuski: i = int(t0*SR); y = y[:len(x)-i]; x[i:i+len(y)] += g*y/np.abs(y).max()
    # лёгкий отзвук от воды и надстройки
    s = x.copy()
    for d, g in ((.031, .13), (.057, .09), (.093, .06)): j = int(d*SR); s[j:] += g*x[:-j]
    n = int(.05*SR); s[-n:] *= np.linspace(1, 0, n); s = np.tanh(1.2*s/np.abs(s).max()); return s/np.abs(s).max()*gromko

def zapisat(imya, x):
    with wave.open(os.path.join(OUT, f'S_Chayka_{imya}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
    print('ZVUK', imya, round(len(x)/SR, 2), 's')

KYAU = lambda m: [(0, 720*m), (.16, 1130*m), (.45, 1080*m), (.8, 860*m), (1, 690*m)]
zapisat('Krik', sobrat(2.0, [(.27, .75, krik(.33, KYAU(.94), .2)), (.655, 1, krik(.33, KYAU(1.04), .3)), (1.04, .95, krik(.32, KYAU(1.0), .3)), (1.425, .7, krik(.30, KYAU(.92), .35))]))
zapisat('Odin_1', sobrat(.85, [(0, 1, krik(.62, [(0, 700), (.14, 1090), (.4, 1120), (.75, 900), (1, 640)], .25, spad=.2))]))
zapisat('Odin_2', sobrat(1.05, [(0, .9, krik(.36, KYAU(1.08), .15)), (.42, 1, krik(.46, KYAU(.98), .35, spad=.18))]))
zapisat('Ispug', sobrat(1.1, [(i*.155+.01*(i % 2), 1-.09*i, krik(.105, [(0, 900), (.3, 1330-25*i), (1, 960)], .45, ataka=.006, spad=.04)) for i in range(6)]))
zapisat('Laskovo', sobrat(1.5, [(i*.27, .8+.2*(i % 2), krik(.19, [(0, 430), (.4, 560), (1, 420)], .3, .25, ataka=.04, spad=.09)) for i in range(5)], .35))
