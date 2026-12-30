# usage: static.py <config.json> <id> ; plants and rocks
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,glob
CF=json.load(open(sys.argv[1]))[sys.argv[2]]; ID=sys.argv[2]; F=glob.glob(CF['file'],recursive=True)[0]; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True)
reset(); bpy.ops.import_scene.gltf(filepath=F)
ms=[o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name]
if CF.get('mesh'): 
    for o in list(ms):
        if o.name not in CF['mesh']: ms.remove(o); bpy.data.objects.remove(o)
if CF.get('asm'): # pieces of a set, put together
    by={o.name:o for o in ms}; new_=[]
    for n,dx,dy,dz in CF['asm']:
        q=by[n].copy(); q.data=by[n].data.copy(); bpy.context.scene.collection.objects.link(q); q.parent=None; q.matrix_world=Matrix.Translation((dx,dy,dz))@by[n].matrix_world; new_.append(q)
    for o in ms: bpy.data.objects.remove(o)
    ms=new_
assert ms,[o.name for o in bpy.data.objects]
for o in ms: o.parent=None
only(*ms); 
if len(ms)>1: bpy.ops.object.join()
o=bpy.context.object; o.location=(0,0,0); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); o.name=ID
z=min(v.co.z for v in o.data.vertices); cx=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices); cy=sum(v.co.y for v in o.data.vertices)/len(o.data.vertices); s=CF.get('scale',1.0)
if CF.get('centre',True):
    for v in o.data.vertices: v.co=Vector(((v.co.x-cx)*s,(v.co.y-cy)*s,(v.co.z-z)*s))
else:
    for v in o.data.vertices: v.co=v.co*s
nm=np.array([l.normal for l in o.data.loops]) if hasattr(o.data.loops[0],'normal') else None
stats={'v0':{'tris':tris(o),'verts':len(o.data.vertices),'bones':0,'surfaces':len(o.data.materials),'bytes':export(OUT+'v0.glb',[o],anim=False)}}
if CF.get('tris') and tris(o)>CF['tris']*1.15:
    if CF.get('keepn'):
        ref=o.copy(); ref.data=o.data.copy(); bpy.context.scene.collection.objects.link(ref)
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    if 'custom_normal' in o.data.attributes: o.data.attributes.remove(o.data.attributes['custom_normal'])
    md=o.modifiers.new('d','DECIMATE'); md.ratio=CF['tris']/tris(o); only(o); bpy.ops.object.modifier_apply(modifier='d')
    if CF.get('keepn'): # the light of the full model on the light one
        only(o); bpy.ops.object.shade_smooth(); q=o.modifiers.new('n','DATA_TRANSFER'); q.object=ref; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='POLYINTERP_LNORPROJ'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(ref)
        # a flat side takes no light from the round edge beside it
        me=o.data; ln=[Vector(l.normal) for l in me.corner_normals] if False else [Vector(c.vector) for c in me.corner_normals]
        for f in me.polygons:
            for l in f.loop_indices:
                if ln[l].dot(f.normal)<(.8 if f.area>.0004*CF.get('size',1)**2 else .45): ln[l]=f.normal.copy()
        me.normals_split_custom_set(ln)
T=CF.get('texsize',1024); new=[]
for i,m in enumerate(o.data.materials):
    im={}
    links={}
    for l in m.node_tree.links:
        if l.from_node.type=='TEX_IMAGE':
            n=l.from_node.image; t=l.to_node; k='c' if (t.type=='BSDF_PRINCIPLED' and l.to_socket.name=='Base Color') or t.type in('MIX','MIX_RGB') else ('n' if t.type=='NORMAL_MAP' else ('r' if t.type=='SEPARATE_COLOR' else ('a' if l.to_socket.name=='Alpha' or t.type=='MATH' else 'x')))
            f_=n.filepath.lower()
            if CF.get('metal'): k='c' if '_diff' in f_ or '_col' in f_ else 'n' if '_nor' in f_ else 'r' if '_arm' in f_ else 'e' if 'emis' in f_ else k
            if k=='c' and l.from_socket.name=='Alpha': links['a']=n
            links.setdefault(k,n)
    def pil(n):
        p=bpy.path.abspath(n.filepath); 
        if os.path.exists(p): return load_img(p)
        q=TMP+'_x.png'; n.filepath_raw=q; n.file_format='PNG'; n.save(); return load_img(q)
    pb=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']; fac=[1,1,1]; glass=False; twin=not m.use_backface_culling
    for n in m.node_tree.nodes: # the colour that the file multiplies its picture with
        if n.type in('MIX','MIX_RGB') and getattr(n,'blend_type','')=='MULTIPLY':
            v=[i for i in n.inputs if i.type=='RGBA' and not i.is_linked]
            if v and CF.get('metal'): fac=list(v[0].default_value)[:3]
    if not links.get('c') and not links.get('a'):
        v=list(pb[0].inputs['Base Color'].default_value)[:3] if pb else [.8]*3; glass=bool(pb) and (pb[0].inputs['Alpha'].default_value<.98 or pb[0].inputs['Transmission Weight'].default_value>.4); q=TMP+f'_flat{i}.png'; Image.new('RGBA',(8,8),tuple(int(255*x**(1/2.2)) for x in v)+((70,) if glass else (255,))).save(q); links['c']=q; fac=[1,1,1]; flat_r=pb[0].inputs['Roughness'].default_value if pb else .5
        if 'r' not in links: links['flat']=flat_r
    c=(load_img(links['c']) if isinstance(links.get('c'),str) else pil(links.get('c') or links['a']))
    if min(fac)<.995:
        A=np.asarray(c.convert('RGBA')).astype('f')/255; A[...,:3]=(A[...,:3]**2.2*np.array(fac))**(1/2.2); c=Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8')); c=c if 'a' in links else c.convert('RGB')
    if glass: links['a']=1
    if CF.get('black'): # the file has no cut-out, only a black ground round the leaves
        from scipy.ndimage import median_filter, gaussian_filter, binary_fill_holes
        A=np.asarray(c.convert('RGB')).astype('f'); w=median_filter(A.max(-1),3)>16; w=binary_fill_holes(w); q=np.clip(gaussian_filter(w.astype('f'),.7)*1.35-.2,0,1)
        c=Image.fromarray(np.dstack([A,q*255]).astype('uint8'),'RGBA'); links['a']=1
    al='a' in links and c.mode in('RGBA','LA') and np.asarray(c.convert('RGBA'))[...,3].min()<200
    rp=CF.get('ramp',{}).get('leaves' if al else 'solid')
    if rp: # another season: the light and dark of the picture stay, the colours change
        A=np.asarray(c.convert('RGBA')).astype('f'); L=A[...,:3]@np.array([.3,.59,.11]); w=A[...,3]>90 if al else np.ones(L.shape,bool); lo,hi=np.percentile(L[w],[4,96]); t=np.clip((L-lo)/max(hi-lo,1),0,1)[...,None]; q=np.array(rp,'f'); n=len(q)-1; i0=np.clip((t[...,0]*n).astype(int),0,n-1); f=t*n-i0[...,None]; A[...,:3]=q[i0]*(1-f)+q[i0+1]*f; c=Image.fromarray(np.clip(A,0,255).astype('uint8'))
    k=min(1,T/max(c.size)); sz=(max(4,round(c.size[0]*k)),max(4,round(c.size[1]*k))); nme=f'm{i}'
    if al:
        A=np.asarray(c.convert('RGBA')).astype('f'); a=A[...,3]
        from scipy.ndimage import distance_transform_edt
        ok=a>90; ix=distance_transform_edt(~ok,return_distances=False,return_indices=True); A[...,:3]=np.where(ok[...,None],A[...,:3],A[ix[0],ix[1],:3]); c2=Image.fromarray(A.astype('uint8')).resize(sz,Image.LANCZOS); pc=TMP+nme+'_c.png'; c2.save(pc)
    else: pc=TMP+nme+'_c.jpg'; c.convert('RGB').resize(sz,Image.LANCZOS).save(pc,quality=91)
    pn=pr=pe=None
    if links.get('e'): x=pil(links['e']).convert('RGB').resize(sz,Image.LANCZOS); pe=TMP+nme+'_e.jpg'; x.save(pe,quality=90); pe=pe if np.asarray(x).max()>20 else None
    if 'n' in links and CF.get('normal',True): pn=TMP+nme+'_n.jpg'; x=pil(links['n']); x.convert('RGB').resize(sz,Image.LANCZOS).save(pn,quality=91)
    if 'r' in links: x=pil(links['r']).convert('RGB').resize((max(4,sz[0]//2),max(4,sz[1]//2)),Image.LANCZOS); a=np.array(x); a[...,2]=a[...,2] if CF.get('metal') else 0; a[...,0]=255; pr=TMP+nme+'_r.jpg'; Image.fromarray(a).save(pr,quality=90)
    new.append(material(f'{ID}_{"leaves" if al else "solid"}{i}',pc,pn,pr,('BLEND' if glass else 'MASK') if al else None,rough=links.get('flat',CF.get('rough',.85)),double=al or (twin and bool(CF.get('metal'))),emit=pe if pe else pc if CF.get('glow')==('leaves' if al else 'solid') else None))
ix=[p.material_index for p in o.data.polygons]; o.data.materials.clear()
for x in new: o.data.materials.append(x)
for p,i in zip(o.data.polygons,ix): p.material_index=i
if CF.get('wind'):
    H=max(v.co.z for v in o.data.vertices); c0=Vector((0,0,H*CF.get('crown',.6)))
    while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[1])
    w=o.data.uv_layers.new(name='Wind'); r=[]
    R=max((v.co-c0).length for v in o.data.vertices)
    for l in o.data.loops:
        p=o.data.vertices[l.vertex_index].co; r+= [min(1,max(0,p.z/H))**CF.get('bend',1.6)*CF['wind'], .55+.45*min(1,(p-c0).length/R*1.15)]
    w.data.foreach_set('uv',np.array(r,'f'))
else:
    while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[1])
for x in list(o.data.color_attributes): o.data.color_attributes.remove(x)
stats['v1']={'tris':tris(o),'verts':len(o.data.vertices),'bones':0,'surfaces':len(o.data.materials),'bytes':export(OUT+'v1.glb',[o],anim=False)}
stats['clips']={}; stats['height']=float(max(v.co.z for v in o.data.vertices)); json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats)
