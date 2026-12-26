# Третий учёный: мужчина, 27 лет, высокий и крепкий, тёмная кожа, чёрные кудри, малиновый жилет, прибор для пыли
import sys; exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/chelovek.py',encoding='utf8').read())
D=Def().fn(figura(.35,.0,.15)).scale((0,-.05,1.48),(.12,.12,.05),(1.02,1,1)).scale((0,-.158,1.529),(.024,.03,.014),(1.38,.92,.95)).bump((0,-.15,1.560),(.010,.03,.012),(0,.004,0)).bump((0,-.150,1.497),(.022,.02,.010),(0,-.006,0)).bump((.055,-.10,1.548),(.020,.03,.014),(.004,-.005,.001)).bump((0,-.145,1.452),(.02,.03,.015),(0,-.003,0)).bump((.036,-.128,1.583),(.018,.02,.0045),(0,-.001,-.0028))
telo('male',D,'#8a5a41',.015,.99,guby='#7a4239',shcheki=.14,glaza='#3b2a1e')
H=[mat('Volosy','#1d1918',.6),mat('Volosy_svetlee','#2c2523',.6)]
volosy('volosy',golova(-.116,1.650,True,1.506),7000,makushka(.35),lambda p:.040 if p.z>1.61 else .018,H,1.1,6,.0015,.35,0,.0042,.0012); brovi(H,.0048,480)
volosy('boroda',lambda c,n:c.y<-.10 and abs(c.x)<.020 and 1.440<c.z<1.482,520,(0,-.3,-1),.006,H,.4,3,.0008,.25,seed=6)
RB=mat('Rubashka','#8f9ba1',.9,noise=.1,bump=.25,scale=550); BR=mat('Bryuki','#4b5048',.9,noise=.14,bump=.25,scale=500); ZH=mat('Zhilet','#b03a68',.75,noise=.08,bump=.2,scale=500); CH=mat('Chyornoe','#24282b',.5); EK=mat('Ekran','#a9d8e6',.3); RE=mat('Remen','#2b2624',.6,bump=.2)
b=bryuki(BR,.018); s=verkh('rubashka',RB,body,.97,.88); manzhety('rubashka_manzhet',RB,.95); vorot('rubashka_vorot',RB)
z_=zhilet('zhilet',ZH,body,.88,.032); post(z_,lambda P:.016*np.abs(np.sin(P[:,2]*math.pi/.085))**.55,6); vorot('zhilet_vorot',ZH,(-.020,.0,.022,.040,.043,.036),(.034,.036,.032,.027,.020,.014)); b2=bvh(T,b,s,z_); V=[]
for j in range(26): z=.885+.50*j/25; q=b2.ray_cast(Vector((0,-.7,z)),Vector((0,1,0)),.9); y=q[0].y-.006; V+=[(-.009,y+.003,z),(0,y,z),(.009,y+.003,z)]
for _ in range(3):
    for i in range(3,len(V)-3): V[i]=(V[i][0],(V[i-3][1]+2*V[i][1]+V[i+3][1])/4,V[i][2])
obj(WHO+'_zhilet_molniya',V,[f for j in range(25) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))],CH,sub=1,solid=.003)
a=math.radians(64); q=rad(b2,a,.90)+.034; cx,cy=math.sin(a)*q,-.02-math.cos(a)*q; at=lambda u,v:(cx+math.cos(a)*u+math.sin(a)*v,cy+math.sin(a)*u-math.cos(a)*v)      # dust meter on the belt
box('instrument_pribor',(cx,cy,.880),(.070,.038,.125),CH,(0,0,a),.006); box('instrument_ekran',(*at(0,.0195),.905),(.050,.003,.036),EK,(0,0,a),.0008); tube(WHO+'_instrument_trubka',[(*at(-.018,0),.940),(*at(-.018,0),.985),(*at(-.018,.006),1.000)],.009,CH,10,[1,1,1.5],sub=1)
teplaya(.014,'#b03a68'); botinki('#3b2f28'); gotovo(('zhilet','rubashka_vorot','rubashka_manzhet','instrument'))
