# grass_medium_01 (Poly Haven, CC0): thick tufts photographed on cards, light enough for thousands
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json
from scipy.ndimage import distance_transform_edt
ID='grass_tuft'; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); rng=np.random.default_rng(3)
reset(); bpy.ops.import_scene.gltf(filepath='/home/user/dl/ph/grass_medium_01/1k/grass_medium_01_1k.gltf')
ms={o.name:o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name}; print({k:(tris(o),[round(x,2) for x in o.dimensions]) for k,o in ms.items()})
src=[o for k,o in ms.items() if 'large' in k or 'mid' in k]; tall=[o for k,o in ms.items() if 'tall' in k or 'small' in k]
only(*src)
for o in src: o.parent=None
big=max(src,key=tris)
sc=bpy.context.scene
# v0: one of the source tufts
o0=big.copy(); o0.data=big.data.copy(); sc.collection.objects.link(o0); o0.location=(0,0,0); stats={'v0':{'tris':tris(o0),'verts':len(o0.data.vertices),'bones':0,'surfaces':1,'bytes':export(OUT+'v0.glb',[o0],anim=False)}}
bpy.data.objects.remove(o0)
S=512; W=1.0; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=48; sc.cycles.max_bounces=0; sc.render.film_transparent=True; sc.render.resolution_x=2*S; sc.render.resolution_y=S; sc.view_settings.view_transform='Raw'; sc.render.image_settings.color_mode='RGBA'
sc.world=sc.world or bpy.data.worlds.new('w')
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; H=.42; cam.data.ortho_scale=2*H; cam.location=(0,-5,H/2-.012); cam.rotation_euler=(math.pi/2,0,0)
for o in ms.values(): o.hide_render=True
for i in range(9):
    s=src[rng.integers(len(src))] if i%3 else tall[rng.integers(len(tall))]; o=s.copy(); sc.collection.objects.link(o); o.hide_render=False; o.parent=None; o.location=((i-4)*.068+rng.normal(0,.012),rng.normal(0,.05),-.01); o.rotation_euler=(0,0,rng.random()*6.28); k=(.37 if i%3 else .27)/max(.05,o.dimensions.z)*rng.uniform(.75,1.0)*o.scale[0]*.95; o.scale=(k,k,k)
bpy.context.view_layer.update()
m=big.data.materials[0]; nt=m.node_tree; ti=[n for n in nt.nodes if n.type=='TEX_IMAGE' and 'diff' in n.image.name][0]; ti.image.colorspace_settings.name='Non-Color'; outn=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; em=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(ti.outputs['Color'],em.inputs[0]); nt.links.new(ti.outputs['Alpha'],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],outn.inputs['Surface'])
sc.render.filepath=TMP+'_g.png'; bpy.ops.render.render(write_still=True); A=np.asarray(Image.open(TMP+'_g.png')).astype('f'); al=A[...,3]; print('cover',(al>128).mean())
ok=al>110; ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); rgb=np.where(ok[...,None],A[...,:3],A[ix[0],ix[1],:3]); im=np.dstack([rgb,np.clip(al*1.5,0,255)]); Image.fromarray(im.astype('uint8')).save(TMP+'grass_c.png'); os.remove(TMP+'_g.png')
V=[];F=[];U=[];N=[];U2=[]
for q in range(3):
    a=q*math.pi/3+.2; ux=np.array([math.cos(a),math.sin(a),0]); off=np.array([-math.sin(a),math.cos(a),0])*.05*(q-1); b=len(V); fl=q%2
    for x,z in((-1,0),(1,0),(1,1),(-1,1)): V.append(ux*x*H+off+np.array([0,0,z*H])); U.append((.985 if (x>0)!=fl else .015,.01+.975*z)); N.append((0,0,1)); U2.append((z*.55,.45+.55*z))
    F.append((b,b+1,b+2,b+3))
me=bpy.data.meshes.new(ID); me.from_pydata([list(map(float,v)) for v in V],[],F); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array([U[i] for f in F for i in f],'f').ravel()); me.uv_layers.new(name='Wind').data.foreach_set('uv',np.array([U2[i] for f in F for i in f],'f').ravel()); me.normals_split_custom_set([N[i] for f in F for i in f])
o=bpy.data.objects.new(ID,me); sc.collection.objects.link(o); me.materials.append(material(ID+'_leaves0',TMP+'grass_c.png',alpha='MASK',rough=.9,double=True))
stats['v1']={'tris':tris(o),'verts':12,'bones':0,'surfaces':1,'bytes':export(OUT+'v1.glb',[o],anim=False)}; stats['clips']={}; stats['height']=H; json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',stats)
