# usage: snap.py <out.png> <gltf|glb> <x0 x1 z0 z1 y0 y1> [px per metre] : a straight front picture of part of a file (objects whose place is inside the box)
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
out,f=sys.argv[1:3]; x0,x1,z0,z1,y0,y1=map(float,sys.argv[3:9]); S=float(sys.argv[9]) if len(sys.argv)>9 else 60
reset(); bpy.ops.import_scene.gltf(filepath=f)
for o in list(bpy.data.objects):
    if o.type!='MESH' or 'Icosphere' in o.name: continue
    c=[o.matrix_world@Vector(x) for x in o.bound_box]; m=[sum(q[i] for q in c)/8 for i in range(3)]
    if not(x0<=m[0]<=x1 and z0<=m[2]<=z1 and y0<=m[1]<=y1): bpy.data.objects.remove(o)
s=bpy.context.scene; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'
W,H=x1-x0,z1-z0; cam.location=((x0+x1)/2+2,-60,(z0+z1)/2+8); cam.rotation_euler=(Vector((-2,60,-8))).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=max(W,H); cam.data.clip_end=300
s.render.engine='CYCLES'; s.cycles.samples=6; s.cycles.use_denoising=False; s.cycles.max_bounces=1; s.render.resolution_x=int(min(1800,W*S)); s.render.resolution_y=int(min(1400,H*S)); s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=2.5; l.rotation_euler=(.8,.2,.5); s.collection.objects.link(l); s.render.filepath=out; bpy.ops.render.render(write_still=True)
