"""Для каждой вершины одежды: из какой она вещи.
blender -b --factory-startup -P skripty/tkan_veshchi.py -- ПАПКА Vrach_1 vrach_1/likarka"""
import bpy,numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; A=sys.argv[sys.argv.index('--')+1:]; I=os.path.abspath(A[0])+'/'
for n,f in zip(A[1::2],A[2::2]):
    bpy.ops.wm.open_mainfile(filepath=B+f+'.blend'); arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); KM=arm.scale.x*100
    ob=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
    for o in ob:
        o.hide_viewport=False
        for m in o.modifiers:
            if m.type=='ARMATURE': m.show_viewport=False
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T=[]; Z=[]
    for o in ob:
        e=o.evaluated_get(dg); me=e.to_mesh(); V=np.array([v.co[:] for v in me.vertices])*KM
        if len(me.polygons)==0: continue
        T.append((o.name,BVHTree.FromPolygons([Vector(v) for v in V],[p.vertices[:] for p in me.polygons]))); Z.append((V[:,2].min(),V[:,2].max())); e.to_mesh_clear()
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=I+'SK_'+n+'.fbx'); o=next(x for x in bpy.data.objects if x not in old and x.type=='MESH')
    P=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); P*=100 if abs(P).max()<5 else 1
    od=next(i for i,m in enumerate(o.data.materials) if 'odezhda' in m.name); vi=np.unique([v for p in o.data.polygons if p.material_index==od for v in p.vertices])
    K=np.full(len(P),-1); D=np.zeros(len(P))
    for i in vi:
        b=(9e9,-1)
        for k,(nm,t) in enumerate(T):
            d=t.find_nearest(Vector(P[i]),b[0]+1e-6 if b[0]<9e8 else 1e6)[3]
            if d is not None and d<b[0]: b=(d,k)
        D[i],K[i]=b
    np.savez(I+n+'_klas.npz',K=K,P=P,names=np.array([t[0] for t in T])); print('KL',n,KM,'vidhylennya',np.median(D[vi]).round(2),np.percentile(D[vi],98).round(2))
    for k in np.unique(K[vi]):
        q=P[K==k]; print('   ',T[k][0],len(q),q.min(0).round(),q.max(0).round())
