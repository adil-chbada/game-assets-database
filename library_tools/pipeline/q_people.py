# usage: q_people.py <Name> <id>   (Quaternius "Ultimate Animated Character Pack")
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,glob
src,ID=sys.argv[1:3]; F=glob.glob(f'/home/user/dl/src/q1/animated-characters-pack/**/FBX/{src}.fbx',recursive=True)[0]; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); K=1.74/3.24
def load():
    reset(); bpy.ops.import_scene.fbx(filepath=F); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]; return a,ms
stats={}
a,ms=load(); own=sample_clips(a); own={k:[{b:scale_mat(M,K) for b,M in f.items()} for f in v] for k,v in own.items()}
flatten(a,ms,K); bake_full(a,own,24); stats['v0']={'tris':sum(map(tris,ms)),'verts':sum(len(m.data.vertices) for m in ms),'bones':len(a.data.bones),'surfaces':sum(len(m.data.materials) for m in ms)}
only(ms[0]); bpy.ops.object.shade_flat(); stats['v0']['bytes']=export(OUT+'v0.glb',[a]+ms); print([b.name+'<'+(b.parent.name if b.parent else '-') for b in a.data.bones])
# ours
a,ms=load(); flatten(a,ms,K); m=ms[0]
N={'Hips':'Hips','Abdomen':'Spine','Torso':'Chest','Neck':'Neck','Head':'Head'}
for s,S in(('L','Left'),('R','Right')): N.update({f'Shoulder.{s}':S+'Shoulder',f'UpperArm.{s}':S+'UpperArm',f'LowerArm.{s}':S+'LowerArm',f'Fist.{s}':S+'Hand',f'UpperLeg.{s}':S+'UpperLeg',f'LowerLeg.{s}':S+'LowerLeg',f'Foot.{s}':S+'Foot'})
have=[b.name for b in a.data.bones]; assert all(n in have for n in N),[n for n in N if n not in have]
only(a); bpy.ops.object.mode_set(mode='EDIT'); eb=a.data.edit_bones
for s in 'LR': eb[f'Foot.{s}'].parent=eb[f'LowerLeg.{s}']; eb[f'UpperLeg.{s}'].parent=eb['Hips']
eb['Hips'].parent=None
gone={}
for b in list(eb):
    if b.name not in N:
        p=b.parent
        while p and p.name not in N: p=p.parent
        gone[b.name]=p.name if p else 'Hips'
for b in gone: eb.remove(eb[b])
bpy.ops.object.mode_set(mode='OBJECT')
for g in list(m.vertex_groups):
    if g.name in gone:
        t=m.vertex_groups[gone[g.name]]
        for v in m.data.vertices:
            for q in v.groups:
                if q.group==g.index and q.weight>0: t.add([v.index],q.weight,'ADD')
        m.vertex_groups.remove(g)
for b in a.data.bones:
    o=b.name; b.name=N[o]
    if o in m.vertex_groups: m.vertex_groups[o].name=N[o]
a.name='Skeleton'; m.name='Body'
rest={b.name:a.matrix_world@b.matrix_local for b in a.data.bones}; order=[b.name for b in a.data.bones]
leg=(rest['LeftUpperLeg'].translation-rest['LeftLowerLeg'].translation).length+(rest['LeftLowerLeg'].translation-rest['LeftFoot'].translation).length
CL='idle walk run sprint jump_start jump_air jump_land punch hit death dance sit talk interact pick_up attack yes throw arms_crossed roll crouch crouch_walk hit_head knockback get_up push kneel_work torch_idle pistol_idle pistol_aim pistol_shoot pistol_reload'.split()
if 'zombie' in ID: CL+=' zombie_idle zombie_walk zombie_attack eat' if isinstance(CL,str) else ['zombie_idle','zombie_walk','zombie_attack','eat']
clips=calm(ual(CL,rest,order,leg),rest,leg,('idle','walk','run','sprint','jump_air','dance','sit','talk','arms_crossed','yes','crouch','crouch_walk','push','torch_idle','pistol_idle','pistol_aim'),24)
o2={'Victory':'cheer','Walk_Carry':'carry'}
for k,v in o2.items(): clips[v]=[{N[b]:M for b,M in f.items() if b in N} for f in own[k]]
# our colours: skin of a person in place of plain black, dark eyes in place of white, real shoes
TONE=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
fix={k:tuple(v) for k,v in TONE.items()}
shoe=bpy.data.materials.new('Shoe'); fix['Shoe']=tuple(TONE.get('Shoe',(.05,.03,.02))); 
import bmesh
for S_ in('Left','Right'): # the source has no feet: a small shoe, tied to the foot bone
    h=a.data.bones[S_+'Foot'].head_local; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1)
    for v in bm.verts:
        z=v.co.z; v.co=Vector((v.co.x*.078*(1-.12*max(0,z)),v.co.y*.128,max(z,-.55)*.075)); v.co+=Vector((h.x,h.y-.045,.075*.55))
    me=bpy.data.meshes.new('shoe'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('shoe',me); bpy.context.scene.collection.objects.link(o); me.materials.append(shoe)
    o.vertex_groups.new(name=S_+'Foot').add(list(range(len(me.vertices))),1,'ADD'); only(m); o.select_set(True); bpy.context.view_layer.objects.active=m; bpy.ops.object.join()
if TONE.get('Top'): # bare skin of the body becomes a cloth top
    t_=bpy.data.materials.new('Top'); m.data.materials.append(t_); ti=len(m.data.materials)-1; vg_={g.index:g.name for g in m.vertex_groups}
    for q in m.data.polygons:
        if m.data.materials[q.material_index].name.startswith('Skin'):
            w={}
            for v in q.vertices:
                for g in m.data.vertices[v].groups: w[vg_[g.group]]=w.get(vg_[g.group],0)+g.weight
            if max(w,key=w.get) in('Hips','Spine','Chest','LeftShoulder','RightShoulder'): q.material_index=ti
names_=[x.name.split('.')[0] if x else '' for x in m.data.materials]; hc=[fix.get(x.name,base_colour(x)) for x in m.data.materials if x and x.name.split('.')[0]=='Hair']
n=palette(m,TMP+'palette.png',fix)
if hc: # the squares of the palette that are hair, so that it can take another colour
    from PIL import Image as I_
    pw=I_.open(TMP+'palette.png').size; im_=I_.new('L',pw,0); [im_.paste(255,(i*8,0,i*8+8,8)) for i,x in enumerate(names_) if x=='Hair']; im_.save(OUT+'hairmask.png'); json.dump({'hair':1,'level':round(.2126*hc[0][0]+.7152*hc[0][1]+.0722*hc[0][2],4),'strips':False},open(OUT+'hair.json','w'))
m.data.materials.clear(); mt=material(ID,TMP+'palette.png',rough=.82); m.data.materials.append(mt)
for nd in mt.node_tree.nodes:
    if nd.type=='TEX_IMAGE': nd.interpolation='Closest'
only(m)
if tris(m)<1: pass
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); 
if 'zombie' in ID:
    for old,new in(('zombie_idle','idle'),('zombie_walk','walk'),('zombie_attack','attack')): clips[new]=clips.pop(old)
clips=lift(clips,[m],rest,('idle','walk','run','sprint','jump_air','dance','sit','talk','arms_crossed','carry','yes','crouch','crouch_walk','push','torch_idle','pistol_idle','pistol_aim'),skip=('jump_air','walk','run','sprint'))
bake_clips(a,{k:(len(v),(lambda i,v=v: v[i])) for k,v in clips.items()},24); info={}
for c,f in clips.items(): info[c]={'seconds':round((len(f)-1)/24,3),'loop':c in('idle','walk','run','sprint','jump_air','dance','sit','talk','arms_crossed','carry','yes','crouch','crouch_walk','push','torch_idle','pistol_idle','pistol_aim'),'speed':0}
SP=json.load(open('/home/user/tools/ual_speed.json')); kk=leg/.8276
for c in('walk','run','sprint'): info[c]['speed']=round(SP[c]*kk,3) if not(c=='walk' and 'zombie' in ID) else round(ground_speed(a,[m],c,24)[0],3)
for c in('crouch_walk','push'): info[c]['speed']=round(ground_speed(a,[m],c,24)[0],3)
info['carry']['speed']=round(ground_speed(a,[m],'carry',24)[0],3)
stats['v1']={'tris':tris(m),'verts':len(m.data.vertices),'bones':len(a.data.bones),'surfaces':1,'bytes':export(OUT+'v1.glb',[a,m])}
stats['clips']=info; stats['height']=round(max(v.co.z for v in m.data.vertices),3); json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats['v0'],stats['v1'],{k:v for k,v in info.items() if v['speed']})
