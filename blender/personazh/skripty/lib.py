import bpy,math
from mathutils import Vector
_d=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace('\\','/')
P=_d.rsplit('/',1)[0]+'/'                                                                  # blender/personazh
B=(__import__('os').path.dirname(bpy.data.filepath).replace('\\','/') or _d)+'/'           # folder of the person who is open
WHO=B.rstrip('/').rsplit('/',1)[1].capitalize(); __import__('os').makedirs(B+'kartinki',exist_ok=True)
def setup(w=700,h=700,bg=(.02,.03,.047)):
    sc=bpy.context.scene; ids=[e.identifier for e in sc.render.bl_rna.properties['engine'].enum_items]; sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in ids else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.eevee.taa_render_samples=24; wo=bpy.data.worlds.new('fon'); sc.world=wo; wo.use_nodes=True; b=wo.node_tree.nodes['Background']; b.inputs[0].default_value=(*bg,1); b.inputs[1].default_value=2
    for n,loc,e,s,c in(('klyuch',(-1.6,-2.4,2.9),125,1.2,(1,.95,.88)),('zapol',(2.2,-1.8,1.8),45,1.8,(.75,.85,1)),('kontur',(.8,2.4,2.8),80,1,(.8,.9,1))):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,1.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    c=bpy.data.objects.new('kam',bpy.data.cameras.new('kam')); sc.collection.objects.link(c); sc.camera=c; return c
def shot(n,p,t,lens=85):
    sc=bpy.context.scene; c=sc.camera; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; sc.render.filepath=B+'kartinki/'+n; bpy.ops.render.render(write_still=True)
def sheet(names,out,cols):
    import numpy as np
    ims=[bpy.data.images.load(B+'kartinki/'+n,check_existing=False) for n in names]; a=[np.array(i.pixels[:]).reshape(i.size[1],i.size[0],4) for i in ims]
    while len(a)%cols: a.append(np.zeros_like(a[0]))
    r=np.concatenate([np.concatenate(a[k:k+cols],1) for k in range(0,len(a),cols)][::-1],0); o=bpy.data.images.new('l',r.shape[1],r.shape[0]); o.pixels=r.ravel().tolist(); o.filepath_raw=B+'kartinki/'+out; o.file_format='PNG'; o.save(); [__import__('os').remove(B+'kartinki/'+n) for n in names]      # single frames are not needed any more
