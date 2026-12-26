# Saves a copy without interface data, so that no folders of this computer get into the public file. -- FROM TO
import bpy,sys,os; me=os.path.basename(os.path.expanduser('~')).encode()
a,b=sys.argv[-2:]; bpy.ops.wm.open_mainfile(filepath=a,load_ui=False,use_scripts=False)
S=set(bpy.data.scenes)|set(bpy.data.objects)|set(bpy.data.collections)|set(bpy.data.actions)
bpy.data.libraries.write(b+'.raw',S,path_remap='NONE',fake_user=False,compress=False); d=open(b+'.raw','rb').read(); print('HITS',d.count(me),d.count(b'Users'))
bpy.data.libraries.write(b,S,path_remap='NONE',fake_user=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=b,use_scripts=False); print('REOPEN',len(bpy.data.scenes),len(bpy.context.scene.objects),bpy.context.scene.name,len(bpy.data.materials))
