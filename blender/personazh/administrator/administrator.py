# Системный администратор: мужчина, 30 лет, худой, лохматый, в очках, зелёное худи, рация
import sys; exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/chelovek.py',encoding='utf8').read())
D=Def().fn(figura(-.25,-.12,-.7)).scale((0,-.05,1.48),(.12,.12,.06),(.90,1.0,1.0)).scale((0,-.05,1.56),(.12,.14,.05),(.95,1,1)).bump((0,-.15,1.449),(.018,.03,.016),(0,-.003,-.007)).bump((.050,-.105,1.512),(.022,.03,.022),(-.004,.004,0)).scale((0,-.158,1.531),(.02,.03,.02),(.80,1.10,1.05)).bump((0,-.160,1.545),(.008,.03,.016),(0,-.005,0)).bump((.055,-.10,1.545),(.018,.03,.012),(.002,-.003,0)).bump((.036,-.128,1.583),(.018,.02,.0045),(0,-.001,-.0030))
telo('male',D,'#d0a48c',-.010,1.0,guby='#a4635a',shcheki=.28,glaza='#6d7a4e',tint_=[((.036,-.125,1.560),(.017,.03,.008),'#8a6470',.40)])
H=[mat('Volosy','#6b4e33',.55),mat('Volosy_svetlee','#87664a',.55)]
volosy('volosy',golova(-.120,1.648,True,1.492),7600,lambda p:(p.x*9+(.9 if p.z>1.60 else 0),(p.y+.02)*8-(.5 if p.y<-.05 else 0),min(.1,(p.z-1.69)*9)+.2),lambda p:.046 if p.z>1.60 else .034,H,.62,5,.0015,.30,.0012,.0016); brovi(H,.0040,380)
OG=mat('Oprava','#23282c',.35); ochki(OG,.0215,1.18,1.572,.0021)
HU=mat('Khudi','#4f9a4b',.92,noise=.14,bump=.35,scale=420); SH=mat('Shnurok','#d8dad4',.8); BR=mat('Dzhinsy','#34475a',.9,noise=.2,bump=.3,scale=500); FT=mat('Futbolka','#d3d5d0',.9,noise=.06,bump=.2); CH=mat('Chyornoe','#24282b',.5); EK=mat('Ekran','#9fd6c0',.3)
b=bryuki(BR,.013); s=verkh('khudi',HU,body,.96,.85,.020,1.1); manzhety('khudi_manzhet',HU,.95,None,.024,(.018,.024,.026,.022,.010)); vorot('futbolka_vorot',FT,(-.012,.004,.014,.018,.014),(.012,.010,.008,.007,.004)); kapyushon(HU)
b2=bvh(T,b,s); karman('khudi_karman',b2,HU,0,.985,.215,.125,.012)
for s_ in(1,-1): x=s_*.030; y=lambda z:b2.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0].y-.006; tube(WHO+'_khudi_shnurok',[(x*1.5,y(1.375),1.375),(x*1.1,y(1.33),1.33),(x,y(1.27),1.27),(x*1.05,y(1.225),1.225)],.0036,SH,6,sub=1)
ring(WHO+'_khudi_niz',bvh(s),(0,-.02,.865),(0,0,1),(-.024,-.020,.020,.024),(-.004,.005,.005,.0),HU,56,maxr=.25)
a=math.radians(66); q=rad(b2,a,.93)+.026; cx,cy=math.sin(a)*q,-.02-math.cos(a)*q       # radio on the belt
box('instrument_ratsiya',(cx,cy,.925),(.052,.026,.105),CH,(0,0,a),.005); tube(WHO+'_instrument_antenna',[(cx-math.cos(a)*.016,cy-math.sin(a)*.016,.975),(cx-math.cos(a)*.016,cy-math.sin(a)*.016,1.075)],.0045,CH,8,[1,.7]); box('instrument_ekran',(cx+math.sin(a)*.0135,cy-math.cos(a)*.0135,.950),(.034,.003,.022),EK,(0,0,a),.0008)
teplaya(.014,'#4f9a4b'); botinki('#3a4046','#c9cbc6'); gotovo(('khudi_karman','khudi_shnurok','khudi_niz','khudi_manzhet','kapyushon','futbolka','instrument'))
