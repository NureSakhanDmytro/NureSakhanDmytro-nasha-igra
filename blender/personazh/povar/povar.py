import sys; exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/telo.py',encoding='utf8').read())
T,low,fs,hs,eyes=load('male')
# ---- body: stocky, 50 years old, belly, wide shoulders ----
def stocky(P,N):
    x,y,z=P.T; s=np.sign(x); a=np.abs(x); up=sm(z,.72,.95)*(1-sm(z,1.39,1.45)); P=P.copy()
    P[:,0]+=s*.042*sm(a,.06,.19)*up+s*.014*sm(a,.03,.1)*(1-sm(z,.6,.9))
    limb=sm(a,.2,.27)*up; hand=sm(a,.345,.375)*(z<1); neck=sm(z,1.38,1.42)*(1-sm(z,1.45,1.48))*(a<.1)
    k=.007*up+.007*limb*(1-hand)-.004*hand+.011*(1-sm(z,.7,.95))*sm(z,.12,.4)+.009*neck; P+=N*k[:,None]
    b=np.exp(-((z-1.06)/.145)**2)*np.exp(-(x/.17)**2); P[:,1]-=.085*b*sm(-y,-.03,.08); P[:,1]+=.018*np.exp(-((z-1.02)/.13)**2)*np.exp(-(x/.16)**2)*sm(y,0,.06); return P
D=Def().fn(stocky)
D.scale((0,-.04,1.50),(.13,.13,.055),(1.13,1.02,1)).scale((0,-.05,1.66),(.12,.14,.06),(1.03,1,.97))
D.bump((.058,-.095,1.487),(.028,.035,.026),(.007,-.004,-.006))                       # jowls
D.bump((0,-.10,1.443),(.05,.05,.022),(0,-.012,-.010))                                  # double chin
D.bump((.043,-.118,1.538),(.022,.03,.016),(.003,-.006,.001))                           # cheeks
D.scale((0,-.158,1.531),(.026,.03,.017),(1.42,1.0,1.08)).bump((0,-.17,1.533),(.013,.02,.012),(0,-.004,-.003))  # broad round nose
D.bump((0,-.15,1.562),(.010,.03,.012),(0,-.003,0)).bump((.028,-.135,1.594),(.022,.02,.008),(0,-.004,-.003))      # nose bridge, heavy brow
D.bump((.036,-.128,1.583),(.018,.02,.0045),(.0,-.002,-.0040))                          # heavier upper lids
D.scale((.092,-.02,1.555),(.02,.04,.035),(1.1,1.1,1.1)).scale((-.092,-.02,1.555),(.02,.04,.035),(1.1,1.1,1.1))
Nl=nor(low); setco(low,D(co(low),Nl)); Nh=nor(T.data); setco(T.data,D(co(T.data),Nh)); me=T.data
groove(me,[(.021,1.531),(.030,1.519),(.040,1.503),(.043,1.488)],.0024,.0036); groove(me,[(.020,1.561),(.032,1.5565),(.044,1.559)],.0011,.0028)
for z in(1.612,1.622,1.632): groove(me,[(0,z),(.022,z+.0015),(.042,z-.002)],.0009,.0028)
groove(me,[(.0055,1.584),(.007,1.597)],.0013,.0024)
for a in((.0595,1.576,.069,1.581),(.060,1.572,.070,1.571),(.0585,1.568,.067,1.562)): groove(me,[a[:2],a[2:]],.0009,.0018)
# ---- colours ----
P=co(me); base=np.array(srgb('#c08a70')); col=np.tile(base,(len(P),1))
def tint(c,r,h,k):
    global col
    for s in((1,-1) if c[0] else (1,)): w=np.exp(-(((P-np.array((c[0]*s,c[1],c[2])))/np.array(r))**2).sum(1))[:,None]*k; col=col*(1-w)+np.array(srgb(h))*w
tint((.05,-.115,1.532),(.026,.05,.02),'#b0604c',.42); tint((0,-.17,1.531),(.017,.03,.013),'#ad5a48',.5); tint((.09,-.02,1.555),(.02,.05,.04),'#b0533f',.45); tint((0,-.145,1.4965),(.030,.03,.0065),'#8f4a40',.8)
w=(sm(-P[:,1],.02,.08)*(1-sm(P[:,2],1.505,1.545))*sm(P[:,2],1.42,1.455))[:,None]*.42; col=col*(1-w)+np.array(srgb('#6d6460'))*w
tint((.036,-.125,1.562),(.016,.03,.006),'#9a6558',.5)
ca=me.color_attributes.new('Cvet','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[col,np.ones(len(col))].ravel())
SK=mat('Kozha','#c08a70',.5,noise=.12,bump=.12,scale=900,attr='Cvet',sss=.12); UN=mat('Belyo_verkh','#59656f',.9,noise=.15,bump=.3,wave=160); UP=mat('Belyo_niz','#3b4249',.9,noise=.15,bump=.3,wave=160); SO=mat('Noski','#b9b2a4',.95,noise=.15,bump=.4,wave=120)
me.materials.clear(); [me.materials.append(m) for m in(SK,UN,UP,SO)]
C=np.array([p.center[:] for p in me.polygons]); hand=np.isin(hs,[9,10])|((np.abs(C[:,0])>.30)&(C[:,2]<1.10-.35*(np.abs(C[:,0])-.36))); mi=np.where(C[:,2]>1.385+.35*np.clip(C[:,1]+.06,0,.12),0,np.where(hand,0,np.where((C[:,2]>.95)|(np.abs(C[:,0])>.27)&(C[:,2]>.6),1,np.where(C[:,2]>.2,2,3)))); me.polygons.foreach_set('material_index',mi); T.name='Povar_telo'
EM=eye_mat('Glaza_povar','#5a6b63')
for o,s in zip(eyes,'LR'): o.data.materials.clear(); o.data.materials.append(EM); o.name='Povar_glaz_'+s
body=bvh(T)
# ---- hair, brows, moustache ----
H1=mat('Volosy_povar','#5b554f',.55); H2=mat('Volosy_sedye','#8d877e',.55); hc=Vector((0,-.045,1.58)); hair=[[],[]]
def flow(p,n,d,L,lift,k=4,grav=.0,tree=body,gap=.0012):
    d=Vector(d); d=(d-n*d.dot(n)).normalized()+n*lift; st=[]; q=Vector(p)
    for i in range(k):
        t=q+d.normalized()*L/k+Vector((0,0,-grav*(i+1))); c,cn,_,_=tree.find_nearest(t); g=(t-c).dot(cn)
        if g<gap: t=c+cn*gap
        st.append(t-q); q=t; d=(d*.75+(st[-1].normalized())*.25)-n*lift*.12
    return st
def scalp(c,n):
    if c.z<1.505 or abs(c.x)>.13: return False
    if abs(c.x)>.06 and -.055<c.y<.012 and c.z<1.592 : return False                # ears
    front=-.075 if c.z<1.60 else -.075-(c.z-1.60)*.1
    if c.y<front: return False
    if c.z<1.555 and c.y<.034-(c.z-1.505)*.6: return False
    return not(c.z>1.645 and c.y<.0+(.03 if abs(c.x)<.04 else -.045))
for p,n,r in scatter(me,scalp,5200,3):
    back=sm(p.y,-.05,.05); d=Vector((r.gauss(0,.22)+p.x*1.5,.55+r.gauss(0,.2),-.9+r.gauss(0,.2))); hair[r.random()<.45].append((p-n*.001,flow(p,n,d,.017+.012*r.random(),.35,3),.0011+.0005*r.random()))
def bald(c,n): return c.z>1.64 and c.y>-.10 and not scalp(c,n)
for p,n,r in scatter(me,bald,420,4): hair[r.random()<.6].append((p,flow(p,n,(r.gauss(0,.3),1,-.1),.022,.12,3),.0008))
def brow(c,n): return c.y<-.10 and .012<abs(c.x)<.056 and abs(c.z-(1.5955+.10*min(abs(c.x)-.012,.022)-.32*max(0,abs(c.x)-.036)))<.0052
for p,n,r in scatter(me,brow,520,5): s=1 if p.x>0 else -1; hair[r.random()<.35].append((p,flow(p,n,(s*1,.0,.35-14*(abs(p.x)-.012)+r.gauss(0,.2)),(.009+.003*r.random()),.25,3),.0008))
strands('Povar_volosy',hair[0],H1); strands('Povar_volosy_sedye',hair[1],H2); us=[[],[]]
def mus(c,n): return c.y<-.12 and abs(c.x)<.037 and 1.5045-.05*abs(c.x)<c.z<1.5235-.16*abs(c.x)
for p,n,r in scatter(me,mus,1500,6): s=1 if p.x>r.gauss(0,.002) else -1; a=abs(p.x); us[r.random()<.4].append((p,flow(p,n,(s*(.55+22*a),0,-1+9*a+r.gauss(0,.12)),(.017+.011*r.random()+.10*a),.42,4,.0004,gap=.003),.0013+.0005*r.random()))
strands('Povar_usy',us[0],H1); strands('Povar_usy_sedye',us[1],H2)
# ---- work clothes ----
pc=np.array([p.center[:] for p in low.polygons]); X,Y,Z=pc.T; ax=np.abs(X); armz=(ax>.235)&(Z>.6)
A0,A1=np.array((.262,.0,1.33)),np.array((.397,-.055,.93)); Q=np.c_[ax,Y,Z]; ta=((Q-A0)@(A1-A0))/((A1-A0)@(A1-A0)); arm=np.isin(fs,[11,12,20,21,9,10])|((ax>.27)&(Z>.6)&(Z<1.25))|((ax>.36)&(Z<1))
neckl=np.where(ax<.11,Z<1.428+.42*(Y+.045),Z<1.47)
torso=(Z>.86)&neckl&~arm&(ax<.30)
BR=mat('Bryuki','#3a4046',.9,noise=.12,bump=.25,scale=500); KT=mat('Kurtka_povara','#8b9aa3',.88,noise=.12,bump=.25,scale=600); FA=mat('Fartuk','#e9e7df',.9,noise=.07,bump=.25,scale=600); BT=mat('Botinki','#2b2624',.45,noise=.25,bump=.3,scale=140); PD=mat('Podoshva','#1c1b1b',.8,bump=.3,scale=200); PG=mat('Pugovitsy','#22282d',.35); ME=mat('Metall_cherpak','#aeb4b8',.28,metal=1); PO=mat('Polotentse','#7c8f98',.95,noise=.15,bump=.4,scale=350)
def wr(P,ks): # soft folds
    x,y,z=P.T; return sum(a*np.sin(x*fx+y*fy+z*fz+ph)*np.exp(-((z-zc)/zr)**2) for a,fx,fy,fz,ph,zc,zr in ks)
def folds(P,ks): x,y,z=P.T; return np.abs(wr(P,ks))*(.25+.75*np.sin(x*31+z*9)**2*np.cos(y*27-z*13)**2+.35*np.sin(x*17-y*23)**2)
tr=garment('Povar_bryuki',low,(Z<1.0)&(Z>.075)&~arm&~((ax>.30)&(Z>.6)),lambda P:.012+.021*(1-sm(P[:,2],.42,.85)),BR,30,.003,1,None,body)
post(tr,lambda P:folds(P,[(.013,10,22,62,0,.14,.07),(.008,-26,12,46,1,.47,.09),(.006,34,14,38,2,.76,.07),(.004,18,-20,25,1,.6,.3)]),3)
b2=bvh(T,tr)
ja=garment('Povar_kurtka',low,(torso|(arm&(ta<.70)&(ta>-.6)&~np.isin(fs,[9,10])))&neckl&~((Z<.80)&(ax<.28)),lambda P:.012+.012*(1-sm(P[:,2],.9,1.05)),KT,16,.003,1,None,b2)
post(ja,lambda P:folds(P,[(.009,30,16,44,0,1.10,.10),(.009,46,12,60,1,1.20,.07),(.006,22,40,24,2,.93,.09),(.004,24,30,-18,1,1.32,.07)]),2)
allc=bvh(T,tr,ja)
for s in(1,-1):
    c=A0+(A1-A0)*.70; d=A1-A0; ring(f'Povar_manzhet_{"LR"[s<0]}',body,(c[0]*s,c[1],c[2]),(d[0]*s,d[1],d[2]),(-.030,-.027,0,.027,.030),(.012,.021,.023,.021,.010),KT,28,maxr=.1)
ring('Povar_vorotnik',body,(0,-.052,1.405),(0,-.28,1),(-.012,.004,.026,.030,.024),(.022,.020,.016,.012,.007),KT,40,maxr=.13)
# apron: hangs from the belly, folds at the hem
hit=[]; seg=56; zs=[1.02-.0225*i for i in range(22)]; V=[];F=[]; prev=None
R0=.285
def rad(tree,a,z,cy=-.02):
    d=Vector((math.sin(a),-math.cos(a),0)); q=tree.ray_cast(Vector((0,cy,z))+d*R0,-d,R0); return R0-q[3] if q[0] else 0
for j,z in enumerate(zs):
    rr=np.array([rad(allc,math.radians(-104+208*i/seg),z) for i in range(seg+1)]); th=np.radians(np.linspace(-104,104,seg+1))
    for _ in range(4): rr[1:-1]=(rr[:-2]+2*rr[1:-1]+rr[2:])/4
    rr=rr+.018
    if prev is not None: rr=np.maximum(rr,prev-(.0025 if z>.8 else .001))
    prev=rr; g=.012*sm(-z,-.92,-.6); r2=rr+g*(1+np.sin(th*9+.6))+g*.5*(1+np.sin(th*17))
    V+=[(math.sin(a)*q,-.02-math.cos(a)*q,z) for a,q in zip(th,r2)]
k=seg+1; F=[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(zs)-1) for i in range(seg)]
obj('Povar_fartuk',V,F,FA,sub=1,solid=.003)
V=[];F=[]; n1,n2=16,14
for j in range(n2+1):
    z=1.015+.285*j/n2; hw=.135-.035*(j/n2)**1.5
    for i in range(n1+1):
        x=-hw+2*hw*i/n1; q=allc.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)),.8); V.append([x,(q[0].y if q[0] else -.12)-.009,z])
V=np.array(V).reshape(n2+1,n1+1,3)
for _ in range(6): V[1:-1,1:-1,1]=(V[:-2,1:-1,1]+V[2:,1:-1,1]+V[1:-1,:-2,1]+V[1:-1,2:,1])/4
F=[(j*(n1+1)+i,j*(n1+1)+i+1,(j+1)*(n1+1)+i+1,(j+1)*(n1+1)+i) for j in range(n2) for i in range(n1)]; top=[Vector(V[-1,0]),Vector(V[-1,-1])]; obj('Povar_fartuk_verkh',V.reshape(-1,3),F,FA,sub=1,solid=.003)
ap=bvh(T,tr,ja,bpy.data.objects['Povar_fartuk'])
ring('Povar_fartuk_poyas',ap,(0,-.02,1.012),(0,0,1),(-.016,-.014,.014,.016),(.002,.006,.006,.002),FA,56,maxr=.25)
for s in(1,-1):
    pts=[]; ns=[]; N_=26; a0=math.atan2(top[1].z-.012-1.2,-(top[1].y+.02))
    for i in range(N_+1):
        t=i/N_; a=a0+(math.pi+math.radians(54)-a0)*t; d=Vector((0,-math.cos(a),math.sin(a))); x=s*(.092+.022*min(1,t*4)) if t<.42 else s*(.114-(t-.42)/.58*.185); c=Vector((x,-.02,1.2)); q=ap.ray_cast(c+d*.36,-d,.36)
        pts.append((q[0] if q[0] else pts[-1])+d*.012); ns.append(d)
    for _ in range(3): pts=[pts[0]]+[(pts[k-1]+pts[k]*2+pts[k+1])/4 for k in range(1,N_)]+[pts[-1]]
    V=[]
    for i,p in enumerate(pts): d=(pts[min(i+1,N_)]-pts[max(i-1,0)]).normalized(); q=d.cross(ns[i]).normalized(); V+=[p-q*.012,p+q*.012]
    obj('Povar_lyamka_'+'LR'[s<0],V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N_)],FA,sub=1,solid=.003)
bk=rad(ap,math.pi,1.012); by=-.02+bk+.008
for s in(1,-1):
    tube('Povar_bant_petlya',[(0,by,1.012),(s*.03,by+.012,1.030),(s*.062,by+.010,1.022),(s*.058,by+.006,1.004),(s*.025,by+.006,1.003),(0,by,1.012)],.0055,FA,6,sub=1); tube('Povar_bant_konets',[(0,by,1.012),(s*.018,by+.010,.975),(s*.03,by+.008,.92),(s*.026,by+.012,.87)],.006,FA,6,sub=1)
ball('Povar_bant_uzel',(0,by+.003,1.012),.012,FA)
# towel on the belt
tw=[];hipx=math.radians(-62)
V=[];F=[]
for j in range(12):
    z=1.01-.028*j
    for i in range(9): a=hipx+math.radians(-13+26*i/8); q=max(rad(ap,a,z),rad(ap,a,1.0))+.013+.004*math.sin(i*1.9+.4)*min(1,j/4); V.append((math.sin(a)*q,-.02-math.cos(a)*q,z))
obj('Povar_polotentse',V,[(j*9+i,j*9+i+1,(j+1)*9+i+1,(j+1)*9+i) for j in range(11) for i in range(8)],PO,sub=1,solid=.005)
# ladle hangs from the belt on the other side
a=math.radians(58); q=rad(ap,a,1.0)+.020; px,py=math.sin(a)*q,-.02-math.cos(a)*q; q2=rad(ap,a,.75)+.03; bx,byy=math.sin(a)*max(q,q2),-.02-math.cos(a)*max(q,q2)
tube('Povar_cherpak_ruchka',[(px*.94,py*.94,1.035),(px*.97,py*.97,1.058),(px*1.03,py*1.03,1.055),(px*1.02,py*1.02,1.03),(px,py,.98),(bx,byy,.85),(bx,byy,.735)],.0052,ME,8,sub=1)
V=[];F=[]
for j in range(9):
    ph=math.pi/2*j/8; 
    for i in range(20): t=6.2832*i/20; V.append((bx+.044*math.sin(ph+.001)*math.cos(t),byy-.030+.044*math.sin(ph+.001)*math.sin(t),.735-.040*math.cos(ph)))
obj('Povar_cherpak',V,[(j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i) for j in range(8) for i in range(20)],ME,sub=1,solid=.002)
# ---- warm jacket, a separate thing worn over the work clothes ----
WK=mat('Teplaya_kurtka','#4a5b68',.75,noise=.12,bump=.2,scale=500); WW=mat('Teplaya_kurtka_belaya','#e4e2da',.75,noise=.06,bump=.2,scale=500); MH=mat('Mekh','#a79a88',.9); MO=mat('Molniya','#23282c',.4)
def quilt(P):
    a=np.abs(P[:,0]); t=((np.c_[a,P[:,1],P[:,2]]-A0)@(A1-A0))/((A1-A0)@(A1-A0)); onarm=sm(a,.24,.30)*(P[:,2]>.7); v=np.where(onarm>.5,t*.43/.085,P[:,2]/.085); return (.019+.006*(onarm>.5))*np.abs(np.sin(v*math.pi))**.55
wj=garment('Povar_teplaya_kurtka',low,((Z>.80)&neckl&~arm&(ax<.30))|(arm&(ta<1.11)&(ta>-.6)&~np.isin(fs,[9,10])),lambda P:.028+.026*(1-sm(P[:,2],.92,1.08))*(np.abs(P[:,0])<.27)+.026*sm(np.abs(P[:,0]),.24,.31)*(P[:,2]>.7),WK,34,.004,1,None,allc)
post(wj,quilt,8,2,allc,.014)
split(WK,1.19,'#e4e2da'); wb=bvh(wj); TK=[wj]
for s in(1,-1): c=A0+(A1-A0)*1.115; d=A1-A0; TK.append(ring('Povar_teplaya_manzheta_'+'LR'[s<0],body,(c[0]*s,c[1],c[2]),(d[0]*s,d[1],d[2]),(-.036,-.028,.022,.030),(.044,.050,.040,.026),MO,28,maxr=.1))
TK.append(ring('Povar_teplaya_vorotnik',body,(0,-.045,1.42),(0,-.25,1),(-.025,.0,.03,.055,.058,.05),(.045,.05,.046,.040,.030,.022),WK,40,maxr=.13))
V=[];F=[]
for j in range(30):
    z=.815+.615*j/29; q=wb.ray_cast(Vector((0,-.7,z)),Vector((0,1,0)),.9); y=(q[0].y if q[0] else V[-1][1]+.004)-.010; V+=[(-.012,y+.003,z),(0,y,z),(.012,y+.003,z)]
for _ in range(3):
    for i in range(3,len(V)-3): V[i]=(V[i][0],(V[i-3][1]+2*V[i][1]+V[i+3][1])/4,V[i][2])
F=[f for j in range(29) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))]; TK.append(obj('Povar_teplaya_molniya',V,F,MO,sub=1,solid=.004))
vt=TK[3]; rt=[]; rn=random.Random(9)
for p,n,r in scatter(vt.data,lambda c,n:c.z>1.452,2600,9): o=Vector((p.x,p.y+.045,0)).normalized(); rt.append((p,[(o+Vector((r.gauss(0,.35),r.gauss(0,.35),.25+r.gauss(0,.35)))).normalized()*.010+Vector((0,0,-.003*i)) for i in range(3)],.0011))
TK.append(strands('Povar_teplaya_mekh',rt,MH)); cl=bpy.data.collections.new('Teplaya_kurtka'); bpy.context.scene.collection.children.link(cl)
for o in TK: bpy.context.scene.collection.objects.unlink(o); cl.objects.link(o)
# ---- boots ----
for s in(1,-1):
    boot('Povar_botinok_'+'LR'[s<0],T,s,BT,PD)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.parent is None: o.location.z+=.024
print('TRIS',{o.name:len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'})
bpy.ops.wm.save_as_mainfile(filepath=B+'povar.blend')
