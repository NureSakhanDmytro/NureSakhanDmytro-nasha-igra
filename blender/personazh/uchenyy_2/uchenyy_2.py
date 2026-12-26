# Вторая учёная: женщина, 38 лет, рыжие волосы в пучке, бирюзовый свитер, тёмный жилет, блокнот
import sys; exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/chelovek.py',encoding='utf8').read())
D=Def().scale((0,-.05,1.475),(.12,.12,.045),(.93,1,1)).bump((.055,-.10,1.547),(.018,.03,.012),(.003,-.004,.001)).scale((0,-.158,1.531),(.02,.03,.016),(.84,1.0,.93)).bump((0,-.15,1.452),(.018,.03,.014),(0,-.003,-.002)).bump((.036,-.128,1.583),(.018,.02,.0045),(0,-.001,-.0022))
telo('female',D,'#d6a68e',-.022,.99,guby='#a8564f',shcheki=.38,glaza='#4f7a6c',tint_=[((.036,-.13,1.5815),(.017,.03,.0028),'#33201b',.85),((0,-.15,1.4990),(.024,.03,.0068),'#9a443f',.9)])
groove(me,[(.022,1.531),(.031,1.518),(.038,1.506)],.0009,.0034)
H=[mat('Volosy','#7d3f22',.5),mat('Volosy_svetlee','#9c5630',.5)]; uz=Vector((0,.082,1.615))
volosy('volosy',golova(-.128,1.644,True,1.500),8200,lambda p:((uz-p).normalized()),.034,H,.10,4,.0014,.07,gap=.0025); brovi(H,.0032,360,L=.008,arch=.14)
volosy('volosy_pryadi',lambda c,n:.050<abs(c.x)<.066 and c.y<-.070 and 1.612<c.z<1.630,60,lambda p:((.25 if p.x>0 else -.25),-.05,-1),.095,H,.14,7,.0014,.03,.0002,.0020,.003)
rn=random.Random(4); st=[[],[]]                     # bun made of coiled strands
bpy.context.view_layer.update(); ball(WHO+'_volosy_puchok',tuple(uz),.031,H[0],(1,.85,1))
for i in range(900):
    a=rn.random()*6.28; h=rn.uniform(-.9,.9); w=.5+.4*rn.random(); pts=[]
    for j in range(6): t=a+w*j*.55; hh=h+.10*j*(1 if i%2 else -1)*.5; hh=max(-.97,min(.97,hh)); r=.0325+.0025*math.sin(hh*9+t*2); k=math.sqrt(1-hh*hh); pts.append(uz+Vector((r*k*math.cos(t),r*.88*hh+.002,r*k*math.sin(t))))
    st[rn.random()<.4].append((pts[0],[pts[j+1]-pts[j] for j in range(5)],.0016))
for i in(0,1): strands(WHO+'_volosy_puchok_'+str(i+1),st[i],H[i])
tube(WHO+'_volosy_rezinka',[(.021*math.cos(t),.058,1.612+.021*math.sin(t)) for t in np.linspace(0,6.2832,17)],.005,mat('Rezinka','#2f8f92',.8),6,cap=False)
SW=mat('Sviter','#2f8f92',.94,noise=.12,bump=.42,scale=320); BR=mat('Bryuki','#3a4046',.9,noise=.14,bump=.25,scale=500); ZH=mat('Zhilet','#3f4a54',.85,noise=.12,bump=.25,scale=450); ZT=mat('Kant','#2f8f92',.8); CH=mat('Molniya','#23282c',.4); BU=mat('Bloknot','#d9cfae',.8); RU=mat('Ruchka','#c24a3c',.4)
b=bryuki(BR,.012); s=verkh('sviter',SW,body,.97,.86,.013,.7); manzhety('sviter_manzhet',SW,.95,None,.024,(.012,.018,.020,.017,.008)); vorot('sviter_vorot',SW,(-.014,.004,.028,.044,.048,.040),(.020,.018,.014,.012,.009,.005))
z_=zhilet('zhilet',ZH,body,.90,.030,plechi=.180); post(z_,lambda P:.007*np.abs(np.sin(P[:,2]*math.pi/.06))**.6,2); b2=bvh(T,b,s,z_); V=[]
for j in range(26): z=.905+.47*j/25; q=b2.ray_cast(Vector((0,-.7,z)),Vector((0,1,0)),.9); y=q[0].y-.006; V+=[(-.009,y+.003,z),(0,y,z),(.009,y+.003,z)]
obj(WHO+'_zhilet_molniya',V,[f for j in range(25) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))],CH,sub=1,solid=.003)
for s_ in(1,-1): karman('zhilet_karman_'+'LR'[s_<0],b2,ZH,s_*.080,1.000,.085,.085,.010,flap=ZT)
yb=b2.ray_cast(Vector((.080,-.6,1.05)),Vector((0,1,0)))[0].y-.016; box('instrument_bloknot',(.080,yb,1.055),(.060,.012,.075),BU); tube(WHO+'_instrument_ruchka',[(.103,yb-.010,1.01),(.103,yb-.010,1.105)],.0036,RU,8)
teplaya(.014,'#2f8f92'); botinki('#4b3a30'); gotovo(('zhilet','sviter_vorot','sviter_manzhet','instrument'))
