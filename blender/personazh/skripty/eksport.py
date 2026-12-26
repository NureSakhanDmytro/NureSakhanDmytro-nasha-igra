# Export to Unreal in centimetres. -- test : only the soles with several axis settings
import bpy,sys
from mathutils import Matrix
B=__import__('os').path.dirname(bpy.data.filepath).replace('\\','/')+'/'; WHO=B.rstrip('/').rsplit('/',1)[1].capitalize(); sc=bpy.context.scene; arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); arm.animation_data_clear()
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.01; M=Matrix.Scale(100,4)
ob=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm]
for o in ob: o.data.transform(M@o.matrix_world); o.matrix_parent_inverse.identity(); o.matrix_basis.identity()
arm.data.transform(M@arm.matrix_world); arm.matrix_basis.identity(); arm.name='root'; bpy.context.view_layer.update()
def root(deg):      # the hero's root bone is turned 90 degrees, the crew must have the same one
    R=Matrix.Rotation(__import__('math').radians(deg),4,'X'); arm.data.transform(R.inverted()@arm.matrix_basis); arm.matrix_basis=R
    for o in ob: o.matrix_parent_inverse=R.inverted()
    bpy.context.view_layer.update()
def group(name,cond,fwd,up,bake=False):
    bpy.ops.object.select_all(action='DESELECT'); c=[]
    for n in [n for n in ob if cond(n.name)]: d=n.copy(); d.data=n.data.copy(); sc.collection.objects.link(d); d.hide_viewport=False; d.hide_set(False); c.append(d); d.select_set(True)
    bpy.context.view_layer.objects.active=c[0]
    if len(c)>1: bpy.ops.object.join()
    j=bpy.context.object; j.name=name; bpy.ops.object.select_all(action='DESELECT'); arm.hide_set(False); j.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=B+f'fbx/{name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',colors_type='LINEAR',use_armature_deform_only=True,armature_nodetype='NULL',axis_forward=fwd,axis_up=up,bake_space_transform=bake); print('GROUP',name,[round(x,1) for x in j.dimensions]); bpy.data.objects.remove(j)
__import__('os').makedirs(B+'fbx',exist_ok=True)
if __name__=='__main__':
    if 'test' in sys.argv:
        for k,d in enumerate((90,-90)): root(d); group(f'T{k}',lambda n:'podoshva' in n,'-Z','Y')
    else:
        f,u='-Z','Y'; root(-90 if 'minus' in sys.argv else 90); warm=lambda n:'teplaya' in n
        group('SK_'+WHO,lambda n:not warm(n),f,u); group('SK_'+WHO+'_teplaya_kurtka',warm,f,u)
