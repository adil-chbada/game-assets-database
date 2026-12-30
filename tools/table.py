#!/usr/bin/env python3
"""Writes docs/MODELS.md: every model before and after, from the data files. Run it after changing the library."""
import json,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=os.path.join(R,'model_library')
D=[json.load(open(f'{L}/{p}/model.json')) for p in json.load(open(L+'/index.json'))]
mb=lambda b:f'{b/1048576:.1f}'; k=lambda n:f'{n:,}'
o=['# Every model, before and after','','Video memory, triangles, draws and bones are read by Godot from the files, so they are the same on every machine. MB = video memory of textures and shape together.','','| Model | Style | Era | Triangles | Draws | Bones | MB | Licence |','|---|---|---|---|---|---|---|---|']
t={}
for d in D:
    a,b=d['versions'][0],d['versions'][-1]; two=len(d['versions'])>1 and d['origin']!='changed_from_ours'
    f=lambda x,g=k:(f'{g(x(a))} → {g(x(b))}' if two and x(a)!=x(b) else g(x(b)))
    v=lambda x:x.get('vram',{}).get('total',0)
    o.append(f"| {d['name_en']} | {d['style']} | {d['era']} | {f(lambda x:x['tris'])} | {f(lambda x:x['surfaces'])} | {f(lambda x:x['bones'])} | {f(v,mb)} | {d['licence']} |")
    if two:
        for K in ('all',d['style']+' '+d['kind']):
            s=t.setdefault(K,[0]*7); s[0]+=1
            for i,x in enumerate((lambda x:x['tris'],lambda x:x['surfaces'],v)): s[1+2*i]+=x(a); s[2+2*i]+=x(b)
o+=['','## Together','','| Group | Models | Triangles | Draws | MB |','|---|---|---|---|---|']
for K,s in t.items(): o.append(f'| {K} | {s[0]} | {k(s[1])} → {k(s[2])} | {s[3]} → {s[4]} | {mb(s[5])} → {mb(s[6])} |')
open(R+'/docs/MODELS.md','w').write('\n'.join(o)+'\n'); print('\n'.join(o[-len(t)-2:]))
