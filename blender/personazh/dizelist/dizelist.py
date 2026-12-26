# Дизелист: мужчина, 58 лет, широкий, лысый, большая седая борода, красный жилет и наушники от шума
import sys; exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/chelovek.py',encoding='utf8').read())
D=Def().fn(figura(.9,.75,.9)).scale((0,-.05,1.49),(.13,.13,.05),(1.10,1.02,1)).bump((0,-.155,1.555),(.011,.03,.016),(0,-.008,0)).scale((0,-.158,1.529),(.026,.03,.018),(1.25,1.12,1.1)).bump((.028,-.135,1.594),(.024,.02,.009),(0,-.007,-.005)).bump((.036,-.128,1.583),(.018,.02,.0045),(0,-.002,-.0055)).bump((.036,-.125,1.558),(.018,.02,.006),(0,-.003,-.001)).scale((.092,-.02,1.555),(.02,.04,.035),(1.12,1.1,1.15)).scale((-.092,-.02,1.555),(.02,.04,.035),(1.12,1.1,1.15))
telo('male',D,'#c48d74',.038,.99,shcheki=.6,glaza='#6f8794',tint_=[((0,-.13,1.47),(.06,.05,.03),'#8b8078',.35)])
for z in(1.612,1.622,1.633): groove(me,[(0,z),(.022,z+.0015),(.044,z-.002)],.0010,.0028)
groove(me,[(.021,1.531),(.030,1.519),(.040,1.503)],.0022,.0036); groove(me,[(.0055,1.584),(.007,1.599)],.0014,.0024)
for a in((.0595,1.576,.070,1.582),(.060,1.572,.071,1.571),(.0585,1.567,.067,1.560)): groove(me,[a[:2],a[2:]],.0010,.0018)
H=[mat('Volosy','#8f8a82',.6),mat('Volosy_belye','#c9c5bc',.6)]; brovi(H,.0064,620,L=.012); boroda(H,.040,3600,lift=.22)
RB=mat('Sviter','#3f4a52',.92,noise=.14,bump=.35,scale=350); BR=mat('Bryuki','#3b3f41',.9,noise=.15,bump=.25,scale=500); ZH=mat('Zhilet','#b5322c',.8,noise=.12,bump=.25,scale=450); SV=mat('Polosa','#d8dad4',.5); RE=mat('Remen','#2b2624',.6,bump=.2); NA=mat('Naushniki','#b5322c',.4); CH=mat('Chyornoe','#24282b',.6); ME=mat('Metall','#aeb4b8',.3,metal=1)
b=bryuki(BR); s=verkh('sviter',RB,body,.97); manzhety('sviter_manzhet',RB,.93); vorot('sviter_vorot',RB,(-.012,.004,.036,.040,.034),(.022,.020,.014,.011,.007)); 
z_=zhilet('zhilet',ZH,body,.89,.034,.0); post(z_,lambda P:folds(P,FV)*.5,2); bands(z_,[.965,1.005,1.075,1.115],[ZH,SV,ZH,SV,ZH]); b2=bvh(T,b,s,z_)
V=[]
for j in range(26): z=.89+.50*j/25; q=b2.ray_cast(Vector((0,-.7,z)),Vector((0,1,0)),.9); y=q[0].y-.006; V+=[(-.009,y+.003,z),(0,y,z),(.009,y+.003,z)]
obj(WHO+'_zhilet_molniya',V,[f for j in range(25) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))],CH,sub=1,solid=.003)
karman('zhilet_karman',b2,ZH,.085,1.20,.075,.075,flap=CH)
for s_ in(1,-1):
    e='LR'[s_<0]; tube(WHO+'_naushniki_chashka_'+e,[(s_*.086,-.022,1.556),(s_*.092,-.022,1.556),(s_*.118,-.022,1.556),(s_*.126,-.022,1.556)],.036,NA,20,[.95,1,1,.72],sub=1); tube(WHO+'_naushniki_podushka_'+e,[(s_*.078,-.022,1.556),(s_*.089,-.022,1.556)],.039,CH,20,sub=1)
tube(WHO+'_naushniki_duga',[(.106*math.sin(a),-.022,1.570+.127*math.cos(a)) for a in np.linspace(-1.62,1.62,23)],.0075,CH,8,sub=1)
a=math.radians(64); q=rad(b2,a,.90)+.030; cx,cy=math.sin(a)*q,-.02-math.cos(a)*q; tube(WHO+'_instrument_fonar',[(cx,cy,.80),(cx,cy,.90),(cx,cy,.915),(cx,cy,.945)],.017,CH,14,[1,1,1.45,1.5],sub=1); tube(WHO+'_instrument_fonar_steklo',[(cx,cy,.944),(cx,cy,.950)],.021,SV,14)
teplaya(.014,'#b5322c'); botinki('#33291f'); gotovo(('zhilet','sviter_vorot','sviter_manzhet','instrument'))
