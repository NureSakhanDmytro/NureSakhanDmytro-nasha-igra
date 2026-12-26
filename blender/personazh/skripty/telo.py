# Shared tools for the crew: body from Human Base Meshes, clothes built on top of the body, strand hair
exec(open(__file__.replace('\\','/').rsplit('/',2)[0]+'/skripty/lib.py',encoding='utf8').read())
import numpy as np, random
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC=P+'osnova/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def co(me): a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(me,a): me.vertices.foreach_set('co',a.ravel()); me.update()
def nor(me): a=np.empty(len(me.vertices)*3); me.vertex_normals.foreach_get('vector',a); return a.reshape(-1,3)
def srgb(h): h=h.lstrip('#'); return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))
def mat(n,h,rough=.8,noise=0,bump=0,scale=300,metal=0,attr=None,sss=0,wave=0,col2=None,check=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; N=nt.nodes.new; l=nt.links.new
    c=srgb(h); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; m.diffuse_color=(*c,1)
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.012,.004,.002); p.inputs['Subsurface Scale'].default_value=1
    tc=N('ShaderNodeTexCoord'); src=None
    if attr: a=N('ShaderNodeVertexColor'); a.layer_name=attr; src=a.outputs[0]
    if check:
        k=N('ShaderNodeTexChecker'); k.inputs['Scale'].default_value=check; k.inputs[1].default_value=(*c,1); k.inputs[2].default_value=(*srgb(col2),1); l(tc.outputs['UV'],k.inputs[0]); src=k.outputs[0]
    if noise:
        t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=14; t.inputs['Detail'].default_value=6; l(tc.outputs['Object'],t.inputs['Vector']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=1-noise; r.inputs[4].default_value=1+noise*.4; l(t.outputs[0],r.inputs[0])
        x=N('ShaderNodeVectorMath'); x.operation='SCALE'; 
        if src: l(src,x.inputs[0])
        else: x.inputs[0].default_value=c
        l(r.outputs[0],x.inputs['Scale']); src=x.outputs[0]
    if src: l(src,p.inputs['Base Color'])
    if bump:
        t=N('ShaderNodeTexWave' if wave else 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=wave or scale; l(tc.outputs['Object'],t.inputs['Vector']); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.002; l(t.outputs[0],b.inputs['Height']); l(b.outputs[0],p.inputs['Normal'])
    return m
def obj(n,V,F,m,smooth=True,sub=0,solid=0,uv=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.validate(); me.update(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m,list) else [m]): me.materials.append(x)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons))
    if uv is not None:
        u=me.uv_layers.new(name='UVMap')
        for lp in me.loops: u.data[lp.index].uv=uv[lp.vertex_index]
    if solid: s=o.modifiers.new('tolshchina','SOLIDIFY'); s.thickness=solid; s.offset=1
    if sub: s=o.modifiers.new('sglad','SUBSURF'); s.levels=s.render_levels=sub
    return o
def bvh(*obs):
    V=[];F=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        e=o.evaluated_get(dg); me=e.to_mesh(); k=len(V); V+=[o.matrix_world@v.co for v in me.vertices]; F+=[tuple(i+k for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V,F)
def load(kind='male'):
    n=f'GEO-body_{kind}_realistic'
    with bpy.data.libraries.load(SRC,link=False) as (a,b): b.objects=[n,n+'.eye.L',n+'.eye.R']
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); T,L,R=b.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    T.location.x=0; bpy.context.view_layer.update()
    fs=np.empty(len(T.data.polygons),int); T.data.attributes['.sculpt_face_set'].data.foreach_get('value',fs)
    low=T.data.copy(); m=[x for x in T.modifiers if x.type=='MULTIRES'][0]; m.levels=m.render_levels=1
    me=bpy.data.meshes.new_from_object(T.evaluated_get(bpy.context.evaluated_depsgraph_get())); T.modifiers.clear(); T.data=me
    kd=KDTree(len(low.polygons)); [kd.insert(p.center,p.index) for p in low.polygons]; kd.balance()
    hs=np.array([fs[kd.find(p.center)[1]] for p in me.polygons]); eyes=[]
    for o in(L,R):
        P=np.array([o.matrix_world@v.co for v in o.data.vertices]); o.parent=None; o.matrix_world.identity(); c=(P.max(0)+P.min(0))/2; o.data=o.data.copy(); setco(o.data,P-c); o.location=c; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); eyes.append(o)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return T,low,fs,hs,eyes
class Def:
    "Deforms by position, so the detailed body and the coarse one used for clothes stay in step"
    def __init__(s): s.ops=[]
    def bump(s,c,r,v,sym=True): s.ops.append(('b',c,r,v)); (sym and c[0]) and s.ops.append(('b',(-c[0],*c[1:]),r,(-v[0],*v[1:]))); return s
    def scale(s,c,r,k): s.ops.append(('s',c,r,k)); return s
    def fn(s,f): s.ops.append(('f',f)); return s
    def __call__(s,P,N=None):
        P=P.copy()
        for o in s.ops:
            if o[0]=='f': P=o[1](P,N); continue
            c=np.array(o[1]); w=np.exp(-(((P-c)/np.array(o[2]))**2).sum(1))[:,None]; P=P+w*np.array(o[3]) if o[0]=='b' else P+w*(P-c)*(np.array(o[3])-1)
        return P
def groove(me,line,depth,width,sym=True):
    "Wrinkle on the face along a line given in x,z"
    P=co(me); N=nor(me); front=P[:,1]<-.07
    for sg in((1,-1) if sym else (1,)):
        d=np.full(len(P),9.)
        for a,b in zip(line,line[1:]):
            a=np.array((a[0]*sg,a[1])); b=np.array((b[0]*sg,b[1])); q=P[:,[0,2]]; t=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.minimum(d,np.hypot(*(q-a-t[:,None]*(b-a)).T))
        P=P+N*((-depth*np.exp(-(d/width)**2)+depth*.45*np.exp(-((d-width*1.9)/width)**2))*front)[:,None]
    setco(me,P)
def adj(n,F):
    E={(min(a,b),max(a,b)) for f in F for a,b in zip(f,f[1:]+f[:1])}; e=np.array(list(E)); deg=np.bincount(e.ravel(),minlength=n); return e,deg
def lap(P,e,deg,it,k=.5,fix=None):
    for _ in range(it):
        S=np.zeros_like(P); np.add.at(S,e[:,0],P[e[:,1]]); np.add.at(S,e[:,1],P[e[:,0]]); Q=P+k*(S/np.maximum(deg,1)[:,None]-P)
        P=Q if fix is None else np.where(fix[:,None],P,Q)
    return P
def garment(n,low,keep,off,m,smooth=12,solid=.004,sub=1,fold=None,over=None,final=4,uvs=True):
    "Cloth: body faces chosen by keep, smoothed, then pushed out to the wanted gap over `over`"
    F=[tuple(p.vertices) for p in low.polygons if keep[p.index]]; idx=sorted({i for f in F for i in f}); r={v:i for i,v in enumerate(idx)}; F=[tuple(r[i] for i in f) for f in F]
    P=co(low)[idx]; e,deg=adj(len(P),F); ec={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): k=(min(a,b),max(a,b)); ec[k]=ec.get(k,0)+1
    bd=np.zeros(len(P),bool); be=np.array([k for k,c in ec.items() if c==1]); bd[be.ravel()]=True; bdeg=np.bincount(be.ravel(),minlength=len(P)); 
    def step(P,it):
        for _ in range(it): Q=lap(P,e,deg,1); Q2=lap(P,be,bdeg,1); P=np.where(bd[:,None],Q2,Q)
        return P
    of=off(P) if callable(off) else np.full(len(P),off)
    def push(P):
        for i,p in enumerate(P):
            q,nn,_,_=over.find_nearest(Vector(p)); s=(Vector(p)-q).dot(nn)
            if s<of[i]: P[i]=np.array(Vector(p)+nn*(of[i]-s))
        return P
    P=push(step(P,smooth))
    if fold is not None: me=obj('_t',P,F,m); P=P+nor(me.data)*fold(P)[:,None]; bpy.data.objects.remove(me)
    for _ in range(final): P=push(step(P,1))
    uv=None
    if uvs: a=np.arctan2(P[:,0]-np.sign(P[:,0])*.11*(P[:,2]<.8),-P[:,1]); uv=np.stack([a/6.28,P[:,2]],1)
    return obj(n,P,F,m,sub=sub,solid=solid,uv=uv)
def ring(n,tree,c,ax,hs,offs,m,seg=40,rng=(0,360),solid=0,sub=1,maxr=.35,start=None):
    "Belt, cuff or collar: rays from the axis outwards find the cloth, hs are heights along the axis"
    ax=Vector(ax).normalized(); u=ax.cross(Vector((0,1,0))) if abs(ax.y)<.9 else ax.cross(Vector((1,0,0))); u.normalize(); w=ax.cross(u); full=rng==(0,360); k=seg if full else seg+1; V=[]; F=[]
    for h,of in zip(hs,offs):
        rr=[]
        for i in range(k):
            a=math.radians(rng[0]+(rng[1]-rng[0])*i/seg); d=u*math.cos(a)+w*math.sin(a); o=Vector(c)+ax*h; last=None; p=o.copy(); tr=0
            while tr<maxr:
                q=tree.ray_cast(p,d,maxr-tr)
                if q[0] is None: break
                last=(q[0]-o).length; p=q[0]+d*.0005; tr=last+.0005
            rr.append(last)
        g=[x for x in rr if x]; md=sorted(g)[len(g)//2] if g else .05; rr=np.array([x if x and x<md*1.9 else md for x in rr])
        for _ in range(3): rr=(np.roll(rr,1)+rr*2+np.roll(rr,-1))/4 if full else rr
        for i in range(k): a=math.radians(rng[0]+(rng[1]-rng[0])*i/seg); V.append(Vector(c)+ax*h+(u*math.cos(a)+w*math.sin(a))*(rr[i]+of))
    for j in range(len(hs)-1):
        for i in range(seg): i2=(i+1)%k; F.append((j*k+i,j*k+i2,(j+1)*k+i2,(j+1)*k+i))
    return obj(n,V,F,m,sub=sub,solid=solid)
def tube(n,pts,r,m,seg=8,taper=None,sub=0,cap=True):
    V=[];F=[]; pts=[Vector(p) for p in pts]; T_=[(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized() for j in range(len(pts))]; ref=min((Vector(a) for a in((0,1,0),(0,0,1),(1,0,0))),key=lambda a:max(abs(t.dot(a)) for t in T_))   # one side for the whole tube, so it never twists
    for j,p in enumerate(pts):
        t=T_[j]; u=t.cross(ref).normalized(); w=t.cross(u); q=r*(taper[j] if taper else 1)
        V+=[p+(u*math.cos(6.2832*i/seg)+w*math.sin(6.2832*i/seg))*q for i in range(seg)]
    for j in range(len(pts)-1): F+=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for i in range(seg)]
    if cap: F+=[tuple(range(seg))[::-1],tuple(range(len(V)-seg,len(V)))]
    return obj(n,V,F,m,sub=sub)
def ball(n,c,r,m,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=r,location=c); o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
def strands(n,roots,m,seg=4):
    "roots: list of (point, list of step vectors, thickness)"
    V=[];F=[]
    for p,st,r in roots:
        q=[Vector(p)]
        for s in st: q.append(q[-1]+Vector(s))
        k=len(V); L=len(q)
        for j,x in enumerate(q):
            t=(q[min(j+1,L-1)]-q[max(j-1,0)]).normalized(); u=t.cross(Vector((.3,.2,.93))).normalized(); w=t.cross(u); rr=r*(1-.88*(j/(L-1))**1.6)
            V+=[x+(u*math.cos(2.0944*i)+w*math.sin(2.0944*i))*rr for i in range(3)]
        for j in range(L-1): F+=[(k+j*3+i,k+j*3+(i+1)%3,k+j*3+3+(i+1)%3,k+j*3+3+i) for i in range(3)]
    return obj(n,V,F,m)
def scatter(me,cond,n,seed=1):
    rnd=random.Random(seed); ps=[p for p in me.polygons if cond(p.center,p.normal)]; ar=[p.area for p in ps]; out=[]
    for p in rnd.choices(ps,ar,k=n):
        v=[me.vertices[i].co for i in p.vertices][:4]; a,b=rnd.random(),rnd.random(); x=(v[0]*(1-a)+v[1]*a)*(1-b)+(v[3%len(v)]*(1-a)+v[2]*a)*b; out.append((x,p.normal.copy(),rnd))
    return out
def eye_mat(n,h):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; l=nt.links.new; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.08
    t=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); c=N('ShaderNodeCombineXYZ'); q=N('ShaderNodeVectorMath'); q.operation='LENGTH'; k=N('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=100; r=N('ShaderNodeValToRGB')
    l(t.outputs['Object'],s.inputs[0]); l(s.outputs[0],c.inputs[0]); l(s.outputs[2],c.inputs[2]); l(c.outputs[0],q.inputs[0]); l(q.outputs['Value'],k.inputs[0]); l(k.outputs[0],r.inputs[0]); e=r.color_ramp; i=srgb(h)
    e.elements[0].position=.20; e.elements[0].color=(.004,.004,.004,1); e.elements[1].position=.72; e.elements[1].color=(.62,.56,.52,1)
    for pos,cc in((.23,i),(.48,tuple(x*1.5 for x in i)),(.57,tuple(x*.35 for x in i)),(.62,(.6,.55,.5))): z=e.elements.new(pos); z.color=(*cc,1)
    l(r.outputs[0],p.inputs['Base Color']); return m

def split(m,z,h):
    "Second colour above height z, a clean edge without extra geometry"
    nt=m.node_tree; p=nt.nodes['Principled BSDF']; N=nt.nodes.new; l=nt.links.new; old=p.inputs['Base Color'].links[0].from_socket; t=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=z; k=N('ShaderNodeMix'); k.data_type='RGBA'; k.inputs[7].default_value=(*srgb(h),1)
    l(t.outputs['Object'],x.inputs[0]); l(x.outputs[2],g.inputs[0]); l(g.outputs[0],k.inputs[0]); l(old,k.inputs[6]); l(k.outputs[2],p.inputs['Base Color'])
def post(o,f,relax=0,level=1,over=None,gap=.006):
    "Fine folds after the cloth is subdivided"
    th=[m.thickness for m in o.modifiers if m.type=='SOLIDIFY']; [o.modifiers.remove(m) for m in list(o.modifiers)]; x=o.modifiers.new('s','SUBSURF'); x.levels=level
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; P=co(me)
    if relax: e,d=adj(len(P),[tuple(p.vertices) for p in me.polygons]); b=np.zeros(len(P),bool); P=lap(P,e,d,relax,.5,d<4)
    if over:
        for i,p in enumerate(P):
            q,nn,_,_=over.find_nearest(Vector(p)); g=(Vector(p)-q).dot(nn)
            if g<gap: P[i]=np.array(Vector(p)+nn*(gap-g))
        if relax: P=lap(P,e,d,2,.5,d<4)
    if relax: setco(me,P)
    setco(me,P+nor(me)*f(P)[:,None]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if th: a=o.modifiers.new('tolshchina','SOLIDIFY'); a.thickness=th[0]; a.offset=1
    return o
def boot(n,body,s,m,sole,off=.008,top=.16):
    "Boot as nested outlines of the foot, so toes never show"
    P=co(body.data); P=P[(P[:,0]*s>0)&(P[:,2]<top+.02)]; k=40; th=np.arange(k)*6.28318/k; U=np.c_[np.cos(th),np.sin(th)]; c0=P[P[:,2]<.05][:,:2].mean(0); zs=[-.004,.012,.024,.036,.048,.060,.074,.090,.108,.128,top]; R=[]
    for z in zs: R.append((( P[P[:,2]>=z-.008][:,:2]-c0)@U.T).max(0)+off+(.004 if z>.13 else 0))
    R=np.array(R)
    for _ in range(2): R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
    def line(r):
        a=[]
        for i in range(k): M=np.array([U[i],U[(i+1)%k]]); a.append(c0+np.linalg.solve(M,np.array([r[i],r[(i+1)%k]])))
        a=np.array(a)
        for _ in range(3): a=(np.roll(a,1,0)+2*a+np.roll(a,-1,0))/4
        return a
    L=[line(r) for r in R]; q=lambda j:[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for i in range(k)]
    o=obj(n,[(*p,z) for r,z in zip(L,zs) for p in r],[f for j in range(len(zs)-1) for f in q(j)],m,sub=1,solid=.004)
    b=L[0]; g=lambda e:[c0+(p-c0)*(1+e/np.linalg.norm(p-c0)) for p in b]; ls=[(-.024,.002),(-.022,.008),(.006,.010),(.013,.008),(.014,-.004)]
    obj(n+'_podoshva',[(*p,z) for z,e in ls for p in g(e)],[f for j in range(4) for f in q(j)]+[tuple(range(k))[::-1],tuple(range(4*k,5*k))],sole); return o
