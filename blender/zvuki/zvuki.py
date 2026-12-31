# Звуки шагов, выключателя, холодильника и фоновая музыка. Запуск: blender -b --factory-startup -P blender/zvuki/zvuki.py -- [shagi muzyka veshchi]
# Всё считается здесь, готовых записей из сети нет. Файлы ложатся в blender/zvuki/wav, оттуда их забирает unreal/zvuki.py
import numpy as np, os, sys, wave
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wav'); os.makedirs(OUT, exist_ok=True); SR = 44100
CHTO = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['shagi', 'veshchi', 'muzyka']
def pisat(n, z, pik):
    z = z/np.abs(z).max()*pik; k = 1 if z.ndim == 1 else z.shape[1]
    with wave.open(f'{OUT}/{n}.wav', 'wb') as w: w.setnchannels(k); w.setsampwidth(2); w.setframerate(SR); w.writeframes((z*32767).astype('<i2').tobytes())
    print('ZVUK', n, round(len(z)/SR, 2), 'gromkost', round(float(np.sqrt((z**2).mean())), 3))
def polosa(x, lo, hi, k=3):
    f = np.fft.rfftfreq(len(x), 1/SR); s = np.fft.rfft(x)/(1+(lo/np.maximum(f, .5))**(2*k))/(1+(f/hi)**(2*k)); s[0] = 0; y = np.fft.irfft(s, len(x)); return y/(y.std()+1e-9)
# пол: глухой удар (Гц, громкость), звон (частоты, затухание с, громкость), скрип подошвы (полоса Гц, длина с, громкость)
POL = dict(Beton=((72, 1.), ((190, 310), .03, .15), ((900, 4200), .045, .26)), Plitka=((95, .7), ((620, 1130, 1870), .022, .3), ((1800, 6500), .018, .34)), Linoleum=((82, 1.), ((150, 240), .035, .2), ((350, 1500), .05, .15)),
           Metall=((88, .8), ((212, 347, 561, 903, 1420), .13, .42), ((1500, 5200), .02, .22)), Paluba=((78, 1.), ((124, 218, 366), .055, .5), ((600, 3000), .06, .2)))
def shagi():
    for m, (n, (nizy, zvon, skrip)) in enumerate(POL.items()):
        for v in range(4):
            r = np.random.default_rng(100*m+v); N = int(.5*SR); z = np.zeros(N); t = np.arange(N)/SR
            for t0, sila in ((.004, 1.), (.004+r.uniform(.075, .11), r.uniform(.38, .55))):                    # пятка, потом носок
                q = np.maximum(t-t0, 0); on = (t >= t0)*np.minimum(q/.0015, 1); f = nizy[0]*r.uniform(.92, 1.08)*(1 if sila == 1 else 1.25)
                z += sila*nizy[1]*on*np.sin(2*np.pi*(f*q+18*.02*(1-np.exp(-q/.02))))*np.exp(-q/.035)
                for h in zvon[0]: z += sila*zvon[2]*on*np.sin(2*np.pi*h*r.uniform(.97, 1.03)*q+r.uniform(0, 6))*np.exp(-q/(zvon[1]*r.uniform(.8, 1.2)*(zvon[0][0]/h)**.4))/len(zvon[0])**.5
                z += sila*skrip[2]*on*polosa(r.standard_normal(N), *skrip[0])*np.exp(-q/skrip[1])
            if n == 'Paluba': z += .1*polosa(r.standard_normal(N), 1500, 7000)*np.exp(-((t-.1)/.05)**2)*(.5+.5*np.sin(2*np.pi*r.uniform(18, 30)*t))      # мокрые доски
            pisat(f'Shag_{n}_{v+1}', z*np.minimum((N-np.arange(N))/(.05*SR), 1), .7)
def veshchi():
    r = np.random.default_rng(7); N = int(.18*SR); t = np.arange(N)/SR; z = np.zeros(N)
    for t0, a in ((.003, .5), (.028, 1.)): q = np.maximum(t-t0, 0); z += a*(t >= t0)*(polosa(r.standard_normal(N), 1200, 6000)*np.exp(-q/.004)*.5+np.sin(2*np.pi*1850*q)*np.exp(-q/.007)+.7*np.sin(2*np.pi*420*q)*np.exp(-q/.014))
    pisat('Shchelchok', z, .6)
    N = int(.8*SR); t = np.arange(N)/SR; z = polosa(r.standard_normal(N), 300, 2400)*np.exp(-((t-.05)/.03)**2)+.8*np.sin(2*np.pi*70*t)*np.exp(-t/.06)+.22*polosa(r.standard_normal(N), 200, 1600)*np.exp(-((t-.35)/.2)**2)
    pisat('Kholodilnik_otkryt', z*np.minimum((N-np.arange(N))/(.1*SR), 1), .5)
    N = int(.6*SR); t = np.arange(N)/SR; q = np.maximum(t-.03, 0); z = (t >= .03)*(np.sin(2*np.pi*64*q)*np.exp(-q/.07)+.4*polosa(r.standard_normal(N), 150, 1400)*np.exp(-q/.03)+.15*np.sin(2*np.pi*980*q)*np.exp(-q/.12))
    pisat('Kholodilnik_zakryt', z*np.minimum((N-np.arange(N))/(.1*SR), 1), .5)
# музыка: ре минор, медленно, мягкое пианино, тёплый фон и низкая струна. 16 аккордов по 7 секунд, конец сходится с началом
TAKT = 7.; AKK = [('D2', 'A3 D4 F4 E4'), ('D2', 'A3 D4 F4 C5'), ('A#1', 'F3 A#3 D4 A4'), ('F2', 'A3 C4 F4 G4'), ('G2', 'A#3 D4 G4 A4'), ('D2', 'A3 D4 F4 E5'), ('A#1', 'D4 F4 A4 A#3'), ('A1', 'G3 D4 E4 A4'),
                  ('D2', 'F3 A3 D4 E4'), ('C2', 'G3 C4 E4 D4'), ('A#1', 'F3 D4 F4 C5'), ('F2', 'C4 F4 A4 G4'), ('G2', 'D4 F4 A#4 A4'), ('D2', 'A3 D4 E4 F4'), ('E2', 'G3 A#3 D4 A4'), ('A1', 'A3 C#4 E4 G4')]
MEL = [(1, 0, 'A4', 3), (1, 3.5, 'F4', 2), (2, 1, 'D5', 3), (2, 4.4, 'C5', 2), (3, 0, 'A4', 4), (4, 1, 'A#4', 2), (4, 3.5, 'A4', 3), (5, 1.7, 'F4', 4), (7, 0, 'E4', 3), (7, 3.5, 'C#5', 3), (8, 0, 'D5', 4), (9, 1, 'E5', 2.6), (9, 3.5, 'D5', 3), (10, 0, 'F5', 3), (10, 3.5, 'D5', 3), (11, .9, 'C5', 4), (12, 0, 'D5', 2), (12, 2.6, 'A#4', 3), (13, .9, 'A4', 5), (15, 1.7, 'E4', 4)]
NOTY = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def gz(n): o = int(n[-1]); return 440*2**((NOTY[n[0]]+('#' in n)+12*(o+1)-69)/12)
def muzyka():
    N = int(TAKT*len(AKK)*SR); L = np.zeros((N, 2)); r = np.random.default_rng(3)
    def polozhit(z, t0, pan): i = (int(t0*SR)+np.arange(len(z))) % N; L[i, 0] += z*np.cos((pan+1)*np.pi/4); L[i, 1] += z*np.sin((pan+1)*np.pi/4)
    def pianino(f, dl, a):
        n = int((dl+4)*SR); t = np.arange(n)/SR; z = np.zeros(n)
        for k in range(1, 9):
            fk = f*k*np.sqrt(1+.0004*k*k)
            if fk < 5000: z += (np.sin(2*np.pi*fk*t)+np.sin(2*np.pi*fk*1.0007*t+1))*np.exp(-t*(.55+.33*k)*(f/260)**.5)*k**-1.7*np.exp(-fk/2200)
        z += .05*polosa(r.standard_normal(n), 120, 900)*np.exp(-t/.02); return a*z*np.minimum(t/.012, 1)*np.clip((dl+4-t)/2, 0, 1)
    def smychok(f, dl, a, det, sr):                                           # мягкий фон: медленно появляется и уходит
        n = int((dl+5)*SR); t = np.arange(n)/SR; z = np.zeros(n); f0 = 2*np.pi*np.cumsum(f*(1+.0025*np.sin(2*np.pi*4.6*t+r.uniform(0, 6))*np.clip(t-1.5, 0, 1)))/SR
        for d in det:
            for k in range(1, 8): z += np.sin(f0*k*(1+d)+r.uniform(0, 6))/k**1.5*np.exp(-f*k/sr)
        return a*z*np.sin(np.pi/2*np.clip(t/3, 0, 1))**2*np.sin(np.pi/2*np.clip((dl+5-t)/4.5, 0, 1))**2
    for i, (bas, ak) in enumerate(AKK):
        t0 = i*TAKT; no = ak.split(); polozhit(smychok(gz(bas), TAKT, .16, (0, .0011), 420), t0, -.1); polozhit(smychok(gz(bas)*2, TAKT, .05, (-.001, .0013), 700), t0, .15)
        for k, x in enumerate(no): polozhit(smychok(gz(x), TAKT, .034, (-.0021, 0, .0019), 900), t0+.25*k, -.6+.4*k)
        for k, j in enumerate((0, 1, 2, 3) if i % 4 != 3 else (0, 2)): polozhit(pianino(gz(no[j]), 4, .1*r.uniform(.75, 1)), t0+k*.875+r.uniform(-.02, .02), -.3+.2*k)
        polozhit(pianino(gz(bas)*2, 5, .13), t0, -.35)
    for b, t0, x, dl in MEL: polozhit(pianino(gz(x), dl, .2*r.uniform(.85, 1)), b*TAKT+t0*TAKT/7+r.uniform(-.02, .02), .2)
    n = int(4.5*SR); t = np.arange(n)/SR                                      # зал: длинное тёмное эхо, по кругу
    for c in range(2):
        h = np.zeros(N); h[:n] = polosa(r.standard_normal(n), 180, 2600, 1)*np.exp(-t/1.1)*np.minimum(t/.03, 1); h /= np.sqrt((h**2).sum()); L[:, c] += .55*np.fft.irfft(np.fft.rfft(L[:, c])*np.fft.rfft(h), N)
    pisat('Muzyka_korabl', np.tanh(L/np.abs(L).max()*1.3), .8); print('stykuetsya', np.abs(L[0]-L[-1]).max()/np.abs(L).max())
for k in CHTO: globals()[k]()
print('GOTOVO')
