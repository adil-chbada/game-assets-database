import json
S='/home/user/dl/src/'; C={}
KK={'idle':'Idle','walk':'Walking_A','walk_fast':'Walking_C','walk_back':'Walking_Backwards','run':'Running_A','jump_start':'Jump_Start','jump_air':'Jump_Idle','jump_land':'Jump_Land','attack':'1H_Melee_Attack_Slice_Diagonal','attack_chop':'1H_Melee_Attack_Chop','attack_spin':'2H_Melee_Attack_Spin','punch':'Unarmed_Melee_Attack_Punch_A','kick':'Unarmed_Melee_Attack_Kick','block':'Blocking','cast':'Spellcasting','cast_shoot':'Spellcast_Shoot','throw':'Throw','hit':'Hit_A','death':'Death_A','cheer':'Cheer','interact':'Interact','pick_up':'PickUp','use_item':'Use_Item','sit':'Sit_Chair_Idle','sit_floor':'Sit_Floor_Idle','dodge':'Dodge_Forward'}
def kk(f,pre,drop,loose,ske=False,h=1.55):
    c=dict(KK)
    if ske: c.update({'spawn':'Spawn_Ground_Skeletons','taunt':'Taunt','idle_alert':'Idle_Combat'})
    d='ks/addons/kaykit_character_pack_skeletons' if ske else 'kk/addons/kaykit_character_pack_adventures'
    return dict(file=S+d+f'/Characters/gltf/{f}.glb',height=h,drop=drop,loose=loose,clips=c,smooth=40,texsize=512,body=[f'{pre}_{x}' for x in('Body','Head','Skull','Head_Hooded','LegLeft','LegRight')])
C['knight']=kk('Knight','Knight',['1H_Sword_Offhand','2H_Sword','Badge_Shield','Rectangle_Shield','Spike_Shield'],{'1H_Sword':'Sword','Round_Shield':'Shield','Knight_Helmet':'Helmet','Knight_Cape':'Cape'})
C['mage']=kk('Mage','Mage',['1H_Wand','Spellbook_open'],{'2H_Staff':'Staff','Spellbook':'Book','Mage_Hat':'Hat','Mage_Cape':'Cape'})
C['barbarian']=kk('Barbarian','Barbarian',['1H_Axe_Offhand','2H_Axe','Mug'],{'1H_Axe':'Axe','Barbarian_Round_Shield':'Shield','Barbarian_Hat':'Hat','Barbarian_Cape':'Cape'})
C['ranger']=kk('Rogue_Hooded','Rogue',['1H_Crossbow','2H_Crossbow','Throwable','Knife_Offhand'],{'Knife':'Knife','Rogue_Cape':'Cape'})
C['skeleton_warrior']=kk('Skeleton_Warrior','Skeleton_Warrior',[],{'Skeleton_Warrior_Helmet':'Helmet'},True)
C['skeleton_mage']=kk('Skeleton_Mage','Skeleton_Mage',[],{'Skeleton_Mage_Hat':'Hat'},True)
Q=S+'q1/lowpoly-animated-farm-animal-pack/**/FBX/'
A={'idle':'Idle','walk':'WalkSlow','run':'Run','jump':'Jump','death':'Death'}
C['toon_cow']=dict(file=Q+'Cow.fbx',height=1.5,clips=A,smooth=30)
C['toon_horse']=dict(file=Q+'Horse.fbx',height=2.0,clips=A,smooth=30)
C['toon_zebra']=dict(file=Q+'Zebra.fbx',height=1.75,clips=A,smooth=30)
C['toon_cat']=dict(file=S+'q1/animated-animales-low-poly/**/FBX/Cat.fbx',height=.42,clips={'idle':'Idle','walk':'Walking'},smooth=30,speed={'walk':.45})
M={'idle':'Idle','walk':'Walk','jump':'Jump','dance':'Dance','bite':'Bite_Front','bite_place':'Bite_InPlace','hit':'HitRecieve','death':'Death','yes':'Yes','no':'No'}
def mon(n,h=1.25,clips=M): return dict(file=S+f'q2/textured-cute-monster-pack/**/FBX/{n}.fbx',tex=S+f'q2/textured-cute-monster-pack/**/Textures/{n}_Texture.png',height=h,clips=clips,texsize=512,smooth=60,speed={'walk':1.3})
for i,n in(('monster_yeti','Yeti'),('monster_alien','Alien'),('monster_cactus','Cactus'),('monster_ghost','Ghost'),('monster_demon','Demon'),('monster_panda','Panda')): C[i]=mon(n)
FL={'idle':'Flying','fly':'Flying','bite':'Bite_Front','death':'Death'}
C['monster_dragon']=mon('YellowDragon',1.3,{**FL,'hit':'HitRecieve'}); C['monster_bee']=mon('Bee',1.1,FL)
# --- more of the same packs (night of Dec 28)
for k,d in json.load(open('/home/user/tools/own_more.json')).items(): C.setdefault(k,{}).update(d) # settings found later, by looking
Q4=S+'q4/'
for i,n,h in(('toon_dog','Dog',.62),('toon_wolf','Wolf',.85)): C[i]=dict(file=Q4+f'animated-animales-low-poly/{n}.fbx',height=h,clips={'idle':'Idle'},smooth=30)
C['toon_fox']=dict(file=Q4+'animated-animales-low-poly/Wolf.fbx',height=.5,clips={'idle':'Idle'},smooth=30)
C['toon_eagle']=dict(file=Q4+'animated-animales-low-poly/Eagle.fbx',height=.42,clips={'idle':'Idle','fly':'Flying'},tris=3600,smooth=40)
for i,n,h in(('toon_pug','Pug',.42),('toon_pig','Pig',.75),('toon_sheep','Sheep',1.0),('toon_llama','Llama',1.75)): C[i]=dict(file=Q+n+'.fbx',height=h,clips={'idle':'Idle','jump':'Jump'},borrow=Q+'Cow.fbx',borrow_clips={'walk':'WalkSlow','run':'Run','death':'Death'},smooth=30)
SW={'idle':'Swim','swim':'Swim'}
for i,n,h in(('dolphin','Dolphin',.85),('shark','Shark',1.5),('whale','Whale',4.2),('manta_ray','Manta_ray',.5),('fish_grey','Fish1',.14),('fish_tall','Fish2',.24),('fish_striped','Fish3',.16)): C[i]=dict(file=Q4+f'animated-fish/{n}.fbx',height=h,clips={k:'Swim.001' if n=='Fish2' else 'Swim' for k in('idle','swim')},smooth=50,whole=1)
C['piranha']=dict(file=Q4+'animated-animales-low-poly/Piranha.fbx',height=.28,clips={'idle':'Swimming','swim':'Swimming','bite':'Bite'},smooth=45)
C['bat']=dict(file=Q4+'lowpoly-animated-monsters/Bat.fbx',height=.75,clips={'idle':'Bat_Flying','fly':'Bat_Flying','attack':'Bat_Attack','attack_two':'Bat_Attack2','hit':'Bat_Hit','death':'Bat_Death'},smooth=45)
C['dragon_small']=dict(file=Q4+'lowpoly-animated-monsters/Dragon.fbx',height=1.6,clips={'idle':'Dragon_Flying','fly':'Dragon_Flying','attack':'Dragon_Attack','attack_two':'Dragon_Attack2','hit':'Dragon_Hit','death':'Dragon_Death'},smooth=45)
C['slime']=dict(file=Q4+'lowpoly-animated-monsters/Slime.fbx',height=.75,clips={'idle':'Slime_Idle','walk':'Slime_Walk','attack':'Slime_Attack','death':'Slime_Death'},smooth=60,speed={'walk':.9})
C['robot_friend']=dict(file=Q4+'animated-lowpoly-robot/Robot.fbx',height=1.5,clips={'idle':'Robot_Idle','walk':'Robot_Walking','run':'Robot_Running','jump':'Robot_Jump','punch':'Robot_Punch','dance':'Robot_Dance','sit_down':'Robot_Sitting','stand_up':'Robot_Standing','thumbs_up':'Robot_ThumbsUp','wave':'Robot_Wave','yes':'Robot_Yes','no':'Robot_No','death':'Robot_Death'},smooth=35)
C['slime_king']=dict(C['slime'],height=2.3,colour={'Body':(.20,.05,.42)},crown=dict(r=.62,z=2.06,h=.55),speed={'walk':1.6})
C['dragon_boss']=dict(C['dragon_small'],height=4.6,colour={'Main':(.02,.075,.055),'Belly':(.55,.34,.10),'Wings':(.075,.022,.10),'Claws':(.75,.68,.52),'Eyes':(.95,.28,.02)})
K4=S+'k4/'; KM={'idle':'idle','walk':'walk','run':'sprint','crouch':'crouch','sit':'sit','drive':'drive','death':'die','pick_up':'pick-up','yes':'emote-yes','no':'emote-no','pistol_idle':'holding-right','pistol_shoot':'holding-right-shoot','rifle_idle':'holding-both','rifle_shoot':'holding-both-shoot','attack':'attack-melee-right','punch':'attack-melee-left','kick':'attack-kick-right','interact':'interact-right','wheelchair_sit':'wheelchair-sit','wheelchair_move':'wheelchair-move-forward'}
for l in open('/home/user/tools/kenney_people.txt'):
    i,f,h=l.split('|')[:3]; k=i.split('_')[0]
    C[i]=dict(file=K4+f'**/GLB format/{f}.glb',height=float(h),clips={'walk':'walk','run':'run'} if k=='pet' else {**KM,**({'jump':'jump','jump_air':'fall'} if k=='mini' else {})},texsize=512,smooth=35,whole=1,noscale=1)
    if k!='mini': C[i]['parts']=1
EY=dict(toon_pug=dict(bone='Head',y=.32,z=.60,r=.022,d=.9,plain=1),toon_pig=dict(bone='Head',y=.45,z=.62,r=.02,d=.8,plain=1),toon_sheep=dict(bone='Head',y=.42,z=.62,r=.025,d=.8),toon_llama=dict(bone='Head',y=.40,z=.55,r=.028,d=.6,plain=1),toon_dog=dict(bone='Bone.003',y=.45,z=.62,r=.022,d=.7),toon_wolf=dict(bone='Bone.003',y=.45,z=.60,r=.022,d=.7),toon_fox=dict(bone='Bone.003',y=.45,z=.60,r=.015,d=.7),dolphin=dict(y=.17,z=.40,r=.035,plain=1),shark=dict(y=.12,z=.42,r=.05,plain=1),whale=dict(y=.16,z=.40,r=.14,plain=1),manta_ray=dict(y=.10,z=.5,r=.03,plain=1),fish_grey=dict(y=.10,z=.52,r=.013),fish_tall=dict(y=.13,z=.52,r=.017),fish_striped=dict(y=.13,z=.52,r=.013),toon_eagle=dict(y=.12,z=.7,r=.02,plain=1))
for i,e in EY.items(): C[i]['eyes']=e
C['toon_pug']['noscale']=1
for i in('toon_dog','toon_wolf','toon_fox'): C[i]['yaw']=C['toon_cat']['yaw']
C['toon_eagle']['yaw']=180; C['toon_eagle']['colour']={'Beak':(.85,.52,.06),'Claws':(.75,.45,.06),'Head':(.88,.86,.80),'Wings':(.115,.060,.028)}
C['piranha']['colour']={'Black':(.015,.017,.02),'Brown':(.16,.20,.22),'LightYellow':(.72,.20,.05),'White':(.90,.88,.80)}
for i in('bat','dragon_small','dragon_boss'): C[i]['weld']={'Eyes':'Head'}
json.dump(C,open('/home/user/tools/own.json','w'),indent=1)
print(' '.join(C))
