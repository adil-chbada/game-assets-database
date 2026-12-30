# usage: own_clips.py <config.json> <id> ; models that already bring their own movement
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,glob
import moves
CF=json.load(open(sys.argv[1]))[sys.argv[2]]; ID=sys.argv[2]; F=glob.glob(CF['file'],recursive=True)[0]; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); FPS=24
PART={}
def rig_parts(): # a model made of loose moving parts gets a skeleton with one bone for each part
    ob=[o for o in bpy.data.objects if 'Icosphere' not in o.name]; sc=bpy.context.scene; NM={o:o.name for o in ob}
    for o in ob:
        if o.animation_data: o.animation_data.action=None
    B0={o:o.matrix_basis.copy() for o in ob}
    names=[]
    for o in ob:
        for t in (o.animation_data.nla_tracks if o.animation_data else []):
            if t.name not in names: names.append(t.name)
            t.mute=True
    # how it stands: the clip called static, or no clip at all
    def at(n,f):
        for o in ob:
            o.matrix_basis=B0[o]
            for t in (o.animation_data.nla_tracks if o.animation_data else []): t.mute=t.name!=n
        sc.frame_set(int(f),subframe=f%1); bpy.context.view_layer.update(); return {NM[o]:o.matrix_world.copy() for o in ob}
    ends={n:max([st.frame_end for o in ob if o.animation_data for t in o.animation_data.nla_tracks if t.name==n for st in t.strips]+[0]) for n in names}
    rest=at('static',0) if 'static' in names else at(None,0); sc.frame_set(0)
    ar=bpy.data.armatures.new('rig'); a=bpy.data.objects.new('rig',ar); sc.collection.objects.link(a); only(a); bpy.ops.object.mode_set(mode='EDIT'); eb={}
    for o in ob: b=ar.edit_bones.new(NM[o]); b.head=rest[NM[o]].translation; b.tail=b.head+Vector((0,0,.12)); eb[o]=b
    for o in ob:
        if o.parent in eb: eb[o].parent=eb[o.parent]
    bpy.ops.object.mode_set(mode='OBJECT'); R={b.name:a.matrix_world@b.matrix_local for b in ar.bones}
    if not PART:
        for n in names:
            if n=='static': continue
            N=max(1,int(round(ends[n]))); PART[n]=[]
            for i in range(N+1): W=at(n,i); PART[n].append({k:W[k]@rest[k].inverted()@R[k] for k in R})
        at('static',0) if 'static' in names else at(None,0)
    ms=[]
    for o in list(ob):
        if o.type=='MESH':
            o.animation_data_clear(); me=o.data.copy() if o.data.users>1 else o.data; o.data=me; me.transform(rest[NM[o]]); 
            for g in list(o.vertex_groups): o.vertex_groups.remove(g)
            o.parent=None; o.matrix_world=Matrix(); o.vertex_groups.new(name=NM[o]).add(list(range(len(me.vertices))),1,'ADD'); o.modifiers.new('a','ARMATURE').object=a; ms.append(o)
        elif o.type=='EMPTY': pass
    for o in list(ob):
        if o.type=='EMPTY': bpy.data.objects.remove(o)
    for m in ms: m.parent=a
    return a,ms
def load(first=False):
    reset(); bpy.context.scene.render.fps=FPS
    if F.endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=F)
    else: bpy.ops.import_scene.gltf(filepath=F)
    if CF.get('parts'): return rig_parts()
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name]
    for o in list(bpy.data.objects):
        if o.type=='EMPTY' or 'Icosphere' in o.name: bpy.data.objects.remove(o)
    if CF.get('tex') and not (first and CF.get('whole')):
        t=glob.glob(CF['tex'],recursive=True)[0]; mt=material(ID+'_src',t,rough=.8)
        for m in ms: m.data.materials.clear(); m.data.materials.append(mt)
        for k,q in CF.get('tex2',{}).items():
            m2=material(ID+'_src2',glob.glob(q,recursive=True)[0],rough=.8)
            for m in ms:
                if m.name==k: m.data.materials.clear(); m.data.materials.append(m2)
    return a,ms
def height(ms):
    P=[m.matrix_world@v.co for m in ms if m.name not in CF.get('drop',[]) for v in m.data.vertices]; return max(p.z for p in P)-min(p.z for p in P),min(p.z for p in P)
stats={}
def borrow(): # movement of a cousin with the same bones: only the turns of each bone, the lengths stay ours
    G=glob.glob(CF['borrow'],recursive=True)[0]; reset(); bpy.context.scene.render.fps=FPS; bpy.ops.import_scene.fbx(filepath=G); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    R0={b.name:a.matrix_world@b.matrix_local for b in a.data.bones}; P0={b.name:b.parent.name if b.parent else None for b in a.data.bones}; C0=sample_clips(a)
    return R0,P0,{n:C0[o] for n,o in CF['borrow_clips'].items()}
LENT=borrow() if CF.get('borrow') else None
# --- as it came (only turned into metres)
a,ms=load(True); bpy.context.view_layer.update(); hh,z0=height([m for m in ms if m.name in CF['body']] if CF.get('body') else ms); K=CF['height']/hh; yaw=Matrix.Translation((0,0,CF.get('lift',0)/K))@Matrix.Rotation(math.radians(CF.get('yaw',0)),4,'Z')
def fixm(M): 
    l,q,s=(yaw@M).decompose(); s=Vector((1,1,1)) if CF.get('noscale') else s; return Matrix.LocRotScale(l*K,q,s)
own=PART if CF.get('parts') else sample_clips(a); rigid={}; lent={}
for m in ms:
    if not any(x.type=='ARMATURE' for x in m.modifiers) and m.parent_type=='BONE': rigid[m.name]=m.parent_bone
def bonebind(ms):
    for n,bo in CF.get('weld',{}).items(): # a part with its own little skeleton goes onto a bone of the body
        for m in ms:
            if m.name.split('.')[0]==n:
                for g in list(m.vertex_groups): m.vertex_groups.remove(g)
                m.vertex_groups.new(name=bo).add(list(range(len(m.data.vertices))),1,'ADD')
                for x in m.modifiers: x.object=a
                w=m.matrix_world.copy(); m.parent=a; m.matrix_world=w
    for m in ms:
        if m.name in rigid:
            for g in list(m.vertex_groups): m.vertex_groups.remove(g)
            m.vertex_groups.new(name=rigid[m.name]).add(list(range(len(m.data.vertices))),1,'ADD'); md=m.modifiers.new('a','ARMATURE'); md.object=a
def norm(a,ms):
    for o in [a]+[m for m in ms if m.parent is None]: o.matrix_world=yaw@o.matrix_world
    bpy.context.view_layer.update()
    for pb in a.pose.bones: pb.matrix_basis=Matrix()
    bpy.context.view_layer.update(); bonebind(ms); flatten(a,ms,K)
norm(a,ms); own={k:[{b:fixm(M) for b,M in f.items()} for f in v] for k,v in own.items() if len(v)>1 and '.0' not in k}
bake_full(a,own,FPS); stats['v0']={'tris':sum(map(tris,ms)),'verts':sum(len(m.data.vertices) for m in ms),'bones':len(a.data.bones),'surfaces':sum(max(1,len(m.data.materials)) for m in ms)}
for m in ms:
    if m.name in CF.get('drop',[]): m.hide_set(True)
vis=[m for m in ms if m.name not in CF.get('drop',[])]
stats['v0']['bytes']=export(OUT+'v0.glb',[a]+vis); print('CLIPS',{k:len(v) for k,v in own.items()})
# --- ours
a,ms=load(); W0=a.matrix_world.copy(); a.animation_data_clear(); a.matrix_world=W0; bpy.context.view_layer.update(); norm(a,ms)
for m in list(ms):
    if m.name in CF.get('drop',[]): ms.remove(m); bpy.data.objects.remove(m)
loose=[m for m in ms if m.name in CF.get('loose',{})]; body=[m for m in ms if m not in loose]
flat=not CF.get('tex') and not any(n.type=='TEX_IMAGE' for m in ms for x in m.data.materials if x and x.use_nodes for n in x.node_tree.nodes)
if CF.get('crown'): # a crown with seven points, tied to the bone that is highest
    q=CF['crown']; V=[]; n=14
    for i in range(n): an=2*math.pi*i/n; V+=[(q['r']*math.cos(an)*x,q['r']*math.sin(an)*x,q['z']+z) for x,z in((1,0),(1.12,q['h']*(1 if i%2 else .45)),(.88,0),(.98,q['h']*(1 if i%2 else .45)))]
    F=[]
    for i in range(n): i0,i1=i*4,(i+1)%n*4; F+=[(i0,i1,i1+1,i0+1),(i0+2,i0+3,i1+3,i1+2),(i0+1,i1+1,i1+3,i0+3)]
    me=bpy.data.meshes.new('crown'); me.from_pydata(V,[],F); me.update(); co=bpy.data.objects.new('Crown',me); bpy.context.scene.collection.objects.link(co); cm=bpy.data.materials.new('Crown'); cm.use_nodes=True; me.materials.append(cm); CF.setdefault('colour',{})['Crown']=[.85,.52,.06]
    co.vertex_groups.new(name=max(a.data.bones,key=lambda x:(a.matrix_world@x.head_local).z).name).add(list(range(len(V))),1,'ADD') if 0 else None
    T_=max((v.co.z,m_.name,v.index) for m_ in body for v in m_.data.vertices); src=[m_ for m_ in body if m_.name==T_[1]][0]; gs=src.data.vertices[T_[2]].groups; [co.vertex_groups.new(name=src.vertex_groups[g.group].name).add(list(range(len(V))),g.weight,'ADD') for g in gs]; body=body+[co]; ms.append(co)
only(*body); bpy.ops.object.join(); b=bpy.context.object; b.name='Body'
for m in loose: m.name=CF['loose'][m.name]
if flat:
    palette(b,TMP+'palette.png',{**{k:tuple(v) for k,v in CF.get('colour',{}).items()},**moves.colours(ID,b),**moves.face(ID,b,True)}); mt=material(ID,TMP+'palette.png',rough=.85)
    for nd in mt.node_tree.nodes:
        if nd.type=='TEX_IMAGE': nd.interpolation='Closest'
    b.data.materials.clear(); b.data.materials.append(mt)
else:
    im=None
    if CF.get('tex'): im=Image.open(glob.glob(CF['tex'],recursive=True)[0])
    else:
        for x in b.data.materials:
            for n in x.node_tree.nodes:
                if n.type=='TEX_IMAGE' and im is None:
                    n.image.filepath_raw=TMP+'_t.png'; n.image.file_format='PNG'; n.image.save(); im=Image.open(TMP+'_t.png'); im.load()
    z=CF.get('texsize',512); im=im.convert('RGB'); im=im.resize((z,z),Image.LANCZOS) if im.size[0]>z else im; im.save(TMP+'color.png'); moves.face(ID,b,False,im); ex={}
    for k,arg in(('ntex','normal'),('otex','orm'),('etex','emit')):
        if CF.get(k): z=CF.get('mapsize',z); q=Image.open(glob.glob(CF[k],recursive=True)[0]).convert('RGB'); q=q.resize((z,z),Image.LANCZOS) if q.size[0]>z else q; q.save(TMP+k+'.png'); ex[arg]=TMP+k+'.png'
    mt=material(ID,TMP+'color.png',rough=CF.get('rough',.85),**ex); glow=[i for i,x in enumerate(b.data.materials) if x and 'low' in x.name]
    names=[x.name if x else '' for x in b.data.materials]; idx=[p.material_index for p in b.data.polygons]; b.data.materials.clear(); b.data.materials.append(mt)
    if glow:
        g=bpy.data.materials.new(ID+'_glow'); g.use_nodes=True; pb=[n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; pb.inputs['Base Color'].default_value=(1,.85,.3,1); pb.inputs['Emission Color'].default_value=(1,.75,.2,1); pb.inputs['Emission Strength'].default_value=3; b.data.materials.append(g)
    for p,i in zip(b.data.polygons,idx): p.material_index=1 if i in glow else 0
    for m in loose:
        m.data.materials.clear(); w=[k for k,v in CF.get('loose',{}).items() if v==m.name and k in CF.get('tex2',{})]
        if w: q=Image.open(glob.glob(CF['tex2'][w[0]],recursive=True)[0]).convert('RGB'); q=q.resize((256,256),Image.LANCZOS) if q.size[0]>256 else q; q.save(TMP+m.name.lower()+'.png'); m.data.materials.append(material(ID+'_'+m.name.lower(),TMP+m.name.lower()+'.png',rough=.7))
        else: m.data.materials.append(mt)
if CF.get('tris') and tris(b)>CF['tris']:
    only(b); md=b.modifiers.new('d','DECIMATE'); md.ratio=CF['tris']/tris(b)
    while b.modifiers[0]!=md: bpy.ops.object.modifier_move_up(modifier=md.name)
    bpy.ops.object.modifier_apply(modifier=md.name)
if CF.get('eyes'): moves.side_eyes(b,CF['eyes'],TMP+'palette.png')
only(b); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(CF.get('smooth',35)))
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
allm=[b]+loose; prune(a,allm,CF.get('keep',[])); a.name='Skeleton'
clips={}
for new,old in CF['clips'].items():
    if old in own: clips[new]=own[old]
    else: print('MISSING',old)
par={x.name:(x.parent.name if x.parent else None) for x in a.data.bones}; order=[x.name for x in a.data.bones]; rest={x.name:a.matrix_world@x.matrix_local for x in a.data.bones}
if LENT:
    R0,P0,C0=LENT; leg0=R0['BackLeg.R'].translation.z; leg1=rest['BackLeg.R'].translation.z; kk=leg1/leg0
    def norot(M): return M.to_quaternion()
    for c,F0 in C0.items():
        out=[]
        for f in F0:
            W={}
            for bn in order:
                if bn not in R0: W[bn]=W[par[bn]]@rest[par[bn]].inverted()@rest[bn]; continue
                q=f[bn].to_quaternion()@R0[bn].to_quaternion().inverted() # how it turned in the world
                q=(q@rest[bn].to_quaternion())
                if 'Foot' in bn: l=bn.replace('Foot','LowLeg'); at=W[l]@(rest[l].inverted()@rest[bn].translation) if l in W else None
                elif par[bn] is None or bn=='Body': at=rest[bn].translation+(f[bn].translation-R0[bn].translation)*kk
                else: at=W[par[bn]]@(rest[par[bn]].inverted()@rest[bn].translation)
                if at is None: continue
                W[bn]=Matrix.LocRotScale(at,q,Vector((1,1,1)))
            for bn in order:
                if bn not in W: l=bn.replace('Foot','LowLeg'); W[bn]=Matrix.LocRotScale(W[l]@(rest[l].inverted()@rest[bn].translation),(f[bn].to_quaternion()@R0[bn].to_quaternion().inverted()@rest[bn].to_quaternion()),Vector((1,1,1)))
            out.append(W)
        clips[c]=out
    CF['ground']='whole'
more,spd=moves.new_moves(ID,own,rest,par,order,FPS,CF['height']); clips.update(more); CF['speed']={**CF.get('speed',{}),**spd}
# a clip whose lowest foot goes under the ground is lifted for its whole length; one that hangs above it comes down
if CF.get('ground'):
    from collections import defaultdict
    V=np.array([list(v.co)+[1] for v in b.data.vertices]); gi={g.index:g.name for g in b.vertex_groups}; WT=defaultdict(lambda:np.zeros(len(V)))
    for v in b.data.vertices:
        for q in v.groups:
            if gi[q.group] in rest: WT[gi[q.group]][v.index]=q.weight
    iv={k:np.array(rest[k].inverted()) for k in WT}
    def low(f): return min(sum(WT[k][:,None]*(V@(np.array(f[k])@iv[k]).T) for k in WT)[:,2])
    for c,f in clips.items():
        if c in CF.get('ground_skip',[]): continue
        z=[low(x) for x in f]
        if CF['ground']=='each': dz=[min(0,x) for x in z]
        elif c in('idle','walk','run','walk_fast','walk_back','dance','yes','no','sit','sit_floor','jump_air') or CF['ground']=='whole': dz=[min(0,min(z))]*len(z)
        else: # a single action: lifted only where it needs it, softly
            w=5; e=[min(0,min(z[max(0,i-w):i+w+1])) for i in range(len(z))]; dz=[sum(e[max(0,i-w):i+w+1])/len(e[max(0,i-w):i+w+1]) for i in range(len(e))]
        if min(dz)<-.012:
            print('lift',c,round(min(dz),3)); top=[k for k in par if par[k] is None]
            clips[c]=[{k:Matrix.Translation((0,0,-d))@M for k,M in x.items()} for x,d in zip(f,dz)]
bake_full(a,clips,FPS); info={}
for c,f in clips.items(): info[c]={'seconds':round((len(f)-1)/FPS,3),'loop':c in('idle','walk','run','walk_fast','fly','dance','sit','talk','graze','swim','cast','block','idle_alert','carry','jump_air','sit_floor','walk_back','yes','no')+moves.LOOPS,'speed':0}
for c in('walk','run','walk_fast','walk_back','move'):
    if c in clips:
        v,sl=ground_speed(a,[b],c,FPS); info[c]['speed']=round(CF.get('speed',{}).get(c,v),3); info[c]['measured']=round(v,3); info[c]['slip']=round(sl,3)
stats['v1']={'tris':sum(map(tris,allm)),'verts':sum(len(m.data.vertices) for m in allm),'bones':len(a.data.bones),'surfaces':sum(len(m.data.materials) for m in allm),'bytes':export(OUT+'v1.glb',[a]+allm)}
stats['clips']=info; stats['height']=round(max(v.co.z for v in b.data.vertices),3); json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats['v0'],stats['v1'],{k:v for k,v in info.items() if v['speed'] or 'slip' in v})
