# turns props3.txt into settings for static.py: how many triangles and how big a picture each thing deserves by its size
import json,re,os
C={}
for l in open('/home/user/tools/props3.txt'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    id,src,ar,en,g,era,rx=l.split('|',6); o=json.load(open(f'/tmp/phi/{src}.json')); o=[x for x in o if re.search(rx,x[0])]; assert o,l
    # objects that stand apart are a set: keep them where they are
    d=max(max(x[3][i]+x[2][i] for x in o)-min(x[3][i] for x in o) for i in range(3)); t=sum(x[1] for x in o)
    want=700 if d<.25 else 1500 if d<.7 else 2600 if d<1.6 else 4500 if d<4 else 9000 if d<13 else 26000
    if g=='weapons': want=max(want,2600)
    if len({m for x in o for m in x[4]})>2: want=int(want*1.4)
    C[id]=dict(file=f'/home/user/dl/ph/{src}/1k/{src}_1k.gltf',mesh=[x[0] for x in o],tris=want,texsize=256 if d<.2 else 512 if d<1.7 else 1024,metal=True,keepn=True,size=round(d,2),had=t)
MORE={'crate_bread':7000,'mirror':4000,'chair_plastic':3000,'crate_plastic':3500,'basket':4000,'flashlight':3500,'plant_pot_big':6000,'plant_pot':4500,'light_tube':1200}
for k,v in MORE.items(): C[k]['tris']=v
C['fire_escape']['asm']=[['modular_fire_escape_platform_bottom',0,0,0],['modular_fire_escape_railing_bottom',0,0,-1.0],['modular_fire_escape_stairs',0,0,-1.98],['modular_fire_escape_platform_middle',0,0,-4.0],['modular_fire_escape_railing_middle',0,0,-5.0],['modular_fire_escape_platform_railing',0,0,-4.88]]
C['bench_street']['asm']=[['seat',0,0,0],['seat_back',0,0,0],['crossbar',0,0,0],['legs_single',.40,0,0],['legs_single',1.72,0,0],['arm_rest_01',.30,0,0],['arm_rest_01',2.02,0,0],['back_support_r',.20,0,0],['back_support_l',-.2,0,0]]
json.dump(C,open('/home/user/tools/props3.json','w'),indent=0); print(len(C),'props')
