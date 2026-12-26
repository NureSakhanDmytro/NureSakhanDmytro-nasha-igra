import sys; exec(open(__file__.replace('\\','/').rsplit('/',1)[0]+'/lib.py',encoding='utf8').read())
k=sys.argv[-1]; setup(620,760); z=1.60
TC=bpy.data.collections['Teplaya_kurtka']; TC.hide_render='kurtka' not in k
if 'kurtka' in k:
    for o in bpy.data.objects:
        if o.get('pod_kurtkoy'): o.hide_render=True
    for o in bpy.data.objects:
        if any(x in o.name for x in('fartuk','lyamka','bant','polotentse','cherpak',WHO+'_vorotnik','manzhet_')): o.hide_render=not o.name.startswith(WHO+'_teplaya')
if k=='odezhda':     # work clothes and the warm jacket without the person
    tc=set(TC.all_objects); rab=lambda o:o not in tc and not any(x in o.name for x in('telo','glaz','volosy','usy','boroda','brovi')); r=[]
    for n,f in(('o1',rab),('o2',lambda o:o in tc)):
        TC.hide_render=n=='o1'
        for o in bpy.data.objects:
            if o.type=='MESH': o.hide_render=not f(o)
        for i,p in enumerate(((0,-4.6,1.1),(0,4.6,1.1))): shot(f'{n}{i}.png',p,(0,0,.87),88); r.append(f'{n}{i}.png')
    sheet(r,'odezhda.png',4)
elif k=='lico':
    for n,p in(('l1',(0,-1.5,z)),('l2',(-1.06,-1.06,z)),('l3',(-1.5,0,z))): shot(n+'.png',p,(0,-.05,z-.02),105)
    sheet(['l1.png','l2.png','l3.png'],'lico.png',3)
elif k in('igra','igra_kurtka'):
    for i in range(4):
        a=math.radians(20+90*i); d=5.2; shot(f'{k}{i}.png',(math.sin(a)*d*.866,-math.cos(a)*d*.866,.9+d*.5),(0,0,.86),88)
    sheet([f'{k}{i}.png' for i in range(4)],k+'.png',4)
else:
    for n,p in(('p1',(0,-4.6,1.1)),('p2',(-3.4,-3.1,1.1)),('p3',(0,4.6,1.1))): shot(k+n+'.png',p,(0,0,.87),88)
    sheet([k+x for x in('p1.png','p2.png','p3.png')],k+'.png',3)
