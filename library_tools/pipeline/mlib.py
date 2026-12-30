import bpy, numpy as np, math, os
from mathutils import Matrix, Vector, Quaternion
from PIL import Image
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def tris(ob): return sum(len(p.vertices)-2 for p in ob.data.polygons)
def only(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
def load_img(p, size=None):
    im=Image.open(p); im.load()
    if size and im.size!=size: im=im.resize(size, Image.LANCZOS)
    return im
def material(name, color, normal=None, orm=None, alpha=None, rough=0.8, double=False, nstrength=1.0, emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes.get('Principled BSDF') or nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Metallic'].default_value=0; b.inputs['Roughness'].default_value=rough
    def tex(p,data):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); 
        if data: t.image.colorspace_settings.name='Non-Color'
        return t
    t=tex(color,False); nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if alpha:
        if alpha=='MASK':
            g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=0.5
            nt.links.new(t.outputs['Alpha'],g.inputs[0]); nt.links.new(g.outputs[0],b.inputs['Alpha'])
        else: nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if normal:
        n=tex(normal,True); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nstrength
        nt.links.new(n.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    if orm:
        r=tex(orm,True); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs['Color'],s.inputs['Color'])
        nt.links.new(s.outputs['Green'],b.inputs['Roughness']); nt.links.new(s.outputs['Blue'],b.inputs['Metallic'])
    if emit:
        e=tex(emit,False); nt.links.new(e.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0
    m.use_backface_culling=not double
    return m
def bake_clips(arm, clips, fps=30, loc_bones=('Hips',)):
    """clips: {name: (nframes, fn(i)->{bone: world Matrix (rot+loc)})}. Bakes as NLA tracks."""
    order=[b.name for b in arm.data.bones]  # parents first
    rest={b.name:b.matrix_local.copy() for b in arm.data.bones}
    par={b.name:(b.parent.name if b.parent else None) for b in arm.data.bones}
    inv=arm.matrix_world.inverted()
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    arm.animation_data_create(); bpy.context.scene.render.fps=fps
    for cname,(n,fn) in clips.items():
        act=bpy.data.actions.new(cname); data={b:np.zeros((n,7)) for b in order}
        prev={}
        for i in range(n):
            W=fn(i); pose={}
            for b in order:
                base=(pose[par[b]] @ rest[par[b]].inverted() @ rest[b]) if par[b] else rest[b].copy()
                if b in W:
                    M=inv@W[b]; q=M.to_quaternion()
                    loc=M.translation if b in loc_bones else base.translation
                    pose[b]=Matrix.LocRotScale(loc,q,None)
                else: pose[b]=base
                L=base.inverted()@pose[b]; q=L.to_quaternion()
                if b in prev and prev[b].dot(q)<0: q=-q
                prev[b]=q; data[b][i]=[*L.translation,*q]
        arm.animation_data.action=act
        slot=act.slots.new('OBJECT',arm.name) if not act.slots else act.slots[0]
        arm.animation_data.action_slot=slot
        def fc(path,idx,vals,grp):
            c=act.fcurve_ensure_for_datablock(arm,path,index=idx,group_name=grp)
            c.keyframe_points.add(n); co=np.empty(n*2); co[0::2]=np.arange(n); co[1::2]=vals
            c.keyframe_points.foreach_set('co',co); 
            c.keyframe_points.foreach_set('interpolation',[1]*n); c.update()
        for b in order:
            if not (b in W): continue
            for k in range(4): fc(f'pose.bones["{b}"].rotation_quaternion',k,data[b][:,3+k],b)
            if b in loc_bones:
                for k in range(3): fc(f'pose.bones["{b}"].location',k,data[b][:,k],b)
        arm.animation_data.action=None
        tr=arm.animation_data.nla_tracks.new(); tr.name=cname
        st=tr.strips.new(cname,0,act); st.action_slot=slot; tr.mute=True
    for t in arm.animation_data.nla_tracks: t.mute=False
def export(path, obs, anim=True, **kw):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    only(*obs)
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_yup=True,export_apply=False,
      export_animations=anim,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_optimize_animation_size=True,
      export_image_format='AUTO',export_tangents=False,export_def_bones=False,export_skins=anim,export_morph=kw.pop('morph',False),
      export_all_influences=False,export_rest_position_armature=True,export_extras=False,export_anim_slide_to_zero=True,**kw)
    return os.path.getsize(path)

# ------------------------------------------------------------------ generic tools for models that bring their own clips
import pickle
def sample_clips(arm, keep_scale=True, names=None):
    """world matrices of every bone for every action that belongs to the armature"""
    out={}; sc=bpy.context.scene
    if arm.animation_data is None: arm.animation_data_create()
    for t in arm.animation_data.nla_tracks: t.mute=True
    for ac in list(bpy.data.actions):
        n=ac.name.split('|')[-1]
        if names is not None and n not in names: continue
        if not ac.slots: continue
        arm.animation_data.action=None
        for pb in arm.pose.bones: pb.matrix_basis=Matrix() # a clip that says nothing about a bone leaves it as it was built
        arm.animation_data.action=ac
        try: arm.animation_data.action_slot=ac.slots[0]
        except Exception: continue
        f0,f1=[int(round(x)) for x in ac.frame_range]; fr=[]
        for i in range(f0,f1+1):
            sc.frame_set(i); W=arm.matrix_world; fr.append({b.name:(W@b.matrix).copy() for b in arm.pose.bones})
        out[n]=fr
    arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis=Matrix()
    return out
def bake_full(arm, clips, fps):
    """clips {name:[{bone:world matrix}]} ; writes only the channels that move"""
    order=[b.name for b in arm.data.bones]; rest={b.name:b.matrix_local.copy() for b in arm.data.bones}; par={b.name:(b.parent.name if b.parent else None) for b in arm.data.bones}
    inv=arm.matrix_world.inverted()
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    arm.animation_data_clear(); arm.animation_data_create(); bpy.context.scene.render.fps=fps; H=max(b.tail_local.length for b in arm.data.bones)
    for cname,fr in clips.items():
        n=len(fr); act=bpy.data.actions.new(cname); D={b:np.zeros((n,10)) for b in order}; prev={}
        for i,W in enumerate(fr):
            P={b:inv@W[b] if b in W else None for b in order}
            for b in order:
                p=par[b]; base=(P[p]@rest[p].inverted()@rest[b]) if p else rest[b]
                if abs(base.determinant())<1e-12: # a bone shrunk to nothing
                    P[b]=P[b] or base.copy(); D[b][i]=[0,0,0,1,0,0,0,1,1,1]; continue
                if P[b] is None: P[b]=base.copy()
                l,q,s=(base.inverted()@P[b]).decompose()
                if b in prev and prev[b].dot(q)<0: q=-q
                prev[b]=q; D[b][i]=[*l,*q,*s]
        arm.animation_data.action=act; slot=act.slots.new('OBJECT',arm.name) if not act.slots else act.slots[0]; arm.animation_data.action_slot=slot
        def fc(path,idx,vals,g):
            c=act.fcurve_ensure_for_datablock(arm,path,index=idx,group_name=g); c.keyframe_points.add(n); co=np.empty(n*2); co[0::2]=np.arange(n); co[1::2]=vals; c.keyframe_points.foreach_set('co',co); c.keyframe_points.foreach_set('interpolation',[1]*n); c.update()
        for b in order:
            d=D[b]; pa=f'pose.bones["{b}"].'
            if np.abs(d[:,:3]).max()>H*.0015: [fc(pa+'location',k,d[:,k],b) for k in range(3)]
            [fc(pa+'rotation_quaternion',k,d[:,3+k],b) for k in range(4)]
            if np.abs(d[:,7:]-1).max()>.004: [fc(pa+'scale',k,d[:,7+k],b) for k in range(3)]
        arm.animation_data.action=None; tr=arm.animation_data.nla_tracks.new(); tr.name=cname; st=tr.strips.new(cname,0,act); st.action_slot=slot
def scale_mat(M,k):
    l,q,s=M.decompose(); return Matrix.LocRotScale(l*k,q,s)
def flatten(arm, meshes, k=1.0):
    """apply every object transform (and a scale) so that the skeleton and meshes sit in metres at the origin"""
    for m in meshes:
        mw=m.matrix_world.copy()
        if m.parent_type=='BONE' or True: m.parent=None; m.matrix_world=mw
    for o in [arm]+meshes:
        o.matrix_world=Matrix.Scale(k,4)@o.matrix_world; only(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for m in meshes: m.parent=arm
def prune(arm, meshes, extra_keep=()):
    """drop bones that move no vertex and have no such child"""
    used=set(extra_keep)
    for m in meshes:
        gn={g.index:g.name for g in m.vertex_groups}
        for v in m.data.vertices:
            for g in v.groups:
                if g.weight>1e-4: used.add(gn[g.group])
    keep=set()
    for b in arm.data.bones:
        if b.name in used:
            x=b
            while x: keep.add(x.name); x=x.parent
    # a bone used only as a passage with one kept child and no weight stays: the tree must not break
    only(arm); bpy.ops.object.mode_set(mode='EDIT')
    for eb in list(arm.data.edit_bones):
        if eb.name not in keep: arm.data.edit_bones.remove(eb)
    bpy.ops.object.mode_set(mode='OBJECT'); return keep
def base_colour(m):
    if not m or not m.use_nodes: return (*[*(m.diffuse_color if m else (1,1,1))][:3],)
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED': return tuple(n.inputs['Base Color'].default_value)[:3]
    return tuple(m.diffuse_color)[:3]
def to_srgb(c): return [12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055 for x in c]
def palette(m, path, fix=None):
    """many flat colours -> one tiny picture, one draw"""
    cols=[to_srgb((fix or {}).get(x.name,base_colour(x)) if x else (1,1,1)) for x in m.data.materials]; n=max(1,len(cols)); w=1
    while w<n: w*=2
    P=8; im=np.zeros((P,w*P,3),'uint8')
    for i,c in enumerate(cols): im[:,i*P:(i+1)*P]=[int(255*min(1,max(0,x))+.5) for x in c]
    Image.fromarray(im).save(path)
    me=m.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for l in p.loop_indices: uv.data[l].uv=((p.material_index+.5)/w,.5)
    for p in me.polygons: p.material_index=0
    return n
def ground_speed(arm, meshes, clip, fps, k=1.0):
    """how fast the soles go back while they touch the ground, and how much they slip around that"""
    sc=bpy.context.scene; tr=arm.animation_data.nla_tracks
    for t in tr: t.mute=t.name!=clip
    n=int(round([t for t in tr if t.name==clip][0].strips[0].frame_end)); P=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for i in range(n+1):
        sc.frame_set(i); dg=bpy.context.evaluated_depsgraph_get(); L=[]
        for m in meshes:
            e=m.evaluated_get(dg); me=e.to_mesh(); a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); e.to_mesh_clear(); a=a.reshape(-1,3); mw=np.array(m.matrix_world); L.append(a@mw[:3,:3].T+mw[:3,3])
        P.append(np.vstack(L))
    for t in tr: t.mute=False
    P=np.array(P); H=P[0][:,2].max()-P[0][:,2].min(); g=np.percentile(P[...,2].min(1),30); vel=[]
    for i in range(len(P)-1):
        lo=(P[i][:,2]<g+.018*H)&(P[i+1][:,2]<g+.018*H)
        if lo.sum()>3: vel.append(np.median(P[i+1][lo,1]-P[i][lo,1])*fps)
    if not vel: return 0,0
    v=float(np.median(vel)); return v,float(np.median(np.abs(np.array(vel)-v)))
def soften(fr, most, parts=('RightHand','LeftHand','RightFoot','LeftFoot')):
    """gives a blow the frames it needs: no hand or foot travels more than `most` metres in one frame"""
    d=[max((fr[i+1][b].translation-fr[i][b].translation).length for b in parts if b in fr[i]) for i in range(len(fr)-1)]
    # hands that follow only by rotation: rebuild their place from the chain first (see place())
    k=[max(1.0,x/most) for x in d]; k=[max(k[max(0,i-1):i+2])*.5+k[i]*.5 for i in range(len(k))]
    T=[0]
    for x in k: T.append(T[-1]+x)
    n=int(round(T[-1])); out=[]; j=0
    for i in range(n+1):
        t=T[-1]*i/n
        while j<len(k)-1 and T[j+1]<t: j+=1
        w=(t-T[j])/(T[j+1]-T[j])
        out.append({b:Matrix.LocRotScale(fr[j][b].translation.lerp(fr[j+1][b].translation,w),fr[j][b].to_quaternion().slerp(fr[j+1][b].to_quaternion(),w),None) for b in fr[j]})
    return out
def place(fr, rest, par):
    """true places of every joint: the hips move, all others hang on their parent"""
    out=[]
    for f in fr:
        P={}
        for b in rest:
            if b not in f: continue
            p=par.get(b)
            while p and p not in P: p=par.get(p)
            q=f[b].to_quaternion()
            if not p: P[b]=f[b].copy()
            else:
                o=rest[p].inverted()@rest[b].translation; P[b]=Matrix.LocRotScale(P[p]@o,q,None)
        out.append(P)
    return out
# ---- the CC0 movement library, put on another skeleton that uses the same human bone names
UAL=None
def ual(names, rest, order, leg, fps=24):
    """rest {bone: world rest matrix} of the target (already in metres, facing -Y); returns {clip:[{bone:world matrix}]}"""
    global UAL
    if UAL is None: UAL=pickle.load(open('/home/user/out/ual.pkl','rb'))
    child={'Hips':'Spine','Spine':'Chest','Chest':'UpperChest','UpperChest':'Neck','Neck':'Head'}
    for s in('Left','Right'): child.update({s+'Shoulder':s+'UpperArm',s+'UpperArm':s+'LowerArm',s+'LowerArm':s+'Hand',s+'UpperLeg':s+'LowerLeg',s+'LowerLeg':s+'Foot'})
    out={}
    for nm in names:
        U=UAL[nm]; S={k:Matrix(v) for k,v in U['rest'].items()}; A={}
        for b in order:
            if b not in S: continue
            c=child.get(b); q=Quaternion()
            if c and c in S and c in rest and (b.endswith('Arm') or b.endswith('Leg')):
                d0=(rest[c].translation-rest[b].translation).normalized(); d1=(S[c].translation-S[b].translation).normalized(); q=d0.rotation_difference(d1)
            elif b.endswith('Hand') or any(f in b for f in('Thumb','Index','Middle','Ring','Little')):
                q=A.get(b.replace('Hand','LowerArm') if b.endswith('Hand') else ('LeftLowerArm' if b.startswith('Left') else 'RightLowerArm'),Quaternion())
            A[b]=q
        sl=(S['LeftUpperLeg'].translation-S['LeftLowerLeg'].translation).length+(S['LeftLowerLeg'].translation-S['LeftFoot'].translation).length; k=leg/sl; fr=[]
        for f in U['frames']:
            W={}
            for b in A:
                M=Matrix(f[b]); D=M.to_quaternion()@S[b].to_quaternion().inverted(); q=D@A[b]@rest[b].to_quaternion()
                l=rest[b].translation+((M.translation-S[b].translation)*k if b=='Hips' else Vector())
                W[b]=Matrix.LocRotScale(l,q,None)
            fr.append(W)
        if fps!=24: # the library runs at 24 pictures a second
            n=int(round((len(fr)-1)*fps/24)); g=[]
            for i in range(n+1):
                x=i*(len(fr)-1)/n; j=min(int(x),len(fr)-2); w=x-j
                g.append({b:Matrix.LocRotScale(fr[j][b].translation.lerp(fr[j+1][b].translation,w),fr[j][b].to_quaternion().slerp(fr[j+1][b].to_quaternion(),w),None) for b in fr[j]})
            fr=g
        out[nm]=fr
    return out

def calm(clips, rest, leg, loops, fps=30):
    """the blows of a clip set, with no limb that jumps from one picture to the next"""
    par={'Spine':'Hips','Chest':'Spine','UpperChest':'Chest','Neck':'UpperChest' if 'UpperChest' in rest else 'Chest','Head':'Neck'}; top='UpperChest' if 'UpperChest' in rest else 'Chest'
    for s in('Left','Right'): par.update({s+'Shoulder':top,s+'UpperArm':s+'Shoulder',s+'LowerArm':s+'UpperArm',s+'Hand':s+'LowerArm',s+'UpperLeg':'Hips',s+'LowerLeg':s+'UpperLeg',s+'Foot':s+'LowerLeg',s+'Toes':s+'Foot'})
    for b in rest:
        if any(q in b for q in('Thumb','Index','Middle','Ring','Little')): par[b]=('Left' if b.startswith('Left') else 'Right')+'Hand'
    par={k:v for k,v in par.items() if k in rest and v in rest}
    return {c:(f if c in loops else soften(place(f,rest,par),.40*leg/.83*30/fps)) for c,f in clips.items()}

def lift(clips, objs, rest, loops, skip=('jump_air',), names=None, light=('Head',)):
    """nothing of the body goes under the ground: a loop is raised as a whole, one action only where it needs it. names: vertex group -> bone of rest"""
    B=list(rest); ix={b:i for i,b in enumerate(B)}; P=[];W=[]
    for o in objs:
        gi={g.index:(names(g.name) if names else g.name) for g in o.vertex_groups}; M=o.matrix_world
        for v in o.data.vertices[:]:
            w=[(ix[gi[q.group]],q.weight) for q in v.groups if gi.get(q.group) in ix]
            if not w: continue
            if B[max(w,key=lambda x:x[1])[0]] in light: continue # hair and a big head may sink a little: the body is what lies on the ground
            k=max(w,key=lambda x:x[1])[0]; P.append(list(M@v.co)+[1]); W.append(k)
    P=np.array(P); W=np.array(W); out={}; iv=[np.array(rest[b].inverted()) for b in B]
    # only points far out on each bone matter: one bone each is near enough
    def low(f):
        z=np.full(len(P),9.0)
        for i,b in enumerate(B):
            s=W==i
            if s.any() and b in f: z[s]=(P[s]@(np.array(f[b])@iv[i]).T)[:,2]
        return float(np.percentile(z,.4))
    for c,f in clips.items():
        out[c]=f
        if c in skip: continue
        z=[low(x) for x in f]
        if min(z)>-.012: continue
        if c in loops: # the tip of a shoe may dip for an instant in a step: what counts is where the body stands most of the time
            q=min(0,float(np.median(z)))
            if q>-.012: continue
            dz=[q]*len(z)
        else: w=5; e=[min(0,min(z[max(0,i-w):i+w+1])) for i in range(len(z))]; dz=[sum(e[max(0,i-w):i+w+1])/len(e[max(0,i-w):i+w+1]) for i in range(len(e))]
        print('lift',c,round(min(dz),3)); out[c]=[{k:Matrix.Translation((0,0,-d))@M for k,M in x.items()} for x,d in zip(f,dz)]
    return out
