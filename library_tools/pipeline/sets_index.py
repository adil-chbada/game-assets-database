# kits and places: their model.json, card pictures and lines in the index. Run with -I after build_library.py
import json,os,re,shutil,sys
sys.path.insert(0,'/home/user/bv/lib/python3.11/site-packages')
from PIL import Image
R='/home/user/world/model_library/'
idx=json.load(open(R+'index.json')); idx=[p for p in idx if not p.startswith(('kits/','places/'))]
K={k['id']:k for k in json.load(open('/home/user/tools/kits.json'))}
K['effects']=dict(id='effects',repo='m',folder='effects',ar='مؤثرات: نار، دخان، انفجار، سحر',en='Effects: fire, smoke, explosions, magic',group='effects',era='any')
D='2026-12-28'
def _old(d):
    # what was measured before stays until it is measured again
    try: return json.load(open(d+'/model.json'))['versions'][-1].get('vram',{})
    except Exception: return {}
def size(d): return sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(d) for f in c if '/original' not in a and not f.endswith(('.import','.jpg')))
total=0
for id,k in K.items():
    d=R+'kits/'+id; info=json.load(open(d+'/kit.json')); P=info['pieces']; total+=len(P)
    im=Image.open(d+'/pieces.jpg'); im.thumbnail((1024,1024),Image.LANCZOS); im.save(d+'/card.jpg',quality=84)
    ken=k['repo']=='k'
    cand=[p for p in P if not p.get('clips') and max(p['size'])>0.02]
    if id=='effects': cand=[p for p in P if p['id'] in('fire','explosion','portal','shield_bubble','poison_cloud')]
    show=[cand[int((i+.5)*len(cand)/5)] for i in range(min(5,len(cand)))]
    ch=['كل قطعة تردات بالمتر، على قد الناس ديالنا','كل قطعة ولات مشهد بوحدها فيها الجسم اللي كيتوقف عليه اللاعب',
        'الطقم كامل كيتقاسم %d ديال المواد'%info['materials'],'زدنا شبكة واجدة باش ترسم الماب بالقطع (GridMap)']
    if info['surfaces_now']<info['surfaces_before']*.9: ch.insert(1,'جمعنا الألوان فالقطعة: من %d سطح لـ %d، يعني طلبات رسم قل'%(info['surfaces_before'],info['surfaces_now']))
    if id=='nature': ch.append('بدلنا الأخضر الفيروزي والبرتقالي بألوان ديال الطبيعة باش يمشيو مع الأطقم لخرين')
    if id=='buildings': ch.append('البنايات لبسناهم 10 ديال الألوان ديال صاحبهم')
    if id in('transport','turrets','rpg_items'): ch.append('الملف ما كانش كيهز الألوان كاملين، رجعناهم')
    n=len(P)
    m=dict(id=id,name_ar=k['ar'],name_en=k['en'],kind='kits',style='cartoon',era=k['era'],origin='downloaded_changed',author='Kenney' if ken else 'Quaternius',source='OpenGameArt',
      source_page='https://opengameart.org/content/'+k['folder'],mirror='https://github.com/zuujis-cc0/opengameart-%s-3d-art'%('kenney' if ken else 'quaternius'),source_file=k['folder'],downloaded=D,
      licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',commercial=True,redistribute=True,credit_required=False,credit_text=('Kenney (kenney.nl)' if ken else 'Quaternius')+' (not required)',moves_from=[],
      height=2.6,size=[3.6,2.6,1.6],flies=False,clips={},face_shapes=[],scene=id+'.tscn',group=k['group'],pieces=n,show=[dict(id=p['id'],size=p['size'],low=p['low'],at=p['at']) for p in show],
      verdict='%d قطعة على ستيل واحد، واجدة تركب بيها ماب'%n,
      versions=[dict(v=0,label='الأصلية',date=D,file='original/%s.zip'%id,bytes=os.path.getsize(d+'/original/%s.zip'%id) if os.path.exists(d+'/original/%s.zip'%id) else 0,changes=['كيف جات من عند صاحبها'],clips=[],tris=info['tris'],verts=0,bones=0,surfaces=info['surfaces_before'],vram={}),
                dict(v=1,label='ديالنا',date=D,file=id+'.tscn',bytes=size(d),changes=ch,clips=[],tris=info['tris'],verts=0,bones=0,surfaces=info['surfaces_now'],vram=info.get('vram') or _old(d))])
    if k['repo']=='m':
        m.update(origin='made',author='Kawakib',source='صايبناه هنا بـ Blender',source_page='',mirror='',source_file='tools/own_kits.py',licence='ديالنا',licence_url='',credit_text='')
        m['versions']=[dict(m['versions'][1],changes=['صايبناه كامل من الصفر، بالقياسات الحقيقية','كل قطعة مشهد بوحدها فيها الجسم اللي كيتوقف عليه اللاعب','الطقم كامل كيتقاسم %d ديال المواد'%info['materials']])]
    if id=='anime_town': m.update(style='anime',source='صايبناه هنا بـ Godot',source_file='tools/make_anime_kit.gd'); m['versions'][0]['changes']=['صايبناه كامل من الصفر: ديور، حانوت، مدرسة، أعمدة، قسم','الألوان والآجور والقرمود محسوبين بالكود، بلا حتى تصويرة وحدة','كل قطعة مشهد بوحدها فيها الجسم اللي كيتوقف عليه اللاعب']
    if id=='effects': m.update(source='صايبناه هنا بـ Godot',source_file='tools/make_effects.gd',verdict='32 مؤثر واجد، كيخدمو فالحاسوب والتلفون والمتصفح'); m['versions'][0]['changes']=['صايبناهم كاملين من الصفر، التصاور ديالهم حتى هي','كل واحد كيتزاد بسطر واحد: Effect.at(...)','جزيئات خفيفة كتخدم فالمتصفح']
    json.dump(m,open(d+'/model.json','w'),ensure_ascii=False,indent=1)
    open(d+'/%s.tscn'%id,'w').write('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://model_library/shared/kit.gd" id="1"]\n\n[node name="%s" type="Node3D"]\nscript = ExtResource("1")\nkit = "%s"\n'%(''.join(w.title() for w in id.split('_')),id))
    idx.append('kits/'+id)
PL=json.load(open('/home/user/tools/places.json'))
known={p.split('/')[-1]:p for p in idx}
for p in PL:
    id=p['id']; d=R+'places/'+id
    if not os.path.exists(d+'/place.json'): print('no place',id); continue
    info=json.load(open(d+'/place.json'))
    s='/tmp/s/cards/%s_0.jpg'%id
    if os.path.exists(s): im=Image.open(s); im.thumbnail((1024,576),Image.LANCZOS); im.save(d+'/card.jpg',quality=86)
    uses=info.get('uses',{}); kits=info.get('kits',{})
    au=set()
    for u in uses:
        q=R+known[u]+'/model.json' if u in known else None
        if q: au.add(json.load(open(q))['author'].split(' (')[0])
    au|={('Kenney' if K[k]['repo']=='k' else 'Quaternius') for k in kits}
    m=dict(id=id,name_ar=p['ar'],name_en=p['en'],kind='places',style=p['style'],era=p['era'],origin='assembled',author='حنا، بقطع ديال '+'، '.join(sorted(au)),source='مكتبتنا',source_page='',mirror='',source_file='',downloaded=D,
      licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',commercial=True,redistribute=True,credit_required=False,credit_text='',moves_from=[],
      height=2.6,size=[3.6,2.6,1.2],flies=False,clips={},face_shapes=[],scene=id+'.tscn',group='places',games=p['games'],things=info['things'],uses=uses,kits=kits,materials=info.get('materials',[]),spots=info['spots'],walk=info['walk'],low=info.get('low',0.0),light='night' if p.get('night') else 'inside' if p.get('inside') or p['cam'].startswith('inside') else 'day',around=p.get('around','#6f6a5c'),under=p.get('under','realistic' if p['style']=='realistic' else 'cartoon'),
      verdict='كيصلح لـ '+p['games'],
      versions=[dict(v=1,label='ديالنا',date=D,file=id+'.tscn',bytes=size(d),changes=['ركبناه من %d ديال القطع ديال المكتبة'%info['things'],'فيه بلايص البداية والعدو والحوايج، وطريق المشي ديال الأعداء واجدة'],clips=[],tris=info['tris'],verts=0,bones=0,surfaces=info['draws'],vram=info.get('vram') or _old(d))])
    json.dump(m,open(d+'/model.json','w'),ensure_ascii=False,indent=1); idx.append('places/'+id)
json.dump(idx,open(R+'index.json','w'),indent=0); print(len(idx),'entries,',len(K),'kits with',total,'pieces,',len(PL),'places')
