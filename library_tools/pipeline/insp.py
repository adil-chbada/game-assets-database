import bpy,sys
for f in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        if f.endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=f)
        else: bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e: print('ERR',f,e); continue
    print('=====',f.split('/')[-1])
    for o in bpy.data.objects:
        if o.type=='MESH':
            t=sum(len(p.vertices)-2 for p in o.data.polygons)
            print(' mesh',o.name,'tris',t,'verts',len(o.data.vertices),'mats',[m.name for m in o.data.materials if m],'dims',[round(x,2) for x in o.dimensions],'vg',len(o.vertex_groups),'keys',len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,'parent',o.parent and o.parent.name)
        elif o.type=='ARMATURE': print(' arm',o.name,'bones',len(o.data.bones),'scale',[round(x,3) for x in o.scale],'rot',[round(x,2) for x in o.rotation_euler], [b.name for b in o.data.bones][:14])
        else: print(' ',o.type,o.name)
    for a in bpy.data.actions: print(' act',a.name,[round(x) for x in a.frame_range])
    print(' fps',bpy.context.scene.render.fps,'imgs',[i.name for i in bpy.data.images])
