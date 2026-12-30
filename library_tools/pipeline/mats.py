# shared surfaces: model_library/materials/<id>/ : colour, normal, roughness ; one texture = <size> metres
import sys,json,os; sys.path.insert(0,'/home/user/tools')
from PIL import Image
import numpy as np, glob
P='/home/user/dl/ph/'; W='/home/user/world/model_library/materials/'; I=json.load(open('/home/user/tools/ph_info.json')); idx=[]
def put(im,p,q):
    t=p+'.tmp.jpg'; im.save(t,quality=q); 
    if os.path.exists(p) and open(p,'rb').read()==open(t,'rb').read(): os.remove(t)
    else: os.replace(t,p)
def one(id,ar,en,use,size,c,n,r,src,cs=1024,ns=1024,tint=None,metal=False,base=None):
    d=W+id+'/'; os.makedirs(d,exist_ok=True); c=Image.open(c).convert('RGB').resize((cs,cs),Image.LANCZOS)
    if tint: # another paint on the same wall: light and dirt stay
        A=np.asarray(c).astype('f')/255; L=A@np.array([.3,.6,.1],'f'); m=L.mean(); k=(L/m)[...,None]; out=np.array(tint,'f')*np.clip(k,0,1.5)**1.1; c=Image.fromarray((np.clip(out,0,1)*255).astype('uint8'))
    put(c,d+id+'_color.jpg',90)
    if not base:
        put(Image.open(n).convert('RGB').resize((ns,ns),Image.LANCZOS),d+id+'_normal.jpg',90); a=np.array(Image.open(r).convert('RGB').resize((512,512),Image.LANCZOS)); a[...,0]=255; a[...,2]=a[...,2] if metal else 0; put(Image.fromarray(a),d+id+'_orm.jpg',88)
    q=I[src]; json.dump(dict(id=id,name_ar=ar,name_en=en,use=use,metres=size,origin='downloaded_changed',author=q['by']+' (Poly Haven)',source='Poly Haven',source_page=f'https://polyhaven.com/a/{src}',mirror='https://github.com/zuujis-cc0/'+q['repo'],licence='CC0 1.0',licence_url='https://polyhaven.com/license',commercial=True,redistribute=True,credit_required=False,downloaded='2026-12-28',base=base or '',metallic=metal),open(d+'material.json','w'),ensure_ascii=False,indent=1); idx.append(id)
for l in open('/home/user/tools/mats.txt'):
    id,src,ar,size,use=l.split(); f=P+src+'/1k/'+src
    q='1k'
    if not os.path.exists(f+'_diff_1k.jpg'):
        q='2k'; f=P+src+'/2k/'+src
        g=[glob.glob(f+'*'+x+'*2k*') for x in('diff','nor_gl','arm')]
        if not all(g): print('no',id,g); continue
        F_=[x[0] for x in g]
    else: F_=[f+'_diff_1k.jpg',f+'_nor_gl_1k.jpg',f+'_arm_1k.jpg']
    one(id,ar.replace('_',' '),I[src]['name'] if src in I else src.replace('_',' ').title(),use,float(size),*F_,src,metal='metal' in id or id=='corrugated')
A=P+'modular_urban_apartments_facade/1k/textures/modular_urban_apartments_facade_'; F=P+'modular_factory_facade/1k/textures/modular_factory_facade_'; T=P+'modular_fort_01/1k/textures/modular_fort_01_'
def kit(id,ar,en,f,src,**k): one(id,ar,en,'kit',0,f+'_diff_1k.jpg',f+'_nor_gl_1k.jpg',f+'_arm_1k.jpg',src,**k)
S='modular_urban_apartments_facade'; kit('kit_apart_plaster','صباغة ديال العمارة','Apartment plaster',A+'plaster',S); kit('kit_apart_trim1','زواق ديال العمارة','Apartment trim',A+'trim_01',S); kit('kit_apart_trim2','زواق ديال العمارة 2','Apartment trim 2',A+'trim_02',S); kit('kit_apart_objects','بيبان وشراجم ديال العمارة','Apartment doors and windows',A+'objects',S)
for i,ar,t in(('white','بيضا',(.74,.71,.65)),('ochre','صفرا',(.70,.57,.38)),('rose','وردية',(.64,.45,.38)),('blue','زرقا',(.40,.50,.58)),('sage','خضرا',(.48,.53,.43))): kit('kit_apart_plaster_'+i,'صباغة '+ar+' ديال العمارة','Apartment plaster, '+i,A+'plaster',S,tint=t,base='kit_apart_plaster')
S='modular_factory_facade'
for a,ar in(('brick','ياجور ديال المعمل'),('doors','بيبان ديال المعمل'),('garage','ريدو ديال المعمل'),('trim_01','حواشي ديال المعمل'),('windows','شراجم ديال المعمل')): kit('kit_factory_'+a.replace('_01',''),ar,'Factory '+a,F+a,S,metal=a!='brick')
S='modular_fort_01'
for a,ar in(('plaster','جبص ديال القلعة'),('trim','حواشي ديال القلعة'),('wall','حيط ديال القلعة')): kit('kit_fort_'+a,ar,'Fort '+a,T+a,S)
json.dump(idx,open(W+'materials.json','w'),indent=0); print(len(idx),'materials')
