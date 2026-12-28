# Картинки чайки для просмотра. Запускается из chayka.py: ... -P blender/chayki/chayka.py -- foto ПАПКА [имя,имя]
F_OUT = ARG[ARG.index('foto')+1]; os.makedirs(F_OUT, exist_ok=True); TOLKO = ARG[ARG.index('foto')+2].split(',') if len(ARG) > ARG.index('foto')+2 else None
def mat(n, c, r=.6, m=0):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; return x
def predmet(V, F, m):
    x = bpy.data.meshes.new('p'); x.from_pydata([tuple(v) for v in V], [], F); x.materials.append(m)
    for p in x.polygons: p.use_smooth = True
    o = bpy.data.objects.new('p', x); bpy.context.collection.objects.link(o); return o
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.render.resolution_percentage = int(os.environ.get('RAZMER', 100)); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.34, .45, .56, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
su = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); su.data.energy = 3.2; su.data.angle = .06; su.data.color = (1, .93, .84); su.rotation_euler = (math.radians(48), math.radians(12), math.radians(38)); bpy.context.collection.objects.link(su)
# поручень корабля и доски палубы в размерах игры: верх трубы на 103 см
per, dosk, more = mat('Perila', lin('D8D4C8'), .45), mat('Paluba', lin('8A6B4C'), .8), mat('More', lin('24435A'), .25)
RAIL = []
for z, r in ((-3, 3), (-36, 1.6), (-69, 1.6)): RAIL.append(predmet([(r*math.cos(tau*k/16), y, z+r*math.sin(tau*k/16)) for y in (-260, 260) for k in range(16)], [(k, (k+1) % 16, 16+(k+1) % 16, 16+k) for k in range(16)], per))
for y in (-225, -75, 75, 225): RAIL.append(predmet(*trubka([((0, y, -103), 2.4, 2.4, (0, 0, 1)), ((0, y, -3), 2.4, 2.4, (0, 0, 1))], None, None, 12), per))
for i in range(12): RAIL.append(predmet([(-20-i*40, -400, -103), (-20-i*40-38.5, -400, -103), (-20-i*40-38.5, 400, -103), (-20-i*40, 400, -103)], [(0, 1, 2, 3)], dosk))
SEA = predmet([(20, -9000, -700), (9000, -9000, -700), (9000, 9000, -700), (20, 9000, -700)], [(0, 1, 2, 3)], more)
SEA2 = predmet([(-9000, -9000, -701), (9000, -9000, -701), (9000, 9000, -701), (-9000, 9000, -701)], [(0, 1, 2, 3)], more)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 40000; cam.data.clip_start = 1
KOPII = []
def snimok(pozy, x=0, y=0, z=0, pov=0):
    "Застывшая чайка в нужной позе"
    postavit(pozy); bpy.context.view_layer.update(); m_ = bpy.data.meshes.new_from_object(ch.evaluated_get(bpy.context.evaluated_depsgraph_get())); o = bpy.data.objects.new('k', m_); o.location = (x, y, z); o.rotation_euler = pov if isinstance(pov, tuple) else (0, 0, math.radians(pov)); bpy.context.collection.objects.link(o); KOPII.append(o)
def kadr(imya, otk, kuda, f=60, wh=(1400, 1050), rail=True):
    if TOLKO and imya not in TOLKO:
        for o in KOPII: bpy.data.objects.remove(o)
        KOPII.clear(); return
    for o in RAIL: o.hide_render = not rail
    cam.location = otk; cam.rotation_euler = (Vector(kuda)-Vector(otk)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.filepath = f'{F_OUT}/{imya}.png'; bpy.ops.render.render(write_still=True)
    for o in KOPII: bpy.data.objects.remove(o)
    KOPII.clear()
ch.hide_render = True
R = math.radians
snimok(sidit(0)); kadr('1_sidit', (75, -115, 48), (-2, 0, 20), 70)
snimok(sidit(1.6), pov=180); kadr('2_szadi', (-110, -70, 75), (0, 0, 18), 60)
snimok(gladyat(1.4), pov=100); kadr('3_gladyat', (-105, -75, 55), (-2, 0, 17), 70)
snimok(parit(.5), pov=(R(14), 0, R(25))); kadr('4_parit', (90, -150, 95), (0, 0, 22), 45, rail=False)
snimok(mashet(.0), 0, 0, 0, 20); snimok(mashet(.17), -20, 150, 20, 20); snimok(mashet(.3), -40, 300, 0, 20); kadr('5_mashet', (330, -90, 120), (-15, 140, 15), 48, rail=False)
for i, (tt, zz) in enumerate(((.0, 0), (.2, 0), (.33, 4), (.45, 14), (.62, 34), (.85, 62))): snimok(vzlet(tt), 0, -230+i*92, zz, 0)
kadr('6_vzlet', (470, 0, 80), (0, 0, 25), 34, (1800, 900))
snimok(krichit(.45), 0, 0, 0, 160); snimok(sidit(1.4), 0, -48, 0, 165); snimok(chistitsya(1.5), 0, 52, 0, 190); kadr('7_troe', (-190, -90, 95), (0, 0, 5), 50)
snimok(krichit(.45), pov=20); kadr('8_krichit', (75, -115, 40), (2, 0, 22), 70)
