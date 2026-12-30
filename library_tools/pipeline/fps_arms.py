# usage: fps_arms.py <person> <new id> : the arms of a person, for games seen through the eyes. The middle between the eyes is at zero, the hands go to -Z like a camera.
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json
src,ID=sys.argv[1:3]; OUT=f'/home/user/out/{ID}/'; os.makedirs(OUT,exist_ok=True); reset(); bpy.context.scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=f'/home/user/out/{src}/v1.glb'); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name]
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Icosphere' in o.name]
KEEP='pistol_idle pistol_aim pistol_shoot pistol_reload punch interact push throw torch_idle attack pick_up'.split(); print(len(bpy.data.actions),[x.name for x in bpy.data.actions][:60])
own=sample_clips(a,names=KEEP); rest={b.name:a.matrix_world@b.matrix_local for b in a.data.bones}
eye=rest['Head'].translation.z+.075; F=rest['Head'].translation.y-.09
arm=lambda n: n.startswith(('LeftUpperArm','RightUpperArm','LeftLowerArm','RightLowerArm','LeftHand','RightHand')) or any(x in n for x in('Thumb','Index','Middle','Ring','Little','Pinky'))
import bmesh
for m in list(ms):
    gi={g.index:g.name for g in m.vertex_groups}; ok=[]
    for v in m.data.vertices:
        w=sum(g.weight for g in v.groups if arm(gi[g.group])); t=sum(g.weight for g in v.groups) or 1; ok.append(w/t>.62)
    bm=bmesh.new(); bm.from_mesh(m.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not all(ok[v.index] for v in f.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(m.data); bm.free()
    if not m.data.polygons: ms.remove(m); bpy.data.objects.remove(m)
only(*ms); 
if len(ms)>1: bpy.ops.object.join()
b=bpy.context.object; b.name='Arms'
T=Matrix.Rotation(math.pi,4,"Z")@Matrix.Translation((0,-F-.10,-eye+.17)); st=T
for c in own: own[c]=[{k:T@M for k,M in f.items()} for f in own[c]]
a.matrix_world=T@a.matrix_world; bpy.context.view_layer.update(); 
flatten(a,[b],1.0); prune(a,[b]); own={k:v for k,v in own.items()}
own['idle']=own['pistol_idle']; bake_full(a,own,24)
stats={'v0':json.load(open(f'/home/user/out/{src}/stats.json'))['v0']}; LOOP=('idle','pistol_idle','pistol_aim','torch_idle','push')
stats['v1']={'tris':tris(b),'verts':len(b.data.vertices),'bones':len(a.data.bones),'surfaces':len(b.data.materials),'bytes':export(OUT+'v1.glb',[a,b])}
stats['clips']={k:{'seconds':round((len(v)-1)/24,3),'loop':k in LOOP,'speed':0} for k,v in own.items()}; stats['height']=.6; json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats['v1'])
