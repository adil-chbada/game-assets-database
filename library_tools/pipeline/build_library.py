# out/* -> world/model_library/<kind>/<id>/ : <id>.glb (ours), original/<id>_v0.glb, model.json ; clip names get "-loop" so Godot loops them by itself
import sys,json,os,struct,shutil,glob
sys.path.insert(0,'/home/user/tools'); from meta import M,D,V2,D2,N3
W='/home/user/world/model_library/'; O='/home/user/out/'
def glb(p,q,loops=None,ren=None):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); rest=b[20+n:]
    for i,a in enumerate(j.get('animations',[])):
        nm=(ren or {}).get(a['name'],a['name']); a['name']=nm+('-loop' if loops and nm in loops else '')
    j['asset']['generator']='models-library'
    s=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); s+=b' '*((4-len(s)%4)%4)
    os.makedirs(os.path.dirname(q),exist_ok=True); out=struct.pack('<III',0x46546C67,2,12+8+len(s)+len(rest))+struct.pack('<II',len(s),0x4E4F534A)+s+rest
    if not os.path.exists(q) or open(q,'rb').read()!=out: open(q,'wb').write(out)
    im=[(x['name'],) for x in j.get('images',[])]; return len(out),im,j
# speeds read from the feet themselves in Godot (tools/walk_test.gd), where the first reading was off
SPD={**{i:({'walk':1.0,'run':2.6} if i[0]=='m' else {'walk':round(.5+.5*float(h),2),'run':round(1.4+1.2*float(h),2)}) for i,_,h in(l.split('|')[:3] for l in open('/home/user/tools/kenney_people.txt')) if i[0] in 'mp'},'robot_friend':{'run':2.11},'toon_pug':{'walk':.16},'toon_sheep':{'walk':.62},'toon_llama':{'walk':.82},'toon_pig':{'walk':.41},**{l.split('|')[0]:{'run':3.31,'sprint':3.67} for l in open('/home/user/tools/toon_people.txt')},**{k:{'run':3.31,'sprint':3.67} for k in('toon_man','toon_woman','toon_worker')},'toon_zebra':{'run':3.28},'toon_cow':{'run':2.14,'walk':.72},'toon_horse':{'run':3.83},'skeleton_warrior':{'walk_fast':.41},'skeleton_mage':{'walk_fast':.41},**{k:{'walk':.99} for k in('zombie_man','zombie_office','zombie_doctor','zombie_qamis','zombie_seller','zombie_runner')},'zombie_woman':{'walk':1.02}}
# heads that are covered: a hat, a helmet, a scarf; or no hair at all
NOHAIR=set('lumberjack woman_hijab woman_abaya girl_hijab man_ghutra man_qamis worker_hivis mechanic soldier police_officer firefighter special_police guard surgeon cook pilot carpenter man_hooded zombie_qamis zombie_seller zombie_man zombie_office zombie_doctor zombie_woman zombie_runner'.split())
def put(a,b):
    if not os.path.exists(b) or open(a,'rb').read()!=open(b,'rb').read(): shutil.copyfile(a,b)
OWN=json.load(open('/home/user/tools/own.json')); idx=[]
only=sys.argv[1:]
for id,m in M.items():
    p=O+id+'/stats.json'; D=N3.get(id,'2026-12-27')
    if not os.path.exists(p): print('no',id); continue
    s=json.load(open(p)); d=f'{W}{m["kind"]}/{id}/'; loops=[k for k,v in s['clips'].items() if v['loop']]
    ren={}
    if id in OWN: ren={v:k for k,v in reversed(list(OWN[id]['clips'].items()))}
    if id.startswith(('toon_','t_')) and m['kind'] in('people','creatures'): ren={'Idle':'idle','Walk':'walk','Punch':'punch','RecieveHit':'hit','PickUp':'pick_up','Victory':'cheer','Defeat':'death','Walk_Carry':'carry'}
    b1,i1,j1=glb(O+id+'/v1.glb',d+id+'.glb',loops); made=not os.path.exists(O+id+'/v0.glb'); base=m.get('base')
    if not made:
        vf=f'original/{id}_v0.glb' if not base else f'../{base}/original/{base}_v0.glb'; b0,i0,j0=glb(O+(base or id)+'/v0.glb',d+vf,loops,ren); c0=[a['name'].replace('-loop','') for a in j0.get('animations',[])]
    [s['clips'][c].update(speed=v) for c,v in SPD.get(id,{}).items() if c in s['clips']]; S=m['src']; ours_moves=m['kind']=='animals' and m['style']=='realistic'
    data=dict(id=id,name_ar=m['name_ar'],name_en=m['name_en'],kind=m['kind'],style=m['style'],era=m['era'],origin=m['origin'] if m.get('origin') else 'made' if made else ('changed_from_ours' if base else 'downloaded_changed'),author=S['author'],source=S['source'],source_page=S['page'],mirror=S.get('mirror',''),source_file=m['file'],downloaded=D,licence=S['licence'],licence_url=S['licence_url'],commercial=True,redistribute=True,credit_required=S['credit'],credit_text=S['credit_text'],moves_from=m['moves'],height=.4 if m.get('group')=='hands' else round(s['height'],3),flies=id in('drone_eye','alien_eyes','alien_cyclops','monster_bee'),clips=s['clips'],face_shapes=s.get('shapes',[]),scene=f'{id}.tscn',verdict=m['verdict'],**{k:m[k] for k in('group','materials','uses','spots') if k in m},
      versions=([] if made else [dict(v=0,label='الأصلية',date=D,file=vf,bytes=b0,changes=['كيف جات من عند صاحبها، تحولت غير لـ GLB وتردات بالمتر'] if not base else ['هي نفس الأصلية ديال '+M[base]['name_ar']],clips=c0,**{k:s['v0'][k] for k in('tris','verts','bones','surfaces')})])+[
                dict(v=1,label='ديالنا',date=D,file=f'{id}.glb',bytes=b1,changes=m['changes'],clips=list(s['clips']),**{k:s['v1'][k] for k in('tris','verts','bones','surfaces')})])
    if m.get('group'): data['group']=m['group']
    if m.get('floats'): data['floats']=m['floats']
    if id in V2: # version 1 stays, beside the original
        now=data['versions'].pop(); kept=[]
        if not os.path.isdir('/home/user/lib_v1'): kept=[v for v in json.load(open(d+'model.json'))['versions'] if v['v']==1 and v['file'].startswith('original/')]
        if not kept:
            L='/home/user/lib_v1/'+m['kind']+'/'+id+'/'; o1=json.load(open(L+'model.json'))['versions'][-1]; assert o1['v']==1; shutil.copyfile(L+id+'.glb',d+f'original/{id}_v1.glb'); kept=[{**o1,'file':f'original/{id}_v1.glb'}]
        v1=kept[0]; v1['label']='النسخة 1'; now.update(v=2,label='النسخة 2، ديالنا دابا',date=D2,changes=V2[id]); data['versions']+=[v1,now]
    hj=json.load(open(O+id+'/hair.json')) if os.path.exists(O+id+'/hair.json') else {}
    if os.path.exists(O+id+'/tex/paintmask.jpg'): put(O+id+'/tex/paintmask.jpg',d+id+'_paintmask.jpg'); data['paint']=s['paint']
    if hj.get('hair') and id not in NOHAIR: data['hair']=True; data['hair_level']=hj['level']; put(O+id+'/hairmask.png',d+id+'_hairmask.png')
    else:
        data['hair']=False
        if os.path.exists(d+id+'_hairmask.png'): os.remove(d+id+'_hairmask.png')
    old=d+'model.json'
    if os.path.exists(old):
        o=json.load(open(old))
        for a in o.get('versions',[]):
            for b in data['versions']:
                if a['v']==b['v'] and 'vram' in a and 'vram' not in b: b['vram']=a['vram']
    json.dump(data,open(old,'w'),ensure_ascii=False,indent=1); idx.append(f'{m["kind"]}/{id}')
json.dump(idx,open(W+'index.json','w'),indent=0); print(len(idx),'models'); 
