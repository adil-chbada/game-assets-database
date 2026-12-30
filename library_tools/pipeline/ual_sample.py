import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import pickle,glob
A=glob.glob('/home/user/dl/src/q2/universal-animation-library/*/*/Godot/*.glb')[0]
B=glob.glob('/home/user/dl/src/q2/universal-animation-library-2/*/*/Unreal-Godot/UAL2_Standard.glb')[0]
W1={'Idle_Loop':'idle','Walk_Loop':'walk','Jog_Fwd_Loop':'run','Sprint_Loop':'sprint','Jump_Start':'jump_start','Jump_Loop':'jump_air','Jump_Land':'jump_land','Punch_Jab':'punch','Punch_Cross':'punch_cross','Hit_Chest':'hit','Death01':'death','Dance_Loop':'dance','Sitting_Idle_Loop':'sit','Idle_Talking_Loop':'talk','Interact':'interact','Roll':'roll','Crouch_Idle_Loop':'crouch','Crouch_Fwd_Loop':'crouch_walk','PickUp_Table':'pick_up','Sword_Attack':'attack','Swim_Fwd_Loop':'swim','Push_Loop':'push','Pistol_Idle_Loop':'pistol_idle','Pistol_Aim_Neutral':'pistol_aim','Pistol_Shoot':'pistol_shoot','Pistol_Reload':'pistol_reload','Hit_Head':'hit_head','Fixing_Kneeling':'kneel_work','Idle_Torch_Loop':'torch_idle'}
W2={'Zombie_Idle_Loop':'zombie_idle','Zombie_Walk_Fwd_Loop':'zombie_walk','Zombie_Scratch':'zombie_attack','OverhandThrow':'throw','Idle_FoldArms_Loop':'arms_crossed','Yes':'yes','Idle_TalkingPhone_Loop':'phone','TreeChopping_Loop':'chop','Walk_Carry_Loop':'carry','Consume':'eat','Slide_Loop':'slide','Sword_Regular_A':'swing_a','Sword_Regular_A_Rec':'swing_a2','Sword_Regular_B':'swing_b','Sword_Regular_B_Rec':'swing_b2','Melee_Hook':'hook','Melee_Hook_Rec':'hook2','Hit_Knockback':'knockback','LayToIdle':'get_up','Sword_Block':'block','Idle_Lantern_Loop':'lantern_idle'}
def std(n):
    n=n.replace('DEF-','').lower(); s=''
    for a in('.l','_l'):
        if n.endswith(a): s='Left'; n=n[:-2]
    for a in('.r','_r'):
        if n.endswith(a): s='Right'; n=n[:-2]
    m={'hips':'Hips','pelvis':'Hips','spine.001':'Spine','spine_01':'Spine','spine.002':'Chest','spine_02':'Chest','spine.003':'UpperChest','spine_03':'UpperChest','neck':'Neck','neck_01':'Neck','head':'Head'}
    if n in m: return m[n]
    m={'shoulder':'Shoulder','clavicle':'Shoulder','upper_arm':'UpperArm','upperarm':'UpperArm','forearm':'LowerArm','lowerarm':'LowerArm','hand':'Hand','thigh':'UpperLeg','shin':'LowerLeg','calf':'LowerLeg','foot':'Foot','toe':'Toes','ball':'Toes'}
    if n in m: return s+m[n]
    for f,F in(('thumb','Thumb'),('index','Index'),('middle','Middle'),('ring','Ring'),('pinky','Little')):
        if f in n:
            for i in(1,2,3):
                if f'0{i}' in n: return s+F+(('Metacarpal','Proximal','Distal') if f=='thumb' else ('Proximal','Intermediate','Distal'))[i-1]
out={}
for f,W in((A,W1),(B,W2)):
    reset(); bpy.ops.import_scene.gltf(filepath=f); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    mp={b.name:std(b.name) for b in a.data.bones}; print({k:v for k,v in mp.items() if not v})
    M=a.matrix_world; rest={v:(M@a.data.bones[k].matrix_local) for k,v in mp.items() if v}
    bpy.context.scene.render.fps=30
    fps=30
    a.animation_data_create()
    for t in a.animation_data.nla_tracks: t.mute=True
    for act,nm in W.items():
        ac=bpy.data.actions.get(act); 
        if not ac: print('missing',act); continue
        a.animation_data.action=ac; a.animation_data.action_slot=ac.slots[0]; f0,f1=[int(round(x)) for x in ac.frame_range]; fr=[]
        for i in range(f0,f1+1):
            bpy.context.scene.frame_set(i); fr.append({v:(M@a.pose.bones[k].matrix).copy() for k,v in mp.items() if v})
        out[nm]=dict(rest={k:[list(r) for r in v] for k,v in rest.items()},frames=[{k:[list(r) for r in v] for k,v in d.items()} for d in fr],loop='Loop' in act,src=act,lib='UAL1' if W is W1 else 'UAL2')
        print(nm,f0,f1,'hips',[round(x,2) for x in fr[0]['Hips'].translation],[round(x,2) for x in fr[-1]['Hips'].translation])
pickle.dump(out,open('/home/user/out/ual.pkl','wb'))
r=out['idle']['rest']; print({k:[round(v[i][3],2) for i in range(3)] for k,v in r.items() if 'Left' not in k or 'Arm' in k or 'Hand' in k})
