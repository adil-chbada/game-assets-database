# usage: anime.py <VRM name> <id> : VRoid sample (CC0) -> one skeleton with human names, two draws, one picture, face shapes, our clips
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,struct,re
from scipy.ndimage import distance_transform_edt as edt
SRC,ID=sys.argv[1:3]; F=f'/tmp/vr/{SRC}.glb'; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); FPS=30
b=open(F,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); VRM=J['extensions']['VRM']
COL={m['name']:m['vectorProperties'].get('_Color',[1,1,1,1]) for m in VRM['materialProperties']}
FI='Index Middle Little Ring'.split()
def human(x):
    m=re.match(r'J_Bip_([CLR])_(\w+?)(\d?)$',x)
    if not m: return None
    s={'C':'','L':'Left','R':'Right'}[m[1]]; k=m[2]; d=m[3]
    if k in FI: return s+k+{'1':'Proximal','2':'Intermediate','3':'Distal'}[d]
    if k=='Thumb': return s+k+{'1':'Metacarpal','2':'Proximal','3':'Distal'}[d]
    if k=='ToeBase': return s+'Toes'
    return s+k
def load():
    reset(); bpy.ops.import_scene.gltf(filepath=F)
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name]
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o not in ms: bpy.data.objects.remove(o)
    a.animation_data_clear(); R=Matrix.Rotation(math.pi,4,'Z') # it looks away from us: turn it round
    for m in ms: mw=m.matrix_world.copy(); m.parent=None; m.matrix_world=mw
    for o in [a]+ms: o.matrix_world=R@o.matrix_world
    for m in ms:
        if m.data.shape_keys: # transforms are applied by hand, shape keys stay
            M=m.matrix_world.copy(); 
            for kb in m.data.shape_keys.key_blocks:
                co=np.empty(len(kb.data)*3,'f'); kb.data.foreach_get('co',co); co=co.reshape(-1,3)@np.array(M)[:3,:3].T+np.array(M)[:3,3]; kb.data.foreach_set('co',co.astype('f').ravel())
            co=np.empty(len(m.data.vertices)*3,'f'); m.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)@np.array(M)[:3,:3].T+np.array(M)[:3,3]; m.data.vertices.foreach_set('co',co.astype('f').ravel()); m.matrix_world=Matrix()
        else: only(m); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    only(a); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    for m in ms: m.parent=a
    return a,ms
CL='idle walk run sprint jump_start jump_air jump_land punch hit death dance sit talk interact pick_up attack yes throw arms_crossed roll crouch crouch_walk phone hit_head knockback get_up push pistol_idle pistol_aim pistol_shoot pistol_reload'.split()
LOOPS=('idle','walk','run','sprint','jump_air','dance','sit','talk','arms_crossed','crouch','crouch_walk','phone','yes','push','pistol_idle','pistol_aim')
def clips_for(a):
    rest={human(b.name):a.matrix_world@b.matrix_local for b in a.data.bones if human(b.name)}; leg=(rest['LeftUpperLeg'].translation-rest['LeftLowerLeg'].translation).length+(rest['LeftLowerLeg'].translation-rest['LeftFoot'].translation).length
    C=calm(ual(CL,rest,list(rest),leg,FPS),rest,leg,LOOPS)
    up=Quaternion((1,0,0),math.radians(-11)) # the source skeleton hangs its head: ours looks ahead
    for f in C.values():
        for d in f: M=d['Head']; d['Head']=Matrix.LocRotScale(M.translation,up@M.to_quaternion(),None)
    return C,leg
stats={}
def turn(a,clips,hip): bake_clips(a,{k:(len(v),(lambda i,v=v: v[i])) for k,v in clips.items()},FPS,loc_bones=(hip,))
a,ms=load(); C,leg=clips_for(a); back={human(b.name):b.name for b in a.data.bones if human(b.name)}
turn(a,{k:[{back[b]:M for b,M in f.items()} for f in v] for k,v in C.items()},back['Hips'])
for m in ms:
    if m.data.shape_keys: m.shape_key_clear()
stats['v0']={'tris':sum(map(tris,ms)),'verts':sum(len(m.data.vertices) for m in ms),'bones':len(a.data.bones),'surfaces':sum(len(m.data.materials) for m in ms),'bytes':export(OUT+'v0.glb',[a]+ms)}
# ---------------- ours
a,ms=load(); face=[m for m in ms if m.name.startswith('Face')][0]; body=[m for m in ms if m.name.startswith('Body')][0]; hair=[m for m in ms if m not in(face,body)]
# faces of the skin that the clothes hide for good
import mathutils
from mathutils.bvhtree import BVHTree
me=body.data; skin=[i for i,x in enumerate(me.materials) if 'SKIN' in x.name]; cloth=[p.vertices[:] for p in me.polygons if p.material_index not in skin]
if cloth:
    vs=[v.co for v in me.vertices]; T=BVHTree.FromPolygons(vs,cloth); hid=set()
    sv={v for p in me.polygons if p.material_index in skin for v in p.vertices}
    for v in sv:
        q=me.vertices[v]; h=T.ray_cast(q.co-q.normal*.002,q.normal,.045)
        if h[0] is not None and h[3]>.0005: hid.add(v)
    nb={}
    for e in me.edges: nb.setdefault(e.vertices[0],[]).append(e.vertices[1]); nb.setdefault(e.vertices[1],[]).append(e.vertices[0])
    for k in range(2): hid={v for v in hid if all(x in hid for x in nb.get(v,[]))} # keep a margin, so nothing opens when it moves
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); dl=[f for f in bm.faces if f.material_index in skin and all(v.index in hid for v in f.verts)]; print('hidden skin',len(dl),'of',sum(1 for f in bm.faces if f.material_index in skin)); bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(me); bm.free()
print('PARTS',[(x.name,tris(x),[y.name for y in x.data.materials]) for x in [body,face]+hair])
for h in hair:
    only(h); md=h.modifiers.new('d','DECIMATE'); t=tris(h); md.ratio=min(1,max(.13,3000/max(t,1))) ; 
    while h.modifiers[0]!=md: bpy.ops.object.modifier_move_up(modifier=md.name)
    bpy.ops.object.modifier_apply(modifier=md.name)
hb=[i for i,x in enumerate(body.data.materials) if 'HairBack' in x.name]
if hb: # the hair at the nape lies on the skin: it stays as it is
    for p in body.data.polygons: p.select=p.material_index in hb
    old=set(bpy.data.objects); only(body); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); hair+=[o for o in bpy.data.objects if o not in old]
only(body); md=body.modifiers.new('d','DECIMATE'); md.ratio=min(1,max(.68,6200/max(tris(body),1)))
while body.modifiers[0]!=md: bpy.ops.object.modifier_move_up(modifier=md.name)
bpy.ops.object.modifier_apply(modifier=md.name)
# the face shapes a game needs, one name each
G={g['presetName']:g['binds'] for g in VRM['blendShapeMaster']['blendShapeGroups']}; kb=face.data.shape_keys.key_blocks; nv=len(face.data.vertices)
def co(k): x=np.empty(nv*3,'f'); k.data.foreach_get('co',x); return x
base=co(kb[0]); want={'blink':'blink','a':'mouth_open','joy':'happy','fun':'smile','angry':'angry','sorrow':'sad'}; shp={}
for g,nm in want.items():
    s=base.copy()
    for bd in G.get(g,[]): s+=(co(kb[bd['index']+1])-base)*bd['weight']/100
    if np.abs(s-base).max()>1e-5: shp[nm]=s
face.shape_key_clear(); face.shape_key_add(name='Basis')
for nm,s in shp.items(): k=face.shape_key_add(name=nm); k.data.foreach_set('co',s); k.value=0
# one picture: every texture gets its place
SZ=2048; atlas=np.zeros((SZ,SZ,4),'f'); slots=[]; seen={}
def area(kind): return {'Body':(512,1024),'Tops':(1024,1024),'Onepice':(1024,1024),'Onepiece':(1024,1024),'Bottoms':(512,512),'Shoes':(256,256),'HAIR':(512,1024),'FaceMouth':(256,256),'EyeIris':(512,256),'EyeHighlight':(256,128),'EyeWhite':(256,128),'EyeExtra':(256,128),'FaceBrow':(512,128),'FaceEyelash':(512,128),'FaceEyeline':(512,128),'Accessory':(256,256)}.get(kind)
allm=[]
for m in [body,face]+hair:
    for i,x in enumerate(m.data.materials): allm.append((m,i,x))
def kind(x):
    if x.endswith('HAIR') : return 'HAIR'
    k=re.sub(r'^[A-Z]+\d+_\d+_\d+_','',x).split('_')[0]; return k
req=[]
for m,i,x in allm:
    k=kind(x.name); s=area(k) or ((1024,1024) if k=='Face' else (512,512))
    im=[nd.image for nd in x.node_tree.nodes if nd.type=='TEX_IMAGE']; im=max(im,key=lambda q:q.size[0]*q.size[1]) if im else None
    req.append([m,i,x,k,s,im])
def pack(small):
    place={}; occ=np.zeros((SZ//128,SZ//128),bool); sz={}
    for r in req:
        w,h=r[4]
        if r[3] in small: w,h=(w//2,h) if w>=h and w>512 else (w//2,h//2) if w<=512 else (w,h//2)
        sz[r[2].name]=(w,h)
    for nm,(w,h) in sorted(sz.items(),key=lambda r:(-r[1][1],-r[1][0])):
        a_,b_=max(1,w//128),max(1,h//128); hit=None
        for y in range(SZ//128-b_+1):
            for x_ in range(SZ//128-a_+1):
                if not occ[y:y+b_,x_:x_+a_].any(): hit=(x_,y); break
            if hit: break
        if not hit: return None
        x_,y=hit; occ[y:y+b_,x_:x_+a_]=True; place[nm]=(x_*128,y*128,a_*128,b_*128)
    return place
for small in ((),('Bottoms','Accessory'),('Body','Bottoms','Accessory'),('Body','Bottoms','Accessory','EyeIris','FaceMouth','Shoes'),('Body','Bottoms','Accessory','EyeIris','FaceMouth','Shoes','Tops','Onepice','Onepiece')):
    place=pack(small)
    if place: print('packed with',small,'half size'); break
assert place
hm_=np.zeros((SZ//4,SZ//4),'uint8'); hl_=[]
for r in req:
    if 'HAIR' in r[2].name or 'HairBack' in r[2].name:
        x_,y_,w_,h_=[q//4 for q in place[r[2].name]]; hm_[y_:y_+h_,x_:x_+w_]=255; hl_.append(r[2].name)
Image.fromarray(hm_).save(OUT+'hairmask.png'); open(OUT+'hairnames.txt','w').write(str(hl_))
lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
def pix(im,w,h):
    A=np.empty(im.size[0]*im.size[1]*4,'f'); im.pixels.foreach_get(A); A=A.reshape(im.size[1],im.size[0],4)[::-1]
    return np.asarray(Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8'),'RGBA').resize((w,h),Image.LANCZOS)).astype('f')/255
cutm=set()
# the short hair at the back takes the colour of the rest of the hair
HB=[r for r in req if 'HairBack' in r[2].name]; HM=[r for r in req if 'HAIR' in r[2].name and 'HairBack' not in r[2].name]
def mean(r):
    P=pix(r[5],64,64); c=COL.get(r[2].name,[1,1,1,1]); q=P[...,3]>.5; return srgb(lin(P[...,:3][q].mean(0))*lin(np.array(c[:3])))
tone={}
def mean(r):
    P=pix(r[5],64,64); c=COL.get(r[2].name,[1,1,1,1]); q=P[...,3]>.5; return srgb(lin(P[...,:3][q].mean(0))*lin(np.array(c[:3])))
if HM and all(r[5] for r in HB+HM):
    h_=mean(HM[0])
    for r in HB+HM[1:]:
        g=mean(r); d=np.abs(g/g.max()-h_/h_.max()).max(); print('other hair',r[2].name,g.round(2),'hair',h_.round(2),'apart',round(float(d),2))
        if d>.25 and (r in HB or tone): tone[r[2].name]=(h_*.86,g.mean())
for m,i,x,k,s,im in req:
    X,Y,w,h=place[x.name]
    if x.name in seen: pass
    else:
        P=pix(im,w,h) if im else np.ones((h,w,4),'f'); c=COL.get(x.name,[1,1,1,1]); al=P[...,3].copy()
        ok=al>.35
        if ok.any() and not ok.all(): ix=edt(~ok,return_distances=False,return_indices=True); P=P[ix[0],ix[1]]
        P[...,:3]=srgb(lin(P[...,:3])*lin(np.array(c[:3]))); P[...,3]=al*c[3]
        if x.name in tone: P[...,:3]=np.clip(P[...,:3].mean(-1,keepdims=True)/tone[x.name][1]*tone[x.name][0],0,1)
        atlas[Y:Y+h,X:X+w]=P; seen[x.name]=(al<.5).mean()
    uv=m.data.uv_layers[0].data; U=[]
    for p in m.data.polygons:
        if p.material_index!=i: continue
        li=list(p.loop_indices); q=np.array([uv[l].uv[:] for l in li]); q-=np.floor(q.mean(0)); q[:,0]=np.clip(q[:,0],2.5/w,1-2.5/w); q[:,1]=np.clip(q[:,1],2.5/h,1-2.5/h); q[:,0]=(X+q[:,0]*w)/SZ; q[:,1]=1-(Y+(1-q[:,1])*h)/SZ
        U.append((li,q))
    m.data['_uv%d'%i]=0; m['x%d'%i]=1; slots.append((m,U))
for m,U in slots:
    uv=m.data.uv_layers[0].data
    for li,q in U:
        for l,c in zip(li,q): uv[l].uv=c
Image.fromarray((np.clip(atlas,0,1)*255+.5).astype('uint8'),'RGBA').save(TMP+'color.png'); print({k:(place[k],round(float(v),2)) for k,v in seen.items()})
CUT=lambda x: kind(x) in('HAIR','FaceBrow','FaceEyelash','FaceEyeline','EyeHighlight','EyeExtra','EyeIris') or (seen[x]>.02 and kind(x) not in('Body','Face','FaceMouth','EyeWhite','Shoes','Tops','Bottoms') and False)
solid=material(ID+'_solid',TMP+'color.png',rough=.9); cut=material(ID+'_cut',TMP+'color.png',alpha='MASK',rough=.9,double=True)
CLO=[x.name for _,_,x,k,_,_ in req if k in('Tops','Bottoms','Onepice','Onepiece','Accessory') and seen[x.name]>.02]; print('clothes with holes',CLO)
for m in [body,face]+hair:
    names=[x.name for x in m.data.materials]; idx=[1 if CUT(names[p.material_index]) or names[p.material_index] in CLO else 0 for p in m.data.polygons]; m.data.materials.clear(); m.data.materials.append(solid); m.data.materials.append(cut)
    for p,i in zip(m.data.polygons,idx): p.material_index=i
for m in [body]+hair: only(face); m.select_set(True); bpy.context.view_layer.objects.active=face; bpy.ops.object.join()
m=face; m.name='Body'; a.name='Skeleton'
only(m); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.object.mode_set(mode='OBJECT')
# only the bones of the body stay; what hung from the others goes to the nearest one kept
par={b.name:(b.parent.name if b.parent else None) for b in a.data.bones}; gone={}
for bn in par:
    if human(bn): continue
    p=par[bn]
    while p and not human(p): p=par[p]
    gone[bn]=p or 'J_Bip_C_Hips'
me=m.data; V=[dict() for _ in me.vertices]; gi={g.index:g.name for g in m.vertex_groups}
for v in me.vertices:
    d=V[v.index]
    for g in v.groups:
        nm=gi[g.group]; nm=human(gone.get(nm,nm)); d[nm]=d.get(nm,0)+g.weight
m.vertex_groups.clear(); vg={}
for i,d in enumerate(V):
    top=sorted(d.items(),key=lambda x:-x[1])[:4]; s=sum(w for _,w in top) or 1
    for nm,w in top:
        if w/s>.004: vg.setdefault(nm,m.vertex_groups.get(nm) or m.vertex_groups.new(name=nm)).add([i],w/s,'REPLACE')
only(a); bpy.ops.object.mode_set(mode='EDIT'); eb=a.data.edit_bones
eb['J_Bip_C_Hips'].parent=None
for x in gone: eb.remove(eb[x])
bpy.ops.object.mode_set(mode='OBJECT')
for x in a.data.bones: x.name=human(x.name)
C=lift(C,[m],{b.name:a.matrix_world@b.matrix_local for b in a.data.bones},LOOPS); turn(a,C,'Hips'); info={}
for c,f in C.items(): info[c]={'seconds':round((len(f)-1)/FPS,3),'loop':c in LOOPS,'speed':0}
SP=json.load(open('/home/user/tools/ual_speed.json')); kk=leg/.8276
for c in('walk','run','sprint'): info[c]['speed']=round(SP[c]*kk,3)
for c in('crouch_walk','push'): info[c]['speed']=round(ground_speed(a,[m],c,FPS)[0],3)
stats['v1']={'tris':tris(m),'verts':len(me.vertices),'bones':len(a.data.bones),'surfaces':2,'bytes':export(OUT+'v1.glb',[a,m],morph=True,export_morph_normal=False)}
stats['clips']=info; stats['shapes']=list(shp); stats['height']=round(max(v.co.z for v in me.vertices),3); json.dump(stats,open(OUT+'stats.json','w'),indent=1,default=float); print('DONE',ID,stats['v0'],stats['v1'],list(shp),{k:v for k,v in info.items() if v['speed']})
