# usage: ph_tree.py <polyhaven id> <our id> <mesh index> <clusters> <trunk tris> <branch tris> <card scale>
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,time,random
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
src,ID,MI,NC,TT,BT,CS=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),float(sys.argv[7])
OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); rng=np.random.default_rng(7)
reset(); bpy.ops.import_scene.gltf(filepath=f'/home/user/dl/ph/{src}/1k/{src}_1k.gltf')
ms=sorted([o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name],key=lambda o:o.name); ob=ms[MI]
for o in ms:
    if o is not ob: bpy.data.objects.remove(o)
only(ob); ob.parent=None; ob.location=(0,0,0); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
stats={'v0':{'tris':tris(ob),'verts':len(ob.data.vertices),'bones':0,'surfaces':len(ob.data.materials)}}
stats['v0']['bytes']=export(OUT+'v0.glb',[ob],anim=False)
mats=[m.name for m in ob.data.materials]; print('mats',mats)
TEX={m.name:{k:bpy.path.abspath(n.image.filepath) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' for k in('diff','nor','arm') if '_'+k in n.image.filepath} for m in ob.data.materials}; print(TEX)
def isleaf(n): return 'leaves' in n or 'twig' in n
only(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
parts={o.data.materials[0].name:o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name and len(o.data.polygons)}
leaf=[o for n,o in parts.items() if isleaf(n)][0]; wood=[(n,o) for n,o in parts.items() if not isleaf(n) and 'dead' not in n]
def arr(o):
    v=np.empty(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    o.data.calc_loop_triangles(); t=np.empty(len(o.data.loop_triangles)*3,'i'); o.data.loop_triangles.foreach_get('vertices',t); return v,t.reshape(-1,3)
def islands(v,t):
    n=len(v); g=coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)); return connected_components(g,directed=False)
v,t=arr(leaf); k,lab=islands(v,t); cnt=np.bincount(lab); cen=np.stack([np.bincount(lab,v[:,i])/cnt for i in range(3)],1); print('leaf pieces',k)
# --- clusters: grow the grid until about NC
lo=0.05; hi=3.0
for _ in range(24):
    c=(lo*hi)**.5; key=np.floor(cen/c).astype(int); u=len(np.unique(key,axis=0))
    if u>NC: lo=c
    else: hi=c
_,inv,num=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
C=np.stack([np.bincount(inv,cen[:,i])/num for i in range(3)],1); rad=np.sqrt(np.bincount(inv,((cen-C[inv])**2).sum(1))/num)
med=np.median(num); crown=cen.mean(0); ext=np.abs(cen-crown).max(0); print('clusters',len(C),'cell',round(c,3),'r',np.median(rad))
# --- photograph four typical bunches: colour, cover, normal
R=float(np.median(rad))*1.75*CS**.5; S=512; K=4
cand=np.where((num>med*.9))[0]; d=((C[cand]-crown)/ext); cand=cand[np.argsort(-np.linalg.norm(d,axis=1)*1.0+rng.random(len(cand))*.25)][:len(cand)//2]; pick=rng.choice(cand,K,replace=False)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=32; sc.cycles.max_bounces=0; sc.render.film_transparent=True
sc.render.resolution_x=sc.render.resolution_y=S; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.world=sc.world or bpy.data.worlds.new('w')
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.type='ORTHO'; sc.camera=cam
allp=[leaf]+[o for _,o in wood]; geo=[(o,)+arr(o) for o in allp]
def emit(m,mode):
    nt=m.node_tree; ti=[n for n in nt.nodes if n.type=='TEX_IMAGE' and ('diff' in n.image.name or 'color' in n.image.name.lower())]; ti=ti[0] if ti else [n for n in nt.nodes if n.type=='TEX_IMAGE'][0]
    out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; em=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
    if mode=='c': ti.image.colorspace_settings.name='Non-Color'; nt.links.new(ti.outputs['Color'],em.inputs['Color'])
    else:
        g=nt.nodes.new('ShaderNodeNewGeometry'); vt=nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='WORLD'; vt.convert_to='CAMERA'
        ma=nt.nodes.new('ShaderNodeVectorMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=(.5,.5,-.5); ma.inputs[2].default_value=(.5,.5,.5)
        nt.links.new(g.outputs['Normal'],vt.inputs[0]); nt.links.new(vt.outputs[0],ma.inputs[0]); nt.links.new(ma.outputs[0],em.inputs['Color'])
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2])
    if isleaf(m.name): nt.links.new(ti.outputs['Alpha'],mx.inputs[0])
    else: mx.inputs[0].default_value=1
    nt.links.new(mx.outputs[0],out.inputs['Surface'])
AC=np.zeros((2*S,2*S,4),'f'); AN=np.zeros((2*S,2*S,4),'f')
subs=[]
for j,ci in enumerate(pick):
    c0=C[ci]; objs=[]
    for o,vv,tt in geo:
        near=np.linalg.norm(vv[tt].mean(1)-c0,axis=1)<R*1.02
        if o is not leaf:
            near&=True
        tt2=tt[near]
        if not len(tt2): continue
        us,iv=np.unique(tt2,return_inverse=True); me=bpy.data.meshes.new('s'); me.from_pydata(vv[us],[],iv.reshape(-1,3)); 
        # uv
        lt=np.empty(len(o.data.loop_triangles)*3,'i'); o.data.loop_triangles.foreach_get('loops',lt); lt=lt.reshape(-1,3)[near].ravel()
        uv=np.empty(len(o.data.loops)*2,'f'); o.data.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)[lt]
        l=me.uv_layers.new(); l.data.foreach_set('uv',uv.ravel()); me.materials.append(o.data.materials[0]); so=bpy.data.objects.new('s',me); so['j']=j; sc.collection.objects.link(so); objs.append(so)
    subs.append((c0,objs))
for o in allp: o.hide_render=True
base={m.name:m for m in bpy.data.materials if m.name in mats}
for mode,A in(('c',AC),('n',AN)):
    for m in base.values(): emit(m,mode)
    for j,(c0,objs) in enumerate(subs):
        for q,(c1,ob2) in enumerate(subs):
            for o in ob2: o.hide_render=q!=j
        dirv=Vector((c0-crown)); dirv.z*=.3; dirv.normalize(); cam.location=Vector(c0)+dirv*R*4; cam.rotation_euler=(-dirv).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=2*R
        p=f'{TMP}_{mode}{j}.png'; sc.render.filepath=p; bpy.ops.render.render(write_still=True); im=np.asarray(Image.open(p)).astype('f')/255
        A[(j//2)*S:(j//2+1)*S,(j%2)*S:(j%2+1)*S]=im; os.remove(p)
al=AC[...,3].copy()
from scipy.ndimage import distance_transform_edt
def fill(A):
    ok=al>.35; idx=distance_transform_edt(~ok,return_distances=False,return_indices=True); r=A[...,:3]; r=np.where(ok[...,None],r,r[idx[0],idx[1]]); return r
col=fill(AC); nor=fill(AN); print('cover',al.mean(), 'median colour',np.median(col[al>.5],0))
Image.fromarray((np.dstack([col,np.clip(al*1.15,0,1)])*255).astype('uint8')).save(TMP+'leaves_c.png'); 
nn=nor*2-1; nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-3); nn[...,2]=np.abs(nn[...,2]); Image.fromarray(((nn*.5+.5)*255).astype('uint8')).save(TMP+'leaves_n.jpg',quality=92)
for c0,objs in subs:
    for o in objs: bpy.data.objects.remove(o)
# --- cards
zmin=min(g[1][:,2].min() for g in geo); H=max(g[1][:,2].max() for g in geo)-zmin
V=[];F=[];U=[];NN=[];U2=[]
def wind(p): return float(np.clip((p[2]-zmin)/H,0,1)**1.6)
for i in range(len(C)):
    s=max(rad[i]*1.75,R*.55)*CS*(.75+.5*min(1.4,num[i]/med)**.5)*.95; o=(C[i]-crown)/ext; deep=min(1,np.linalg.norm(o)); a0=rng.random()*np.pi
    for q in range(2 if num[i]>med*.35 else 1):
        a=a0+q*np.pi/2+rng.normal(0,.2); tilt=rng.normal(0,.38); ux=np.array([np.cos(a),np.sin(a),rng.normal(0,.15)]); ux/=np.linalg.norm(ux); fw=np.cross(ux,[0,0,1]); fw/=np.linalg.norm(fw); uz=np.cross(fw,ux)*-1; uz=uz*np.cos(tilt)+fw*np.sin(tilt); uz*=np.sign(uz[2]) or 1
        cell=rng.integers(K); cx,cy=(cell%2)*.5,(1-cell//2)*.5; fl=rng.random()<.5; b=len(V)
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):
            p=C[i]+ux*x*s+uz*y*s; V.append(p); n=(p-crown)/ext+np.array([0,0,.35]); n/=np.linalg.norm(n); NN.append(n)
            U.append((cx+(.5 if (x>0)!=fl else 0),cy+(.5 if y>0 else 0))); U2.append((wind(p),.42+.58*deep**1.5))
        F.append((b,b+1,b+2,b+3))
me=bpy.data.meshes.new('leaves'); me.from_pydata([list(map(float,p)) for p in V],[],F)
l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array([U[i] for f in F for i in f],'f').ravel()); l2=me.uv_layers.new(name='Wind'); l2.data.foreach_set('uv',np.array([U2[i] for f in F for i in f],'f').ravel())
me.normals_split_custom_set([list(map(float,NN[i])) for f in F for i in f]); lo_=bpy.data.objects.new('Leaves',me); sc.collection.objects.link(lo_)
me.materials.append(material(ID+'_leaves',TMP+'leaves_c.png',TMP+'leaves_n.jpg',alpha='MASK',rough=.72,double=True))
# --- wood
keep=[lo_]
def find(n,k):
    import glob
    c=[p for p in glob.glob(f'/home/user/dl/ph/{src}/1k/textures/*{k}*') if os.path.basename(p).startswith(n+'_'+k)]; return c[0] if c else None
for n,o in wood:
    vv,tt=arr(o); k,lb=islands(vv,tt); small='branch' in n; print(n,'pieces',k,len(tt))
    if small and k>3:
        mn=np.full((k,3),1e9); mx=-mn; np.minimum.at(mn,lb,vv); np.maximum.at(mx,lb,vv); ln=np.linalg.norm(mx-mn,axis=1); per=np.bincount(lb[tt[:,0]],minlength=k)
        thr=np.sort(ln)[::-1][min(k-1,int(os.environ.get('NB','170')))]; dele=np.where(ln[lb]<thr)[0]
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in dele],context='VERTS'); bm.to_mesh(o.data); bm.free()
    want=BT if small else TT; cur=tris(o)
    if cur>want:
        md=o.modifiers.new('d','DECIMATE'); md.ratio=want/cur; md.use_collapse_triangulate=True; only(o); bpy.ops.object.modifier_apply(modifier='d')
    o.data.materials.clear(); base_=n
    im=TEX[n]
    q={}
    for x,sz in(('diff',1024),('nor',512),('arm',512)): q[x]=TMP+f'{n}_{x}.jpg'; load_img(im[x],(sz,sz)).convert('RGB').save(q[x],quality=90)
    if True:
        a=np.array(Image.open(q['arm'])); a[...,0]=255; a[...,2]=0; Image.fromarray(a).save(q['arm'],quality=90)
    o.data.materials.append(material(n,q['diff'],q['nor'],q['arm'])); o.name='Branches' if small else 'Trunk'; o.hide_render=False
    w=o.data.uv_layers.new(name='Wind'); w.data.foreach_set('uv',np.array([(wind(o.data.vertices[l.vertex_index].co),1) for l in o.data.loops],'f').ravel()); only(o); bpy.ops.object.shade_smooth(); keep.append(o)
only(*keep); bpy.context.view_layer.objects.active=keep[-1]; bpy.ops.object.join(); o=bpy.context.object; o.name='Tree'
stats['v1']={'tris':tris(o),'verts':len(o.data.vertices),'bones':0,'surfaces':len(o.data.materials),'bytes':export(OUT+'v1.glb',[o],anim=False)}
stats['clips']={}; stats['height']=round(H,2); json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats)
