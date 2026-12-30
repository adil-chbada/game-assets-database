# prepares the kits: pictures into the library, the list of files and surfaces for make_kits.gd. Run with -I
import re,os,json,struct,shutil,sys,zipfile
sys.path.insert(0,'/home/user/bv/lib/python3.11/site-packages')
from PIL import Image
SC=dict(wear=1,spaceships=1,old_ships=1,board_games=1,sports=1,sea_floor=1,nature=3,city_roads=8,city_commercial=8,city_suburban=8,city_industrial=8,retro_urban=3.2,building=1,cars=1.75,toy_cars=4,racing=8,trains=2,boats=1,coaster=1.8,minigolf=1,marble=1,skate=1.5,arcade=2.4,shop=2,food=.4,platformer=1,tower_defense=2,hexagon=1,factory=1.4,prototype=2.6,survival=2.7,graveyard=2.5,holiday=2,castle=4,retro_medieval=3,fantasy_town=3,dungeon=1,cave=1,pirate=.8,space=2.5,space_station=3.2,blasters=1,village=1,fantasy_props=1,scifi=1,scifi_things=1,interior=.5,crops=1,rpg_items=.45,guns=.3,turrets=1,buildings=2.7,transport=1,tr=1)
LIB='/home/user/world/model_library/kits/'
def js(p):
    b=open(p,'rb').read()
    if b[:4]==b'glTF':
        n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n])
    return json.loads(b)
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
# our own greens and browns: the original's turquoise leaves and orange earth fit no other kit
NATURE=dict(grass=[.47,.69,.31],leafsGreen=[.36,.62,.27],leafsDark=[.20,.44,.30],leafsFall=[.86,.52,.20],dirt=[.62,.44,.30],dirtDark=[.50,.34,.23],wood=[.60,.40,.25],woodDark=[.45,.29,.18],woodBark=[.50,.35,.24],woodBarkDark=[.38,.26,.18],woodInner=[.83,.66,.45],stone=[.66,.68,.69],stoneDark=[.52,.54,.56],sand=[.88,.78,.56],water=[.32,.62,.74])
kits=[]
only=sys.argv[1:]
for l in open('/home/user/tools/kits.txt'):
    if l[0]=='#' or not l.strip(): continue
    id,r,d,pat,ar,en,group,era,_=l.rstrip('\n').split('|')
    base=f'/home/user/dl/kits/{r}/{d}'; F=[]
    for root,_,fs in os.walk(base):
        F+=[os.path.join(root,f) for f in fs if re.search(pat+'$',os.path.join(root,f),re.I)]
    F.sort(); mats={}; files=[]; seen=set(); out=LIB+id; tex=out+'/textures'
    if not only or id in only: os.makedirs(tex,exist_ok=True)
    allpic={x:os.path.join(a,x) for a,_,c in os.walk(base) for x in c if x.lower().endswith(('.png','.jpg'))}
    def pic(p,normal=False):
        n=slug(os.path.splitext(os.path.basename(p))[0]); o=f'{tex}/{n}.png'
        if not os.path.exists(o):
            im=Image.open(p); im.load()
            if im.mode=='P': im=im.convert('RGBA' if 'transparency' in im.info else 'RGB')
            if im.mode=='RGBA' and im.getextrema()[3][0]>250: im=im.convert('RGB')
            if max(im.size)>1024: im=im.resize([max(1,round(x*1024/max(im.size))) for x in im.size],Image.LANCZOS)
            im.save(o)
        return n
    for f in F:
        n=slug(os.path.splitext(os.path.basename(f))[0])
        while n in seen: n+='_b'
        seen.add(n); files.append([n,f])
        if f.lower().endswith('.fbx') or (only and id not in only): continue
        j=js(f); here=os.path.dirname(f)
        def tx(ref):
            if not ref: return None
            im=j['images'][j['textures'][ref['index']]['source']]; p=os.path.join(here,re.sub('%20',' ',im['uri']))
            if not os.path.exists(p): p=allpic.get(os.path.basename(p),p)
            if not os.path.exists(p): print('no picture',id,im['uri']); return None
            return pic(p)
        for m in j.get('materials',[]):
            if m['name'] in mats: continue
            p=m.get('pbrMetallicRoughness',{})
            mats[m['name']]=dict(color=p.get('baseColorFactor',[1,1,1,1]),metal=p.get('metallicFactor',1),rough=p.get('roughnessFactor',1),base=tx(p.get('baseColorTexture')),orm=tx(p.get('metallicRoughnessTexture')),normal=tx(m.get('normalTexture')),emit=m.get('emissiveFactor'),emit_tex=tx(m.get('emissiveTexture')),alpha=m.get('alphaMode','OPAQUE'),two=m.get('doubleSided',False))
    # these older kits wrote screen colours where the format wants light values, so they came out pale
    if id in ('nature','space','racing'):
        for m in mats.values(): m['srgb']=True
    if id=='nature':
        for n,c in NATURE.items():
            if n in mats: mats[n]['color'][:3]=c
    def M(c,**k): return dict(dict(color=list(c)+([1] if len(c)==3 else []),metal=0,rough=.7,base=None,orm=None,normal=None,emit=None,emit_tex=None,alpha='OPAQUE',two=False,srgb=True),**k)
    if id=='rpg_items':
        mats=dict(Glass=M([.80,.91,.95,.38],alpha='BLEND',rough=.1),Liquid_Cyan=M([.18,.75,.82]),Liquid_Green=M([.30,.72,.28]),Liquid_Magenta=M([.80,.22,.62]),Liquid_Red=M([.80,.13,.14]),Liquid_Yellow=M([.95,.74,.16]))
    if id=='interior':
        mats=dict(Glass=M([.80,.91,.95,.32],alpha='BLEND',rough=.1),Light=M([1,.94,.80],emit=[1,.86,.62]),Mirror=M([.86,.90,.92],metal=1,rough=.05,emit=[.0,.0,.06]))
    if id=='transport':
        dark=[.13,.16,.20]; tyre=[.10,.10,.11]; grey=[.45,.47,.50]; lamp=[.98,.90,.62]
        mats={k:M(v) for k,v in dict(Windows=dark,Bumper=grey,Lights=lamp,Material=tyre,Wheel=tyre,Grey=grey,Red=[.78,.16,.15],White=[.93,.93,.91],Yellow=[.95,.68,.13],Orange=[.93,.42,.12],Green=[.16,.65,.30],Black=[.12,.12,.13],Bike=[.75,.20,.18],Handle=[.15,.15,.16],Border=[.80,.14,.14],Sign=[.94,.94,.92],Pole=[.55,.57,.60]).items()}
        mats.update({'bus/Top':M([.20,.44,.72]),'bus/Bottom':M([.92,.92,.90]),'bus/Details':M([.30,.32,.35]),'schoolbus/Details':M(tyre),'Material.001':M([.20,.48,.66]),'Material.002':M(tyre),'Material.003':M([.15,.12,.11]),'Material.005':M(tyre),'taxi/Material.003':M([.96,.72,.14]),'train/Outside':M([.86,.87,.88]),'train/Top':M([.30,.55,.62]),'trafficlight/TrafficLight':M([.20,.22,.24]),'trafficlight/Yellow':M([.96,.75,.15])})
    fit=dict(bus=8,schoolbus=7.5,ambulance=6,taxi=4.6,train=10,bicycle=1.8,squareframebicycle=1.8,trafficcone=.75,trafficlight=3.4,trafficsign1=2.5,trafficsign2=2.5,trafficsign3=2.5) if id=='transport' else {}
    if id=='turrets': mats=dict(Dark=M([.24,.27,.31],rough=.5),Light=M([.55,.58,.60],rough=.5),Red=M([.75,.22,.16]))
    if id=='spaceships': # one picture for each ship, on a material with the same name everywhere
        mats={}
        for n,f in files:
            t=[x for x in sorted(allpic) if x.lower().startswith(n)]; mats[n+'/Texture']=M([1,1,1],base=pic(allpic[t[0]])) if t else print('no picture',n)
        fit=dict(bob=7,challenger=10,dispatcher=9,executioner=11,imperial=22,insurgent=12,omen=14,pancake=8,spitfire=9,striker=9,zenith=13)
    if id=='old_ships':
        w=[.42,.26,.15]; mats={k:M(v) for k,v in dict(DarkWood=[.33,.20,.12],Wood=[.52,.34,.20],LightWood=[.68,.48,.30],Sail=[.90,.86,.76],Fabric=[.90,.86,.76],C5B99A=[.77,.73,.60],Steel=[.55,.58,.62],Black=[.12,.12,.13],F2F2F2=[.95,.95,.95],Red=[.78,.18,.15],DarkRed=[.55,.12,.10],White=[.95,.95,.93]).items()}; mats['cruiseship/Texture']=M([.30,.52,.68])
        fit=dict(boat=3.6,boatwsail=6,cruiseship=90,lifeboat=5,sail_ship=26,viking_boat=17)
    look=None
    if id=='buildings':
        look=[]
        for x in sorted(allpic):
            if re.match(r'Texture_(?!Signs|Casino)',x): mats[x[:-4]]=M([1,1,1],base=pic(allpic[x])); look.append(x[:-4])
    kits.append(dict(look=look,fit=fit,id=id,repo=r,folder=d.strip('/'),ar=ar,en=en,group=group,era=era,scale=SC[id],files=files,mats=mats))
    if r!='m' and (not only or id in only):
        os.makedirs(out+'/original',exist_ok=True); z=f'{out}/original/{id}.zip'
        if not os.path.exists(z):
            keep=set(F)|{os.path.join(a,x) for a,_,c in os.walk(base) for x in c if re.search('licen',x,re.I) or x.endswith('.bin')}
            with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as Z:
                for f in sorted(keep): Z.write(f,os.path.relpath(f,base))
        for a,_,c in os.walk(base):
            for x in c:
                if re.search('licen',x,re.I): shutil.copy(os.path.join(a,x),out+'/LICENSE.txt')
    print(id,len(files),len(mats),len(os.listdir(tex)) if os.path.isdir(tex) else 0,flush=True)
if only:
    old=json.load(open('/home/user/tools/kits.json')); new={k['id']:k for k in kits if k['id'] in only}; kits=[new.pop(k['id'],k) for k in old]+list(new.values())
json.dump(kits,open('/home/user/tools/kits.json','w'),ensure_ascii=False)
