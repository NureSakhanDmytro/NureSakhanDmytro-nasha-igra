# Puts a crew member on the hero's skeleton: legs moved to the hero's stance, weights from the hero's body, export for Unreal
import sys; exec(open(__file__.replace('\\','/').rsplit('/',1)[0]+'/telo.py',encoding='utf8').read())
from mathutils.interpolate import poly_3d_calc
WHO='Povar'; HERO=next(p for p in(B+'../personazh/geroy_bez_litsa.blend',B+'geroy/geroy_bez_litsa.blend') if __import__('os').path.exists(p)); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
parts=['Telo_tors','Telo_nogi','Telo_ruka_L','Telo_ruka_R','Telo_stupnya_L','Telo_stupnya_R','Telo_golova','Telo_kist_L','Telo_kist_R']
mine=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(WHO)]
with bpy.data.libraries.load(HERO,link=False) as (a,b): b.objects=['Geroy']+parts; b.actions=['A_Stoit','A_Idet']
arm=b.objects[0]; [sc.collection.objects.link(o) for o in b.objects]; arm.hide_viewport=False; bpy.context.view_layer.update()
BN=[x.name for x in arm.data.bones]; bi={n:i for i,n in enumerate(BN)}
V=[];F=[];W=[]
for o in b.objects[1:]:
    k=len(V); g=[bi.get(x.name) for x in o.vertex_groups]
    for v in o.data.vertices:
        V.append(o.matrix_world@v.co); w=np.zeros(len(BN))
        for x in v.groups:
            if g[x.group] is not None: w[g[x.group]]+=x.weight
        W.append(w/max(w.sum(),1e-9))
    F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]
tree=BVHTree.FromPolygons(V,F); W=np.array(W)
def stance(P):
    P=P.copy(); x,y,z=P.T; s=np.sign(x); m=sm(np.abs(x),0,.05); low=(np.abs(x)<.30)|(z<.55)
    dx=np.interp(-z,[-.95,-.49,-.10,0],[0,.014,.040,.040])*m*low; dy=np.interp(-z,[-.95,-.49,-.10],[0,.010,.030])*low
    P[:,0]-=s*dx; P[:,1]-=dy; f=(1-sm(P[:,2],.12,.24))*math.radians(13)*(-s)      # feet point forward
    cx=s*.15; cy=.03; X=P[:,0]-cx; Y=P[:,1]-cy; c,n=np.cos(f),np.sin(f); P[:,0]=cx+X*c-Y*n; P[:,1]=cy+X*n+Y*c; return P
def weights(P,o):
    R=np.zeros((len(P),len(BN)))
    if any(k in o.name for k in('volosy','usy','glaz')): R[:,bi['head']]=1; return R
    if 'podoshva' in o.name:
        s='l' if o.location.x+P[:,0].mean()>0 else 'r'; t=sm(-P[:,1],.075,.115); R[:,bi['foot_'+s]]=1-t; R[:,bi['ball_'+s]]=t; return R
    if 'cherpak' in o.name: R[:,bi['pelvis']]=1; return R
    for i,p in enumerate(P):
        q,n,f,_=tree.find_nearest(Vector(p)); vs=F[f]; k=poly_3d_calc([V[j] for j in vs],q); R[i]=sum(a*W[j] for a,j in zip(k,vs))
    if any(x in o.name for x in('fartuk','polotentse','bant')):       # the apron follows the hips and only partly the thighs
        t=1-sm(P[:,2],.80,1.0); lg=[bi['thigh_l'],bi['thigh_r']]; l=sm(P[:,0],-.16,.16); k=.55*t; R=R*(P[:,2]>1.0)[:,None]; m=P[:,2]<=1.0; R[m]=0; R[m,bi['pelvis']]=1-k[m]; R[m,lg[0]]=k[m]*l[m]; R[m,lg[1]]=k[m]*(1-l[m])
    if any(x in o.name for x in('teplaya','kurtka','bryuki')):
        e,d=adj(len(P),[tuple(p.vertices) for p in o.data.polygons]); R=lap(R,e,d,6)
    for i in np.where(R.sum(1)<1e-6)[0]: R[i,bi['spine_02']]=1
    return R/R.sum(1)[:,None]
out=[]
for o in mine:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); P=np.array([o.matrix_world@v.co for v in me.vertices])
    n=bpy.data.objects.new(o.name.replace(WHO,'SK_'+WHO,1),me); 
    if o.name==WHO+'_teplaya_kurtka': # the white shoulders become a separate material
        bm=__import__('bmesh').new(); bm.from_mesh(me); __import__('bmesh').ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,1.19-o.matrix_world.translation.z*0),plane_no=(0,0,1)); 
        for f in bm.faces: f.material_index=int(f.calc_center_median().z>1.19)
        bm.to_mesh(me); bm.free(); me.materials.append(mat('Teplaya_kurtka_belaya','#e4e2da',.75)); P=np.array([o.matrix_world@v.co for v in me.vertices])
    if 'glaz' in o.name:
        L=co(me); r=np.hypot(L[:,0],L[:,2]); ca=me.color_attributes.new('Cvet','FLOAT_COLOR','POINT'); C=np.where((r<.0024)[:,None],.004,np.where((r<.0060)[:,None],srgb('#5a6b63'),(.62,.56,.52))); C=np.where(((r<.0062)&(r>.0053))[:,None],np.array(srgb('#5a6b63'))*.4,C); ca.data.foreach_set('color',np.c_[C,np.ones(len(C))].ravel()); print('EYE rings',np.round(np.unique(np.round(r[L[:,1]<0],4))[:12],4))
    Q=stance(P); setco(me,Q); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); sc.collection.objects.link(n); R=weights(Q,n)
    gs=[n.vertex_groups.new(name=x) for x in BN]
    for i in range(len(Q)):
        t=np.argsort(R[i])[-4:]; q=R[i][t].sum()
        for j in t:
            if R[i][j]>.004: gs[j].add([i],float(R[i][j]/q),'REPLACE')
    n.parent=arm; m=n.modifiers.new('Skelet','ARMATURE'); m.object=arm; out.append((o,n))
for o in b.objects[1:]: bpy.data.objects.remove(o)
for o,n in out: nm=n.name; bpy.data.objects.remove(o); n.name=nm
bpy.ops.wm.save_as_mainfile(filepath=B+'povar_skelet.blend')
def group(name,cond):
    bpy.ops.object.select_all(action='DESELECT'); L=[n for _,n in out if cond(n.name)]; c=[]
    for n in L: d=n.copy(); d.data=n.data.copy(); sc.collection.objects.link(d); c.append(d); d.select_set(True)
    bpy.context.view_layer.objects.active=c[0]
    if len(c)>1: bpy.ops.object.join()
    j=bpy.context.object; j.name=name; nt=sum(len(p.vertices)-2 for p in j.data.polygons); print('GROUP',name,'tris',nt,[m.name for m in j.data.materials])
    bpy.ops.object.select_all(action='DESELECT'); j.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=B+f'fbx/{name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',colors_type='LINEAR',use_armature_deform_only=True,armature_nodetype='NULL'); bpy.data.objects.remove(j)
arm.name='root'; import os; os.makedirs(B+'fbx',exist_ok=True)
warm=lambda n:'teplaya' in n
group('SK_Povar',lambda n:not warm(n)); group('SK_Povar_teplaya_kurtka',warm)
# check: walk pose
arm.animation_data_create(); act=bpy.data.actions['A_Idet']; arm.animation_data.action=act
if hasattr(arm.animation_data,'action_slot') and act.slots: arm.animation_data.action_slot=act.slots[0]
setup(560,760)
for n in[n for _,n in out]: n.hide_render=warm(n.name)
r=[]
for i,(f,p) in enumerate(((0,(-3.2,-3.2,1.2)),(10,(-3.2,-3.2,1.2)),(31,(3.2,-3.2,1.6)),(10,(0,4.6,1.4)))): sc.frame_set(f); shot(f's{i}.png',p,(0,0,.87),88); r.append(f's{i}.png')
sheet(r,'skelet.png',4)
