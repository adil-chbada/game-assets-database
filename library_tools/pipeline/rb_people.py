# usage: rb_people.py <Folder/Name> <id> <m|f>
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,glob
src,ID,G=sys.argv[1:4]; DEAD=ID.startswith('zombie'); R='/home/user/dl/rbf/Assets/'; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True)
CL={'idle':'static/idle_neutral_01','look_around':'static/idle_look_around_01','walk':'xy/walk_neutral_01','walk_fast':'xy/walk_fast_01','run':'xy/run_neutral_01','sprint':'xy/run_fast_01',
 'talk':'static/gestic_talk_neutral_01','wave':'static/wave_01','dance':'static/dancing_cool','sit':'static/sit_chair_idle_neutral_01','cheer':'static/cheer_01','clap':'static/claphands_01'}
MAXF=150
if DEAD: CL={'run':'xy/run_neutral_01'}
N={'Pelvis':'Hips','Spine':'Spine','Spine1':'Chest','Spine2':'UpperChest','Neck':'Neck','Head':'Head','REye':'RightEye','LEye':'LeftEye','MJaw':'Jaw'}
F={'0':'Thumb','1':'Index','2':'Middle','3':'Ring','4':'Little'}
for s,S in (('L','Left'),('R','Right')):
    N.update({f'{s} Clavicle':S+'Shoulder',f'{s} UpperArm':S+'UpperArm',f'{s} Forearm':S+'LowerArm',f'{s} Hand':S+'Hand',f'{s} Thigh':S+'UpperLeg',f'{s} Calf':S+'LowerLeg',f'{s} Foot':S+'Foot',f'{s} Toe0':S+'Toes'})
    for d,n in F.items():
        seg=('Metacarpal','Proximal','Distal') if d=='0' else ('Proximal','Intermediate','Distal')
        for k,x in enumerate(('','1','2')): N[f'{s} Finger{d}{x}']=S+n+seg[k]
# ---- clips: sample world rotations
def sample(rel):
    kind,nm=rel.split('/'); f=R+f'Animations/all_animations_max_motextr_{kind}/{G}_{nm}.max.fbx'
    reset(); bpy.ops.import_scene.fbx(filepath=f); a=bpy.data.objects['Bip01']; s=bpy.context.scene
    act=[x for x in bpy.data.actions if x.name.startswith('Bip01|')][0]; f0,f1=[int(round(x)) for x in act.frame_range]
    n=min(f1-f0+1,MAXF+1); fr=[]
    for i in range(n):
        s.frame_set(f0+i); W=a.matrix_world
        d={}
        for b in a.pose.bones:
            k=b.name.replace('Bip01 ','')
            M=W@b.matrix; d[k]=Matrix.LocRotScale(M.translation,M.to_quaternion(),None)
        fr.append(d)
    leg=(fr[0]['L Thigh'].translation-fr[0]['L Calf'].translation).length+(fr[0]['L Calf'].translation-fr[0]['L Foot'].translation).length
    return fr,leg,f1-f0+1
data={c:sample(r) for c,r in CL.items()}
info={}
def prep(fr,leg,full,tleg,cname):
    k=tleg/leg; n=len(fr); p0=fr[0]['Pelvis'].translation.copy(); p1=fr[-1]['Pelvis'].translation.copy()
    move=(p1-p0); move.z=0; loco=cname in('walk','walk_fast','run','sprint')
    speed=move.length*k/((n-1)/30) if loco else 0
    info[cname]={'seconds':round((n-1)/30,3),'loop':cname not in('wave','cheer'),'speed':round(speed,3)}
    out=[]
    for i,d in enumerate(fr):
        e={}; t=i/(n-1)
        for b,M in d.items():
            M=M.copy()
            if b=='Pelvis':
                q=M.translation.copy()
                if loco: q=q-move*t
                q-=Vector((p0.x,p0.y,0)); M.translation=Vector((q.x*k,q.y*k,q.z*k))
            e[b]=M
        out.append(e)
    # close the loop: spread the seam over the last frames for clips that were cut or do not close
    if info[cname]['loop']:
        m=min(12,n//3)
        for b in out[0]:
            a0,a1=out[0][b],out[-1][b]
            if a0.to_quaternion().rotation_difference(a1.to_quaternion()).angle>0.02 or (b=='Pelvis' and (a0.translation-a1.translation).length>0.004):
                for j in range(m):
                    w=(j+1)/m; w=w*w*(3-2*w); X=out[n-m+j][b]
                    out[n-m+j][b]=Matrix.LocRotScale(X.translation.lerp(a0.translation,w),X.to_quaternion().slerp(a0.to_quaternion(),w),None)
    return out
def loadchar():
    reset(); bpy.ops.import_scene.fbx(filepath=R+f'Avatars/{src}/Export/{src.split("/")[1]}.fbx')
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; pre=a.name; a.name='Bip01'
    if pre!='Bip01':
        for b in a.data.bones: b.name=b.name.replace(pre,'Bip01',1)
        for o in bpy.data.objects:
            if o.type=='MESH':
                for g in o.vertex_groups: g.name=g.name.replace(pre,'Bip01',1)
    m=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
    for o in list(bpy.data.objects):
        if o not in(a,m): bpy.data.objects.remove(o)
    a.animation_data_clear()
    for pb in a.pose.bones: pb.matrix_basis=Matrix()
    mw=m.matrix_world.copy(); m.parent=None; m.matrix_world=mw
    only(a); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    only(m); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m.parent=a; 
    for md in m.modifiers: 
        if md.type=='ARMATURE': md.object=a
    a.name='Skeleton'; m.name='Body'
    return a,m
def tleg(a):
    h=lambda n:a.data.bones['Bip01 '+n].head_local
    return (h('L Thigh')-h('L Calf')).length+(h('L Calf')-h('L Foot')).length
T=R+f'Avatars/{src}/Textures/'; files={os.path.basename(p):p for p in glob.glob(T+'*.tga')}
def tx(slot,kind):
    slot=slot.replace('equpiment','equipment')
    c=[p for n,p in files.items() if f'{slot}_{kind}' in n]; return c[0] if c else None
def rough(spec): # specular map -> roughness
    a=np.asarray(spec.convert('L')).astype(float)/255; return (np.clip(0.93-0.75*a,0.35,0.95)*255).astype('uint8')
def normal_std(im): return im.convert('RGB')
stats={}
EX='jump_start jump_air jump_land punch hit death roll pick_up attack throw crouch crouch_walk hit_head knockback get_up eat kneel_work torch_idle carry push pistol_idle pistol_aim pistol_shoot pistol_reload'.split()
KID=src.startswith('Children')
if KID: EX=[x for x in EX if x not in 'punch hit death attack hit_head knockback pistol_idle pistol_aim pistol_shoot pistol_reload'.split()]
LOOP=('jump_air','crouch','crouch_walk','torch_idle','carry','push','pistol_idle','pistol_aim','zombie_idle','zombie_walk')
if DEAD: EX='zombie_idle zombie_walk zombie_attack hit hit_head knockback get_up death eat'.split()
PAR={'Spine':'Hips','Chest':'Spine','UpperChest':'Chest','Neck':'UpperChest','Head':'Neck'}
for s_ in('Left','Right'): PAR.update({s_+'Shoulder':'UpperChest',s_+'UpperArm':s_+'Shoulder',s_+'LowerArm':s_+'UpperArm',s_+'Hand':s_+'LowerArm',s_+'UpperLeg':'Hips',s_+'LowerLeg':s_+'UpperLeg',s_+'Foot':s_+'LowerLeg'})
def extra(a,inv):
    rest={}
    for b in a.data.bones:
        k=inv(b.name)
        if k: rest[k]=a.matrix_world@b.matrix_local
    leg=(rest['LeftUpperLeg'].translation-rest['LeftLowerLeg'].translation).length+(rest['LeftLowerLeg'].translation-rest['LeftFoot'].translation).length
    u=ual(EX,rest,list(rest),leg,30); back={inv(b.name):b.name for b in a.data.bones if inv(b.name)}
    u={c:(f if c in LOOP else soften(place(f,rest,{**{b:('LeftHand' if b.startswith('Left') else 'RightHand') for b in rest if any(q in b for q in('Thumb','Index','Middle','Ring','Little'))},**PAR}),.40*leg/.83)) for c,f in u.items()}
    if DEAD:
        # a quick one: the legs of a run under the arms of the dead
        R=P['run']; Z=u['zombie_walk']; n=len(R); g=[]
        lean=Quaternion((1,0,0),math.radians(9))
        for i,d in enumerate(R):
            x=i/(n-1)*(len(Z)-1); z=Z[int(round(x))%len(Z)]; W={}
            for b,M in d.items():
                k=N.get(b)
                if k: W[k]=M
            for b,M in z.items():
                if not('Leg' in b or 'Foot' in b or 'Toes' in b or b=='Hips'): W[b]=Matrix.LocRotScale(M.translation,lean@M.to_quaternion(),None)
            g.append(W)
        u['run']=g; u={{'zombie_idle':'idle','zombie_walk':'walk','zombie_attack':'attack'}.get(c,c):f for c,f in u.items()}
    LP=set(LOOP)|({'idle','walk','run'} if DEAD else set()); u=lift(u,[m],rest,LP,names=inv)
    for c,f in u.items(): info[c]={'seconds':round((len(f)-1)/30,3),'loop':c in LOOP or c in('idle','walk','run') and DEAD,'speed':info['run']['speed'] if c=='run' else round({'crouch_walk':.72,'walk':.6,'carry':1.0,'push':.6}.get(c,0)*leg/.8298,3)}
    return {c:(len(f),(lambda f:lambda i:{back[b]:M for b,M in f[i].items() if b in back})(f)) for c,f in u.items()}
# ---------- v0 : as it came
a,m=loadchar(); L=tleg(a); mats=[x.name for x in m.data.materials]; stats['mats']=mats
print('MATS',mats,list(files))
def slotof(n):
    return n.split('_')[-1] if n.split('_')[-1] in('body','head','opacity') else '_'.join(n.split('_')[1:])
for i,n in enumerate(mats):
    s=slotof(n); c=tx(s,'color'); assert c,(n,s); im=load_img(c); al='opacity' in s; p=TMP+f'v0_{s}_c'+('.png' if al else '.jpg'); im.save(p,quality=95) if not al else im.save(p)
    nn=tx(s,'normal'); pn=None
    if nn: pn=TMP+f'v0_{s}_n.jpg'; normal_std(load_img(nn)).save(pn,quality=95)
    sp=tx(s,'specular'); ps=None
    if sp: r=rough(load_img(sp)); ps=TMP+f'v0_{s}_r.jpg'; Image.fromarray(np.dstack([r*0+255,r,r*0])).save(ps,quality=95)
    m.data.materials[i]=material(s,p,pn,ps,'BLEND' if al else None,double=al)
stats['v0']={'tris':tris(m),'verts':len(m.data.vertices),'bones':len(a.data.bones),'surfaces':len(mats)}
P={c:prep(*data[c],L,c) for c in CL}
clips={c:(len(P[c]),(lambda c:lambda i:{'Bip01 '+b:M for b,M in P[c][i].items() if 'Bip01 '+b in a.data.bones})(c)) for c in CL}
V0L=os.environ.get('V0LITE')
clips.update({} if V0L else extra(a,lambda n:N.get(n.replace('Bip01 ',''))))
if V0L: clips={c:clips[c] for c in('idle','walk','run')}
bake_clips(a,clips,loc_bones=('Bip01 Pelvis',)); stats['v0']['bytes']=export(OUT+'v0.glb',[a,m])
# ---------- v1 : ours
a,m=loadchar()
keep={'Bip01 '+k:v for k,v in N.items()}
only(a); bpy.ops.object.mode_set(mode='EDIT'); eb=a.data.edit_bones
for s in 'LR':
    eb[f'Bip01 {s} Thigh'].parent=eb['Bip01 Pelvis']; eb[f'Bip01 {s} Clavicle'].parent=eb['Bip01 Spine2']
drop={}
for b in list(eb):
    if b.name not in keep:
        p=b.parent
        while p.name not in keep: p=p.parent
        drop[b.name]=p.name
for b in drop: 
    for c in eb[b].children: c.parent=eb[drop[b]]
    eb.remove(eb[b])
bpy.ops.object.mode_set(mode='OBJECT')
vg=m.vertex_groups
for v in m.data.vertices:
    for g in list(v.groups):
        n=vg[g.group].name
        if n in drop: vg[drop[n]].add([v.index],g.weight,'ADD')
for n in drop:
    if n in vg: vg.remove(vg[n])
for b in a.data.bones: 
    o=b.name; b.name=keep[o]
    if o in vg: vg[o].name=keep[o]
# merge body+head in one 2048x1024 sheet
op=[i for i,n in enumerate(mats) if 'opacity' in n]; so=[i for i in range(len(mats)) if i not in op]; k=len(so)
uv=m.data.uv_layers[0].data; S=1024
# body and head get 1024 each, small things (helmet, belt, stethoscope) share a narrow column
big=[i for i in so if slotof(mats[i]) in('body','head')]; small=[i for i in so if i not in big]; so=big+small; H=S//2
BOX={i:(S*j,0,S) for j,i in enumerate(big)}; BOX.update({i:(S*len(big)+H*(j//2),H*(j%2),H) for j,i in enumerate(small)}); SW=S*len(big)+H*((len(small)+1)//2)
sheet={x:Image.new('RGB',(SW,S)) for x in 'cn'}; sr=np.zeros((S//2,SW//2,3),'uint8'); sr[...,0]=255; sr[...,1]=200
for j,i in enumerate(so):
    s=slotof(mats[i]); X,Y,Z=BOX[i]; print('slot',j,s,BOX[i]); sheet['c'].paste(load_img(tx(s,'color'),(Z,Z)).convert('RGB'),(X,Y))
    nn=tx(s,'normal'); sheet['n'].paste(normal_std(load_img(nn,(Z,Z))) if nn else Image.new('RGB',(Z,Z),(128,128,255)),(X,Y))
    sp=tx(s,'specular')
    if sp: sr[Y//2:(Y+Z)//2,X//2:(X+Z)//2,1]=rough(load_img(sp,(Z//2,Z//2)))
    for p in m.data.polygons:
        if p.material_index==i:
            for l in p.loop_indices: u=uv[l].uv; uv[l].uv=((X+min(max(u.x,0.002),0.998)*Z)/SW,1-(Y+(1-min(max(u.y,0.002),0.998))*Z)/S)
if DEAD:
    import undead; opts=json.loads(os.environ.get('DEAD','{}')); sheet['c'],sr=undead.paint(m,a,sheet['c'],sr,mats=so,**opts)
if DEAD: sheet['n']=sheet['n'].resize((SW//2,S//2),Image.LANCZOS)
sheet['c'].save(TMP+'color.jpg',quality=92); sheet['n'].save(TMP+'normal.jpg',quality=93); Image.fromarray(sr).save(TMP+'orm.jpg',quality=92)
newm=[material(ID+'_skin_cloth',TMP+'color.jpg',TMP+'normal.jpg',TMP+'orm.jpg')]
idx=[p.material_index for p in m.data.polygons]
if op:
    s=slotof(mats[op[0]]); im=load_img(tx(s,'color')); im=im.resize((im.size[0]//2,im.size[1]//2),Image.LANCZOS).convert('RGBA')
    # colour spread under the see-through part, so far away the hair does not turn dark or light at its edges
    from scipy.ndimage import distance_transform_edt as edt
    hp=np.asarray(im).copy(); ok=hp[...,3]>150; ix=edt(~ok,return_distances=False,return_indices=True); hp[...,:3]=hp[ix[0],ix[1],:3]; im=Image.fromarray(hp); im=im.resize((im.size[0]//2,im.size[1]//2),Image.LANCZOS) if DEAD and im.size[0]>300 else im; im.save(TMP+'hair.png')
    newm.append(material(ID+'_hair',TMP+'hair.png',alpha='MASK',rough=0.75,double=True))
m.data.materials.clear()
for x in newm: m.data.materials.append(x)
for p,i in zip(m.data.polygons,idx): p.material_index=1 if i in op else 0
if DEAD and tris(m)>5200:
    d=m.modifiers.new('less','DECIMATE'); d.ratio=5000/tris(m); m.modifiers.move(len(m.modifiers)-1,0); only(m); bpy.ops.object.modifier_apply(modifier='less')
only(m); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
stats['v1']={'tris':tris(m),'verts':len(m.data.vertices),'bones':len(a.data.bones),'surfaces':len(newm)}
clips={c:(len(P[c]),(lambda c:lambda i:{N[b]:M for b,M in P[c][i].items() if b in N})(c)) for c in CL}
clips.update(extra(a,lambda n:n)); bake_clips(a,clips); stats['v1']['bytes']=export(OUT+'v1.glb',[a,m]); stats['clips']=info
stats['height']=round(max(v.co.z for v in m.data.vertices),3)
json.dump(stats,open(OUT+'stats.json','w'),indent=1); print('DONE',ID,stats['v0'],stats['v1'],info)
