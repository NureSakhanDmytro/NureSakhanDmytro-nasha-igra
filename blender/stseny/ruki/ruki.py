"""Руки героя, которые держат фотографию в первой сцене (Г-7).

Берёт кисти и рукава кремового свитера из geroy.blend (сам файл не меняет), сгибает пальцы вокруг фотографии,
запекает процедурные материалы в текстуры и сохраняет модель для Unreal: python -I ruki.py <папка>
Нужны Blender 5.3 как модуль bpy и numpy. Оси фотографии: X вправо, Y вверх, Z к глазам, начало в её середине.
"""
import bpy, math, sys, os
import numpy as np
from mathutils import Matrix, Vector
K=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))+os.sep; OUT=os.path.join(os.path.abspath(sys.argv[-1]),'')
bpy.ops.wm.open_mainfile(filepath=K+'personazh/geroy/geroy.blend',use_scripts=False)
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name not in {'Telo_kist_L','Sviter_1_rukav_L'}: bpy.data.objects.remove(o)
H=bpy.data.objects['Telo_kist_L']; S=bpy.data.objects['Sviter_1_rukav_L']
def co(o,key=None):
    d=o.data.shape_keys.key_blocks[key].data if key else o.data.vertices
    a=np.empty(len(d)*3); d.foreach_get('co',a); M=np.array(o.matrix_world); return a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
hv=co(H,'Basis'); sv=co(S)
for o in (H,S):
    o.shape_key_clear() if o.data.shape_keys else None
    o.modifiers.clear(); o.parent=None; o.matrix_world=Matrix()
n=lambda v:v/np.linalg.norm(v); A=lambda *a:np.array(a,float)
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def rot(ax,deg): return np.array(Matrix.Rotation(math.radians(deg),3,Vector(ax)))
# суставы в исходной позе (y,z); x берём из середины кисти рядом
def sust(y,z,r=.006):
    m=(abs(hv[:,1]-y)<r)&(abs(hv[:,2]-z)<r); return A((hv[m,0].min()+hv[m,0].max())/2,y,z)
PAL={'uk':((-.133,.796),(-.178,.747)),'sr':((-.1145,.791),(-.155,.723)),'bz':((-.097,.79),(-.1226,.719)),'mz':((-.079,.793),(-.073,.728))}
ch={}
for k,(a,b) in PAL.items():
    a,b=A(*a),A(*b); ch[k]=[sust(*(a+(b-a)*t)) for t in (-.08,.42,.72,.97)]
ch['bp']=[sust(-.112,.856),sust(-.143,.849),sust(-.168,.829),sust(-.187,.811,.004)]
ZAP=A(.366,-.095,.87)
F=n(ch['sr'][0]-ZAP); T=n(A(0,-1,0)-F*(-F[1])); P=np.cross(F,T)          # пальцы, большой палец, ладонь
if P[0]>0: P=-P
def otr(p,a,b): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1)
imena=list(ch); dist=np.stack([np.min([otr(hv,ch[k][i],ch[k][i+1]) for i in range(3)],0) for k in imena],1); kto=dist.argmin(1)
def kist(poza):
    """poza: палец -> (сгиб у ладони, середина, кончик, в сторону)"""
    out=hv.copy()
    for j,k in enumerate(imena):
        q=ch[k]; m=kto==j; p=hv[m]; sgib,sb=(poza[k][:3],poza[k][3]) if k!='bp' else ([0]*3,0)
        d=n(q[3]-q[0]); os=n(np.cross(d,P)) if k!='bp' else P
        W=[np.eye(3)]; O=[q[0]]; R=np.eye(3); tr=lambda x:x
        L=[np.linalg.norm(q[i+1]-q[i]) for i in range(3)]; res=p.copy(); pos=q[0]
        pred=p.copy()
        for i in range(3):
            # вращение всей оставшейся цепочки вокруг сустава i, вес плавно растёт на самом суставе
            u=n(q[i+1]-q[max(i-1,0)]) if i else d
            s=(p-q[i])@u; w=sm(s/(.018 if i==0 else .011)+.5)
            if k=='bp' and i==0: w=sm(s/.035+.35)
            R0=R; ax=os; Rl=rot(R0@ax,sgib[i])
            if k=='bp': a=poza['bp'][i]; Rl=rot(R0@n(np.cross(T,P)),a[0])@rot(R0@n(np.cross(T,F)),a[1])
            elif i==0 and sb: Rl=Rl@rot(P,sb)
            c=pos; res2=(pred-c)@Rl.T+c; 
            pred=pred+(res2-pred)*w[:,None]
            qn=[((x-c)@Rl.T+c) for x in qcur] if i else [((x-c)@Rl.T+c) for x in q]
            qcur=qn; R=Rl@R0; pos=qcur[i+1]
        out[m]=pred
    # сгладить границы между пальцами
    return out
import json
# Хват. Сгибы пальцев в градусах, точки в метрах в осях фотографии
CFG={"L": {"poza": {"uk": [16, 16, 10, -3], "sr": [20, 20, 11, 0], "bz": [26, 26, 14, 5], "mz": [32, 32, 18, 13], "bp": [[-8, 12], [-2, 6], [-4, 4]]}, 
  "palcy": [0.34, 0.84, -0.6], "bolshoy": [-0.75, 0.5], "zahvat_lokalno": [0.12, 0.03, 0.02], "konchik": [-0.066, -0.022], "lokot": [-0.2, -0.38, 0.14], "povorot": 1.5}, 
 "R": {"konchik": [-0.065, -0.03], 
  "palcy": [0.38, 0.8, -0.58]}}
e=np.array([list(x.vertices) for x in H.data.edges])
def sgladit(new,it=12):
    gr=np.zeros(len(hv),bool); d=kto[e[:,0]]!=kto[e[:,1]]; gr[e[d].ravel()]=True
    for _ in range(4): gr2=gr.copy(); z=gr[e[:,0]]|gr[e[:,1]]; gr2[e[z].ravel()]=True; gr=gr2
    dl=new-hv
    for _ in range(it):
        s=np.zeros_like(dl); c=np.zeros(len(dl)); np.add.at(s,e[:,0],dl[e[:,1]]); np.add.at(s,e[:,1],dl[e[:,0]]); np.add.at(c,e[:,0],1); np.add.at(c,e[:,1],1)
        dl[gr]=(s/c[:,None])[gr]
    return hv+dl
def ruka(zn,c):
    """zn 1 левая, -1 правая (зеркало). Готовые точки в осях фотографии: X вправо, Y вверх, Z к глазам, метры"""
    sg=1 if np.dot(np.cross(F,T),P)>0 else -1; poza=c['poza']; pal=kto!=imena.index('bp'); q=ch['bp']; kon=~pal&((hv-q[3])@n(q[3]-q[2])>-.03)
    tp=A(*c['zahvat_lokalno']); base=ZAP+F*tp[0]+T*tp[1]+P*tp[2]; v0=kist(poza); tx,ty=c['konchik']
    na_foto=lambda v:(np.abs(v[:,0])<.0725)&(np.abs(v[:,1])<.0725)
    Fn=n(A(*c['palcy']))
    def stoyka(tz):
        # подушечка большого пальца в точке konchik, остальные касаются фотографии сзади
        Tn=A(*c['bolshoy'][:2],tz); Tn=n(Tn-Fn*(Fn@Tn)); R=np.stack([Fn,Tn,np.cross(Fn,Tn)*sg],1)@np.stack([F,T,P],1).T
        v=(v0-base)@R.T; t=v[kon].mean(0); d=A(tx-t[0],ty-t[1],0); v=v+d; d[2]=-.0012-v[na_foto(v)&pal,2].max(); v[:,2]+=d[2]
        m=na_foto(v)&~pal; return R,d,(v[m,2].min() if m.any() else 1)
    lok=A(*c['lokot']); d0=n(ZAP-A(.322,-.01,1.105)); best=None
    for o in range(-30,21,5):
        for inn in range(5,41,5):
            poza['bp'][0]=[o,inn]; v0=kist(poza)
            for tz in np.linspace(.2,2.4,23):
                R,d,zz=stoyka(tz)
                if zz>.9: continue
                zp=(ZAP-base)@R.T+d; d1=n(zp-lok); an=math.degrees(math.acos(np.clip((R@d0)@d1,-1,1)))
                cena=abs(zz-.0003)*1e3*3+max(0,an-15)*.25+abs(o-20)*.15+abs(inn-20)*.1+abs(tz-c['povorot'])*6
                if best is None or cena<best[0]: best=(cena,o,inn,tz,zz,an)
    print('prizhat',np.round(best,4)); _,o,inn,tz,_,_=best; poza['bp'][0]=[o,inn]; v0=kist(poza); R,mesto,_=stoyka(tz)
    f=lambda v:(v-base)@R.T+mesto; z=f(ZAP[None])[0]; a=tz; v=f(v0); m=na_foto(v)&~pal
    lok=A(*c['lokot']); d1=n(z-lok)
    print('bolshoy',round(a,1),'mesto',mesto.round(4),'na foto',m.sum(),(na_foto(v)&pal).sum())
    hh=sgladit(kist(poza)); w_=f(hh); q=na_foto(w_); print('bolshoy konchik',f(kist(poza))[~pal].max(0).round(3),f(kist(poza))[~pal].min(0).round(3)); (q&~pal).any() and print('skvoz foto, mm',round(1000*w_[q&pal,2].max(),2),round(1000*w_[q&~pal,2].min(),2))
    z=f(ZAP[None])[0]; lok=A(*c['lokot']); d0=n(ZAP-A(.322,-.01,1.105)); d1=n(z-lok)
    # предплечье поворачиваем к локтю самым коротким поворотом от кисти
    dr=R@d0; ax=np.cross(dr,d1); an=math.degrees(math.atan2(np.linalg.norm(ax),dr@d1)); Rp=rot(n(ax),an)@R; print('zapyastye sgib',round(an,1))
    g=lambda v:(v-ZAP)@Rp.T+z
    t=(hv-ZAP)@(-d0); w=sm(t/.05+.35)[:,None]; h=f(hh)*(1-w)+g(hh)*w
    s=g(sv)
    if zn<0: h=h*A(-1,1,1); s=s*A(-1,1,1)
    return h,s
def obj(src,name,v,mirror,keep=None):
    o=src.copy(); o.data=src.data.copy(); o.name=name; sc.collection.objects.link(o); o.data.vertices.foreach_set('co',v.ravel())
    if mirror: o.data.flip_normals()
    o.data.update(); o.hide_render=False; o.hide_viewport=False; return o
OBJ=[]
for zn,im in ((1,'L'),(-1,'R')):
    c=json.loads(json.dumps(CFG['L'] if zn>0 else {**CFG['L'],**CFG['R']}))
    h,s=ruka(zn,c); OBJ+=[obj(H,'Kist_'+im,h,zn<0),obj(S,'Rukav_'+im,s,zn<0)]
H.hide_render=S.hide_render=True
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); tr=[BVHTree.FromObject(OBJ[i],dg) for i in (0,2)]; 0 or print('skvoz druguyu ruku',len(tr[0].overlap(tr[1])))
import time; t0=time.time(); TEX=2048
src_=open(K+'personazh/skripty/v_unreal.py').read()
exec(src_[src_.index('def izluch('):src_.index('def zapech(')].replace('print("ZAP','0 or print("ZAP'))
import bmesh
# за локтем рукав не виден: отрезаем, остальное в оси части Ruki (X к глазам, Y влево после ввоза, Z вверх)
pary=[]
for i,o in enumerate(OBJ):
    zn=1 if i<2 else -1; bm=bmesh.new(); bm.from_mesh(o.data)
    if i%2: bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.y<-.33 or v.co.z>.27)],context='VERTS')
    bm.to_mesh(o.data); bm.free()
    n_=o.copy(); n_.data=o.data.copy(); n_.name='niz_'+o.name; sc.collection.objects.link(n_)
    m=n_.modifiers.new('d','DECIMATE'); m.ratio=.45 if i%2==0 else .3; m.use_collapse_triangulate=True
    bpy.context.view_layer.objects.active=n_; [x.select_set(False) for x in sc.objects]; n_.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); pary.append((o,n_))
mt=bpy.data.materials.new('MI_Ruki_foto'); mt.use_nodes=True
for h,n_ in pary:
    n_.data.materials.clear(); n_.data.materials.append(mt); n_.data.polygons.foreach_set('material_index',np.zeros(len(n_.data.polygons),int)); n_.data.polygons.foreach_set('use_smooth',np.ones(len(n_.data.polygons),bool)); n_.data.uv_layers.new(name='UVMap')
[x.select_set(False) for x in sc.objects]; [n_.select_set(True) for _,n_ in pary]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=.003); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
te=mt.node_tree.nodes.new('ShaderNodeTexImage'); mt.node_tree.nodes.active=te
sc.render.engine='CYCLES'; sc.cycles.samples=4; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.0015; b.max_ray_distance=.004; b.margin=0
mats={m for h,_ in pary for m in h.data.materials if m}; H.hide_render=S.hide_render=True; IM={}
for chto,suf in (('cvet','D'),('normal','N'),('orm','ORM')):
    im=bpy.data.images.new('T_Ruki_foto_'+suf,TEX,TEX,alpha=True); im.colorspace_settings.name='sRGB' if suf=='D' else 'Non-Color'; im.generated_color=(.5,.5,1,0) if suf=='N' else (0,0,0,0); te.image=im; IM[suf]=im
    for m in mats: izluch(m,chto)
    for h,n_ in pary:
        [x.select_set(False) for x in sc.objects]; h.select_set(True); n_.select_set(True); bpy.context.view_layer.objects.active=n_; bpy.ops.object.bake(type='NORMAL' if suf=='N' else 'EMIT',use_clear=False)
    zalit(im); im.filepath_raw=OUT+im.name+'.png'; im.file_format='PNG'; im.save(); print(suf,round(time.time()-t0))
for h,_ in pary: bpy.data.objects.remove(h)
[x.select_set(False) for x in sc.objects]; [n_.select_set(True) for _,n_ in pary]; bpy.context.view_layer.objects.active=pary[0][1]; bpy.ops.object.join(); o=bpy.context.object; o.name='SM_Ruki_foto'
a=co(o); bpy.data.objects.remove(H); bpy.data.objects.remove(S)
o.data.vertices.foreach_set('co',a[:,[2,0,1]].ravel()); o.data.update()
mt.node_tree.nodes.remove(te)
bpy.ops.export_scene.fbx(filepath=OUT+'SM_Ruki_foto.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,bake_anim=False)
p=a[:,[2,0,1]]*100*A(1,-1,1); print('TRI',len(o.data.polygons),'UE min',p.min(0).round(1),'max',p.max(0).round(1),round(time.time()-t0))
