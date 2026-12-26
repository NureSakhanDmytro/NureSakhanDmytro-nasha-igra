# Everyone next to the hero, standing. Needs <name>_skelet.blend of each person. Writes kartinki/ekipazh.png and ekipazh_igra.png
import bpy,os; exec(open(__file__.replace('\\','/').rsplit('/',1)[0]+'/lib.py',encoding='utf8').read().replace("os.makedirs(B+'kartinki',exist_ok=True)","os.getcwd()"))
B=P; sc=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
ROST=dict(dizelist=.97,administrator=1.04,mekhanik=1.0,povar=1.0,uchenyy_1=1.0,uchenyy_2=.95,uchenyy_3=1.05)      # height in the game
kto=['dizelist','mekhanik','povar','geroy','administrator','uchenyy_1','uchenyy_2','uchenyy_3']; kto=[k for k in kto if k=='geroy' or os.path.exists(P+f'{k}/{k}_skelet.blend')]; act=None
for i,k in enumerate(kto):
    f=P+('geroy.blend' if k=='geroy' else f'{k}/{k}_skelet.blend')
    with bpy.data.libraries.load(f,link=False) as(a,b): b.objects=a.objects; b.actions=[x for x in a.actions if x=='A_Stoit']
    act=act or b.actions[0]; ob=[o for o in b.objects if o and o.type in('MESH','ARMATURE')]; arm=next(o for o in ob if o.type=='ARMATURE')
    for o in ob:
        hid=o.hide_render; sc.collection.objects.link(o); o.hide_render=hid or 'teplaya' in o.name
    arm.animation_data_create(); arm.animation_data.action=act
    if hasattr(arm.animation_data,'action_slot') and act.slots: arm.animation_data.action_slot=act.slots[0]
    e=bpy.data.objects.new('m_'+k,None); sc.collection.objects.link(e); e.location=((i-(len(kto)-1)/2)*.92,0,0); e.scale=(ROST.get(k,1),)*3
    for o in ob:
        if o.parent is None or o.parent not in ob: o.parent=e
    print(k,len(ob),[o.name for o in ob if o.parent==e][:4])
sc.frame_set(1); c=setup(1900,700)
for l in [o for o in bpy.data.objects if o.type=='LIGHT']:
    l.data.energy*=3.2; l.data.size*=2.5; l.location*=1.5
os.makedirs(P+'kartinki',exist_ok=True); shot('ekipazh.png',(0,-11,1.3),(0,0,.88),52); shot('ekipazh_igra.png',(-3.2,-8.2,6.0),(0,0,.75),46)
