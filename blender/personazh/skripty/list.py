exec(open(__file__.replace('\\','/').rsplit('/',1)[0]+'/lib.py',encoding='utf8').read())
bpy.context.scene.view_settings.view_transform='Standard'; import numpy as np
def ld(n): i=bpy.data.images.load(B+'kartinki/'+n); return np.array(i.pixels[:]).reshape(i.size[1],i.size[0],4)
a=[ld(n) for n in('lico.png','rost.png','kurtka.png')]; r=np.concatenate(a[::-1],0); o=bpy.data.images.new('l',r.shape[1],r.shape[0]); o.pixels=r.ravel().tolist(); o.filepath_raw=B+'kartinki/'+WHO.lower()+'.png'; o.file_format='PNG'; o.save()
