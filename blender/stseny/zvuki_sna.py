# Звуки сцены сна (Г-7, #60): карандаш зачёркивает день (два штриха) и далёкий гудок корабля. Всё считается здесь, чужих записей нет.
# Запуск: python zvuki_sna.py ПАПКА. Нужен обычный Python без дополнений. Потом bp_son.py загружает эти WAV в Unreal
import sys, os, math, random, wave, array
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True); SR = 44100; rnd = random.Random(7)
def zapisat(imya, a, gromko):
    m = max(abs(x) for x in a) or 1; w = wave.open(os.path.join(OUT, imya+'.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(array.array('h', [int(x/m*gromko*32767) for x in a]).tobytes()); w.close()
def shtrikh(dl, f):
    "Один штрих: шорох грифеля по бумаге, шероховатость бумаги слышна как мелкая дрожь"
    n = int(dl*SR); r = []; lp = bp = 0.0; zerno = 1.0; k = 2*math.sin(math.pi*f/SR)
    for i in range(n):
        if i % 190 == 0: zerno = .55+.45*rnd.random()
        x = rnd.uniform(-1, 1); lp += k*bp; hp = x-lp-.9*bp; bp += k*hp     # фильтр пропускает середину вокруг f
        u = i/n; r.append((bp+.25*hp)*zerno*math.sin(math.pi*u**.7)**.8)
    return r
for i in (1, 2, 3):
    f = 2300+250*i; zapisat(f'S_Karandash_{i}', shtrikh(.13+.01*i, f)+[0.0]*int(.05*SR)+shtrikh(.12, f*1.12)+[0.0]*400, .5)
# Гудок: два низких тона вместе, медленно набирает силу, потом отдаётся над водой
n = int(6.5*SR); s = [0.0]*n; dl = 3.4
for f0, g in ((87.3, 1.0), (110.0, .8), (174.9, .35)):
    for h in range(1, 13):
        a = g/h**1.25*(1.25 if h in (2, 3) else 1); w = 2*math.pi*f0*h/SR; faza = rnd.random()*6
        for i in range(int(dl*SR)): s[i] += a*math.sin(w*i+faza+.05*h*math.sin(6.283*4.6*i/SR))
for i in range(int(dl*SR)):
    t = i/SR; s[i] = s[i]*min(1, t/.35)**1.5*min(1, (dl-t)/.55)+rnd.uniform(-.35, .35)*min(1, t/.2)*min(1, (dl-t)/.4)
for dt, g in ((.31, .32), (.53, .26), (.97, .2)):     # эхо
    d = int(dt*SR)
    for i in range(d, n): s[i] += g*s[i-d]
lp = 0.0
for i in range(n): lp += .085*(s[i]-lp); s[i] = lp*min(1, (n-i)/SR)     # издалека верхов не слышно
zapisat('S_Gudok', s, .8)
print('gotovo', OUT)
