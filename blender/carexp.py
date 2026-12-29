import sys; sys.path.insert(0,'/home/claude/race/blender'); from car import *; import car2, car3, car4, bike
for k in (sys.argv[1].split(',') if len(sys.argv)>1 else SPECS):
    reset(); std_mats()
    if k in bike.BIKES: car,fk,rd,wf,wr=bike.make_bike(k); cal=None
    else: car,wf,wr,cal=car4.make4(k) if k in car4.NEW else car2.make(k) if k in car2.MODELS else car3.make3(k) if k in ('velora','cuneo','serafina','auto') else build(SPECS[k])
    obs=[car,wf,wr]+([cal] if cal else [fk,rd])
    for o,r,nm in ((car,.26,'body_lod'),(wf,.13 if cal else .3,'wheelF_lod'),(wr,.13 if cal else .3,'wheelR_lod'))+(() if cal else ((fk,.35,'fork_lod'),(rd,.30,'rider_lod'))):
        d=o.copy(); d.data=o.data.copy(); d.name=nm; bpy.context.scene.collection.objects.link(d); bpy.context.view_layer.objects.active=d; bpy.ops.object.select_all(action='DESELECT'); d.select_set(True)
        m=d.modifiers.new('d','DECIMATE'); m.ratio=r; bpy.ops.object.modifier_apply(modifier='d'); obs.append(d)
    print(k,[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in obs])
    if k=='falcata': bpy.ops.wm.save_as_mainfile(filepath='/home/claude/race/blender/car_falcata.blend')
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'/home/claude/race/site/{k}.glb',export_format='GLB',use_selection=True,export_animations=False,export_vertex_color='NONE')
