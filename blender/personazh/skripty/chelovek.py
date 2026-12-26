# Builds one crew member from short settings: body, face, hair, clothes, warm jacket. Used by <name>/<name>.py
exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/telo.py',encoding='utf8').read())
SC=bpy.context.scene
def figura(s=1.,puzo=1.,k=1.):
    "s: shoulders and trunk wider (use shir=.042*s), puzo: belly, k: thicker or thinner limbs"
    def f(P,N):
        x,y,z=P.T; g=np.sign(x); a=np.abs(x); up=sm(z,.72,.95)*(1-sm(z,1.39,1.45)); P=P.copy(); P[:,0]+=g*.042*s*sm(a,.06,.19)*up+g*.014*s*sm(a,.03,.1)*(1-sm(z,.6,.9)); limb=sm(a,.2,.27)*up; hand=sm(a,.345,.375)*(z<1); neck=sm(z,1.38,1.42)*(1-sm(z,1.45,1.48))*(a<.1)
        P+=N*(k*(.007*up+.007*limb*(1-hand)-.003*hand+.011*(1-sm(z,.7,.95))*sm(z,.12,.4)+.006*neck))[:,None]; b=np.exp(-((z-1.06)/.145)**2)*np.exp(-(x/.17)**2); P[:,1]-=.085*puzo*b*sm(-y,-.03,.08); return P
    return f
def kapyushon(m,z=1.405):
    "Hood lying on the back"
    t=np.linspace(-1,1,21); tube(WHO+'_kapyushon',[(.092*math.sin(a*2.5),-.040+.090*math.cos(a*2.5),z-.010+.034*math.cos(a*2.5)) for a in t],.036,m,12,[.10+1.0*max(0,1-abs(a))**.8 for a in t],sub=1)
    ball(WHO+'_kapyushon_nizh',(0,.078,z-.052),.080,m,(1.20,.62,1.05))
def telo(kind,D,skin,shir=0,rukav=1.0,guby='#8f4a40',shcheki=.35,glaza='#5a6b63',tint_=()):
    "shir: how much wider the body is made by D, rukav: sleeve length along the arm, 1 = wrist"
    global T,low,fs,eyes,me,body,X,Y,Z,ax,arm,ta,A0,A1,neckl,torso
    T,low,fs,hs,eyes=load(kind)
    if kind=='female':      # her joints are moved to the places of the hero's joints, so his skeleton fits
        def fit(P,N):
            x,y,z=P.T; s=np.sign(x); a=np.abs(x); P=P.copy(); ar=sm(a,.17,.22)*sm(z,.62,.72); up=.039*sm(z,.95,1.25)
            P[:,2]+=up*(1-ar)+ar*(.02+.019*sm(z,1.2,1.3)); P[:,0]+=s*(.012*ar+.048*(1-sm(z,0,.85))*sm(a,.0,.06)*(1-ar)); return P
        D.ops.insert(0,('f',fit)); [setattr(e,'location',e.location+Vector((0,0,.039))) for e in eyes]
    setco(low,D(co(low),nor(low))); setco(T.data,D(co(T.data),nor(T.data))); me=T.data; T.name=WHO+'_telo'
    pc=np.array([p.center[:] for p in low.polygons]); X,Y,Z=pc.T; ax=np.abs(X); u,f=[np.array([ax[fs==i].mean(),Y[fs==i].mean(),Z[fs==i].mean()]) for i in(21,12)]; A0=u+(u-f)*.52; A1=f+(f-u)*.22
    ta=((np.c_[ax,Y,Z]-A0)@(A1-A0))/((A1-A0)@(A1-A0)); arm=np.isin(fs,[11,12,20,21,9,10])|((ax>.225+shir)&(Z>.6)&(Z<1.25))|((ax>.31+shir)&(Z<1)&(Z>.6))
    neckl=np.where(ax<.11,Z<1.448+.42*(Y+.045),Z<1.47); torso=(Z>.86)&neckl&~arm&(ax<.30)
    P=co(me); base=np.array(srgb(skin)); col=np.tile(base,(len(P),1))
    def tint(c,r,h,k):
        nonlocal col
        for s in((1,-1) if c[0] else (1,)): w=np.exp(-(((P-np.array((c[0]*s,c[1],c[2])))/np.array(r))**2).sum(1))[:,None]*k; col=col*(1-w)+np.array(srgb(h))*w
    r='#b0604c'; tint((.05,-.115,1.532),(.026,.05,.02),r,shcheki); tint((0,-.17,1.531),(.015,.03,.012),r,shcheki); tint((.09,-.02,1.555),(.02,.05,.04),r,shcheki); tint((0,-.145,1.4965),(.027,.03,.0062),guby,.85); tint((.036,-.125,1.562),(.016,.03,.006),'#9a6558',.35)
    for t in tint_: tint(*t)
    ca=me.color_attributes.new('Cvet','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[col,np.ones(len(col))].ravel())
    SK=mat('Kozha',skin,.5,noise=.12,bump=.12,scale=900,attr='Cvet',sss=.12); UN=mat('Belyo_verkh','#59656f',.9,noise=.15,bump=.3,wave=160); UP=mat('Belyo_niz','#3b4249',.9,noise=.15,bump=.3,wave=160); SO=mat('Noski','#b9b2a4',.95,noise=.15,bump=.4,wave=120)
    me.materials.clear(); [me.materials.append(m) for m in(SK,UN,UP,SO)]
    C=np.array([p.center[:] for p in me.polygons]); t=((np.c_[np.abs(C[:,0]),C[:,1],C[:,2]]-A0)@(A1-A0))/((A1-A0)@(A1-A0)); on=(np.abs(C[:,0])>.225+shir)&(C[:,2]>.6)
    me.polygons.foreach_set('material_index',np.where(C[:,2]>1.385+.35*np.clip(C[:,1]+.06,0,.12),0,np.where(np.isin(hs,[9,10])|on&(t>rukav-.14),0,np.where((C[:,2]>.95)|on,1,np.where(C[:,2]>.2,2,3)))))
    EM=eye_mat('Glaza',glaza)
    for o,s in zip(eyes,'LR'): o.data.materials.clear(); o.data.materials.append(EM); o.name=WHO+'_glaz_'+s; o['tsvet']=glaza
    body=bvh(T); return T
# ---- hair ----
def flow(p,n,d,L,lift,k=4,grav=.0,gap=.0012,curl=0,r=None):
    d=Vector(d); d=(d-n*d.dot(n)).normalized()+n*lift; st=[]; q=Vector(p); side=n.cross(d).normalized(); ph=r.random()*6.28 if r else 0
    for i in range(k):
        t=q+d.normalized()*L/k+Vector((0,0,-grav*(i+1)))+(side*math.cos(ph+i*2.1)+n*math.sin(ph+i*2.1))*curl; c,cn,_,_=body.find_nearest(t); g=(t-c).dot(cn)
        if g<gap: t=c+cn*gap
        st.append(t-q); q=t; d=(d*.75+(st[-1].normalized())*.25)-n*lift*.12
    return st
def volosy(part,cond,n,dr,L,mats,lift=.35,k=3,thick=.0012,jit=.2,grav=0,curl=0,gap=.0012,seed=3,share=.4):
    "part: volosy, usy, boroda or brovi. dr: direction or function of the point. L: length or function"
    g=[[] for _ in mats]
    if part=='volosy':      # skin under the hair takes its colour
        P=co(me); w=np.array([cond(Vector(p),None) for p in P]); a=me.color_attributes['Cvet']; c=np.empty(len(P)*4); a.data.foreach_get('color',c); c=c.reshape(-1,4); e,dg=adj(len(P),[tuple(p.vertices) for p in me.polygons]); w=lap(w[:,None].astype(float),e,dg,3)*.75; c[:,:3]=c[:,:3]*(1-w)+np.array(mats[0].diffuse_color[:3])*w; a.data.foreach_set('color',c.ravel())
    for p,nn,r in scatter(me,cond,n,seed):
        d=Vector(dr(p) if callable(dr) else dr)+Vector((r.gauss(0,jit),r.gauss(0,jit),r.gauss(0,jit))); l=L(p) if callable(L) else L
        g[r.random()<share if len(mats)>1 else 0].append((p-nn*.001,flow(p,nn,d,l*(.75+.5*r.random()),lift,k,grav,gap,curl,r),thick*(.8+.4*r.random())))
    for i,(x,m) in enumerate(zip(g,mats)): strands(WHO+'_'+part+('_2' if i else ''),x,m)
def golova(line=-.118,top=1.652,ears=True,nape=1.505):
    "Whole scalp. line: how far forward the hairline is at the height top"
    def f(c,n):
        if c.z<nape or abs(c.x)>.13: return False
        if ears and abs(c.x)>.06 and -.055<c.y<.012 and c.z<1.592: return False
        if c.y<-.072-(-.072-line)*max(0,min(1,(c.z-1.598)/(top-1.598))): return False
        return not((c.z<1.535 and c.y<.026-(c.z-1.505)*.5) or (c.z<1.558 and c.y<-.04))
    return f
makushka=lambda up=.0,side=1.:(lambda p:(p.x*9*side,(p.y-.0)*9,min(.1,(p.z-1.70)*9)+up))      # hair grows away from the crown
def brovi(m,h=.0050,n=480,z=1.5955,L=.009,arch=.10):
    volosy('brovi',lambda c,n:c.y<-.10 and .012<abs(c.x)<.054 and abs(c.z-(z+arch*min(abs(c.x)-.012,.022)-.32*max(0,abs(c.x)-.036)))<h,n,lambda p:((1 if p.x>0 else -1),0,.35-14*(abs(p.x)-.012)),L,m,.2,3,.0008,.12,seed=5,share=.3)
def boroda(m,L=.02,n=2600,usy=True,lift=.25,shch=1.6,thick=.0012):
    def f(c,n):
        a=abs(c.x)
        if c.y>.0 or c.z<1.437 or a>.085: return False
        if a>.062 and c.z>1.50: return c.z<1.572 and -.078-max(0,1.555-c.z)*1.1<c.y<-.045
        return (c.z<1.486 or a>.030) and c.z<1.487+max(0,a-.032)*shch
    volosy('boroda',f,n,lambda p:(p.x*(4 if abs(p.x)<.05 else .5),-.25,-1),lambda p:L*(1-.6*float(sm(abs(p.x),.045,.068))),m,lift,4,thick,.18,.0002,gap=.0015,seed=6)
    if usy: volosy('usy',lambda c,n:c.y<-.12 and abs(c.x)<.036 and 1.5045-.05*abs(c.x)<c.z<1.522-.16*abs(c.x),700,lambda p:((1 if p.x>0 else -1)*(.5+20*abs(p.x)),0,-1+8*abs(p.x)),min(L,.014),m,.35,3,thick,.12,gap=.002,seed=7)
def ochki(m,r=.0225,w=1.15,z=1.571,t=.0016):
    y=min(p.co.y for p in me.vertices if abs(p.co.z-z)<.02 and .015<abs(p.co.x)<.05)-.012
    for s in(1,-1):
        tube(WHO+'_ochki_'+'LR'[s<0],[(s*(.033+r*w*math.cos(a)),y+.006*abs(math.cos(a)) if math.cos(a)>0 else y,z+r*math.sin(a)) for a in np.linspace(0,6.2832,25)],t,m,6,cap=False)
        tube(WHO+'_ochki_duzhka_'+'LR'[s<0],[(s*(.033+r*w),y+.006,z+.006),(s*.070,y+.022,z+.007),(s*.083,-.06,z+.006),(s*.087,-.02,z+.004),(s*.086,.0,z-.012)],t,m,6)
    tube(WHO+'_ochki_most',[(-.033+r*w,y,z+.004),(0,y-.004,z+.008),(.033-r*w,y,z+.004)],t,m,6)
# ---- cloth ----
def wr(P,ks): x,y,z=P.T; return sum(a*np.sin(x*fx+y*fy+z*fz+ph)*np.exp(-((z-zc)/zr)**2) for a,fx,fy,fz,ph,zc,zr in ks)
def folds(P,ks): x,y,z=P.T; return np.abs(wr(P,ks))*(.25+.75*np.sin(x*31+z*9)**2*np.cos(y*27-z*13)**2+.35*np.sin(x*17-y*23)**2)
FN=[(.013,10,22,62,0,.14,.07),(.008,-26,12,46,1,.47,.09),(.006,34,14,38,2,.76,.07),(.004,18,-20,25,1,.6,.3)]; FV=[(.009,30,16,44,0,1.10,.10),(.008,46,12,60,1,1.20,.07),(.006,22,40,24,2,.93,.09),(.004,24,30,-18,1,1.32,.07)]
def bands(o,zs,ms):
    "Cuts the cloth at the heights zs and gives the pieces from bottom to top the materials ms"
    bm=__import__('bmesh').new(); bm.from_mesh(o.data); bi=__import__('bmesh').ops.bisect_plane
    for z in zs: bi(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
    o.data.materials.clear(); [o.data.materials.append(m) for m in dict.fromkeys(ms)]; ix={m:i for i,m in enumerate(dict.fromkeys(ms))}
    for f in bm.faces: f.material_index=ix[ms[sum(f.calc_center_median().z>z for z in zs)]]
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def bryuki(m,wide=.021): 
    o=garment(WHO+'_bryuki',low,(Z<1.0)&(Z>.075)&~arm&~((ax>.30)&(Z>.6)),lambda P:.012+wide*(1-sm(P[:,2],.42,.85)),m,30,.003,1,None,body); return post(o,lambda P:folds(P,FN),3)
def verkh(n,m,over,rukav=.96,niz=.86,gap=.012,fold=1.,relax=2,smooth=16):
    "Shirt, sweater or hoodie"
    kn=(((Z>niz)&neckl&~arm&(ax<.30))|(arm&(ta<rukav)&(ta>-.6)&~np.isin(fs,[9,10])))&neckl
    o=garment(WHO+'_'+n,low,kn,lambda P:gap+.010*(1-sm(P[:,2],.9,1.05)),m,smooth,.003,1,None,over); return post(o,lambda P:folds(P,FV)*fold,relax)
def manzhety(n,m,t,over=None,h=.027,out=(.012,.020,.022,.020,.010)):
    for s in(1,-1): c=A0+(A1-A0)*t; d=A1-A0; ring(f'{WHO}_{n}_{"LR"[s<0]}',over or body,(c[0]*s,c[1],c[2]),(d[0]*s,d[1],d[2]),(-h-.003,-h,0,h,h+.003),out,m,28,maxr=.1)
def vorot(n,m,hs=(-.012,.004,.026,.030,.024),of=(.022,.020,.016,.012,.007),z=1.405): return ring(WHO+'_'+n,body,(0,-.052,z),(0,-.28,1),(hs[0]-.010,)+tuple(hs),(of[0]+.006,)+tuple(of),m,40,maxr=.13)
def zhilet(n,m,over,niz=.88,gap=.012,open_=0,smooth=18,plechi=.205):
    "Sleeveless: vest"
    return garment(WHO+'_'+n,low,(Z>niz)&neckl&(ax<plechi)&(~arm|(Z>1.2))&~((ax<open_)&(Y<-.05)),lambda P:gap+.006*(1-sm(P[:,2],.9,1.05)),m,smooth,.006,1,None,over)
def lyamka(n,tree,m,x0=.085,x1=.085,z0=1.24,z1=1.10,w=.014,out=.008):
    "Straps over both shoulders, from the front height z0 to the back height z1"
    for s in(1,-1):
        c0=Vector((0,-.02,1.2)); a0=math.atan2(z0-1.2,.13); a1=math.pi+math.atan2(1.2-z1,.10); pts=[];ns=[];N_=26
        for i in range(N_+1):
            t=i/N_; a=a0+(a1-a0)*t; d=Vector((0,-math.cos(a),math.sin(a))); c=c0+Vector((s*(x0+.026*min(1,t*4) if t<.42 else x0+.026+(x1-x0-.026)*(t-.42)/.58),0,0)); q=tree.ray_cast(c+d*.4,-d,.4); pts.append((q[0] if q[0] else pts[-1])+d*out); ns.append(d)
        for _ in range(3): pts=[pts[0]]+[(pts[k-1]+pts[k]*2+pts[k+1])/4 for k in range(1,N_)]+[pts[-1]]
        V=[]
        for i,p in enumerate(pts): d=(pts[min(i+1,N_)]-pts[max(i-1,0)]).normalized(); q=d.cross(ns[i]).normalized(); V+=[p-q*w,p+q*w]
        obj(f'{WHO}_{n}_{"LR"[s<0]}',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N_)],m,sub=1,solid=.003)
def karman(n,tree,m,x,z,w,h,out=.006,back=False,flap=None):
    "Pocket or patch pressed on the cloth, in front or on the back"
    s=1 if back else -1; k=8; V=[]
    for j in range(k+1):
        for i in range(k+1): px=x-w/2+w*i/k; pz=z-h/2+h*j/k; q=tree.ray_cast(Vector((px,s*.6,pz)),Vector((0,-s,0)),.8); e=min(i,j,k-i,k-j); V.append((px,(q[0].y if q[0] else s*.1)+s*(out if e else .001),pz))
    o=obj(WHO+'_'+n,V,[(j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i) for j in range(k) for i in range(k)],m,sub=1,solid=.002)
    if flap: karman(n+'_klapan',bvh(o),flap,x,z+h/2-h*.12,w*1.04,h*.26,.005,back)
    return o
def box(n,c,s,m,rot=(0,0,0),bev=.003):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.name=WHO+'_'+n; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; return o
def rad(tree,a,z,cy=-.02): d=Vector((math.sin(a),-math.cos(a),0)); q=tree.ray_cast(Vector((0,cy,z))+d*.3,-d,.3); return .3-q[3] if q[0] else .15
def poyas(tree,m,z=1.0,out=.006): return ring(WHO+'_poyas',tree,(0,-.02,z),(0,0,1),(-.016,-.014,.014,.016),(.002,out,out,.002),m,56,maxr=.25)
def shapka(m,z0=1.622,h=.075,wave=0):
    "Knitted hat"
    V=[];k=48; hs=[(-.004,.006),(-.002,.013),(.016,.015),(.030,.013),(.032,.008)]+[(.034+h*math.sin(b),None) for b in np.linspace(.05,1.5,9)]; c=Vector((0,-.045,0)); base=[]
    for i in range(k): a=6.2832*i/k; d=Vector((math.sin(a),-math.cos(a),0)); q=body.ray_cast(c+Vector((0,0,z0+.004))+d*.3,-d,.3); base.append(.3-q[3])
    base=np.array(base); 
    for _ in range(4): base=(np.roll(base,1)+2*base+np.roll(base,-1))/4
    for zz,o in hs:
        for i in range(k): a=6.2832*i/k; t=0 if o is not None else math.asin(min(1,(zz-.034)/h)); q=(base[i]+(o if o is not None else .010))*math.cos(t)+(.0015*(i%2) if o else 0); V.append((math.sin(a)*q,-.045-math.cos(a)*q,z0+zz+.10*(-math.cos(a))*-.12))
    n=len(hs); return obj(WHO+'_shapka',V,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n-1) for i in range(k)]+[tuple(range((n-1)*k,n*k))],m,sub=1)
# ---- warm jacket, a separate thing worn over the work clothes ----
def teplaya(zapas,verkh_h,niz_h='#4a5b68',mekh='#a79a88'):
    # zapas: extra room for thick clothes underneath
    WK=mat('Teplaya_kurtka',niz_h,.75,noise=.12,bump=.2,scale=500); WW=mat('Teplaya_kurtka_yarkaya',verkh_h,.75,noise=.08,bump=.2,scale=500); MH=mat('Mekh',mekh,.9); MO=mat('Molniya','#23282c',.4)
    def quilt(P):
        a=np.abs(P[:,0]); t=((np.c_[a,P[:,1],P[:,2]]-A0)@(A1-A0))/((A1-A0)@(A1-A0)); on=sm(a,A0[0]-.022,A0[0]+.038)*(P[:,2]>.7); v=np.where(on>.5,t*.43/.085,P[:,2]/.085); return (.019+.006*(on>.5))*np.abs(np.sin(v*math.pi))**.55
    wj=garment(WHO+'_teplaya_kurtka',low,((Z>.80)&neckl&~arm&(ax<.30))|(arm&(ta<1.09)&(ta>-.6)&~np.isin(fs,[9,10])),lambda P:.030+zapas+.022*(1-sm(P[:,2],.92,1.08))*(np.abs(P[:,0])<A0[0])+.024*sm(np.abs(P[:,0]),A0[0]-.022,A0[0]+.048)*(P[:,2]>.7),WK,34,.004,1,None,body)
    post(wj,quilt,8,2,body,.022+zapas); bands(wj,[1.19],[WK,WW]); wb=bvh(wj); TK=[wj]
    for s in(1,-1): c=A0+(A1-A0)*1.09; d=A1-A0; TK.append(ring(WHO+'_teplaya_manzheta_'+'LR'[s<0],body,(c[0]*s,c[1],c[2]),(d[0]*s,d[1],d[2]),(-.036,-.028,.022,.030),tuple(x+zapas for x in(.044,.050,.040,.024)),MO,28,maxr=.1))
    TK.append(vt:=ring(WHO+'_teplaya_vorotnik',body,(0,-.045,1.42),(0,-.25,1),(-.025,.0,.03,.055,.058,.05),(.045,.05,.046,.040,.030,.022),WW,40,maxr=.13)); V=[]
    for j in range(30):
        z=.815+.615*j/29; q=wb.ray_cast(Vector((0,-.7,z)),Vector((0,1,0)),.9); y=(q[0].y if q[0] else (V[-1][1]+.004 if V else -.2))-.010; V+=[(-.012,y+.003,z),(0,y,z),(.012,y+.003,z)]
    for _ in range(3):
        for i in range(3,len(V)-3): V[i]=(V[i][0],(V[i-3][1]+2*V[i][1]+V[i+3][1])/4,V[i][2])
    TK.append(obj(WHO+'_teplaya_molniya',V,[f for j in range(29) for f in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))],MO,sub=1,solid=.004)); rt=[]
    for p,n,r in scatter(vt.data,lambda c,n:c.z>1.452,2600,9): o=Vector((p.x,p.y+.045,0)).normalized(); rt.append((p,[(o+Vector((r.gauss(0,.35),r.gauss(0,.35),.25+r.gauss(0,.35)))).normalized()*.010+Vector((0,0,-.003*i)) for i in range(3)],.0011))
    TK.append(strands(WHO+'_teplaya_mekh',rt,MH)); cl=bpy.data.collections.new('Teplaya_kurtka'); SC.collection.children.link(cl)
    for o in TK: SC.collection.objects.unlink(o); cl.objects.link(o)
def botinki(h='#2b2624',sole='#1c1b1b'):
    m=mat('Botinki',h,.45,noise=.25,bump=.3,scale=140); p=mat('Podoshva',sole,.8,bump=.3,scale=200); [boot(WHO+'_botinok_'+'LR'[s<0],T,s,m,p) for s in(1,-1)]
def gotovo(pod=()):
    "pod: words in names of things that are taken off or hidden under the warm jacket"
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.parent is None: o.location.z+=.024
        if any(x in o.name for x in pod) and 'teplaya' not in o.name: o['pod_kurtkoy']=1
    dg=bpy.context.evaluated_depsgraph_get(); print('TRIS',sum(sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons) for o in bpy.data.objects if o.type=='MESH')); bpy.ops.wm.save_as_mainfile(filepath=B+WHO.lower()+'.blend')
