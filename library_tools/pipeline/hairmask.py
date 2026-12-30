# usage: hairmask.py <id> ... : finds the hair that is painted on the head's own picture, so that it can take another colour together with the strips
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
def raster(uv,P,W,H):
    # position of every texel; triangles in uv, simple barycentric fill
    out=np.full((H,W,P.shape[2]),np.nan)
    q=np.stack([uv[...,0]*W,(1-uv[...,1])*H],-1)
    for t,p in zip(q,P):
        lo=np.maximum(np.floor(t.min(0)-1).astype(int),0); hi=np.minimum(np.ceil(t.max(0)+1).astype(int),[W,H])
        if (hi<=lo).any(): continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5); a,b,c=t; d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; w=1-u-v; e=-.04
        m=(u>=e)&(v>=e)&(w>=e); r=out[lo[1]:hi[1],lo[0]:hi[0]]; r[m]=(u[...,None]*p[0]+v[...,None]*p[1]+w[...,None]*p[2])[m]
    return out
FAIR={'woman_pink':.066,'woman_boots':.066,'girl_blonde':.062}
for ID in sys.argv[1:]:
    O=f'/home/user/out/{ID}/'; reset(); bpy.ops.import_scene.gltf(filepath=O+'v1.glb')
    a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; m=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices)); me=m.data
    im=Image.open(O+'tex/color.jpg').convert('RGB'); W,H=im.size[0]//2,im.size[1]//2; A=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(float)/255
    eyes=[a.data.bones[b].head_local for b in('LeftEye','RightEye')]; E=(eyes[0]+eyes[1])/2; hd=m.vertex_groups['Head'].index
    ok=set(m.vertex_groups[g].index for g in('Head','Neck','LeftEye','RightEye','Jaw') if g in m.vertex_groups)
    ink=np.array([sum(g.weight for g in v.groups if g.group in ok) for v in me.vertices]); co=np.array([m.matrix_world@v.co for v in me.vertices]); no=np.array([v.normal for v in me.vertices])
    hair_mat=[i for i,x in enumerate(me.materials) if '_hair' in x.name]
    F=[p for p in me.polygons if p.material_index not in hair_mat and min(ink[v] for v in p.vertices)>.5]
    uvl=me.uv_layers[0].data; uv=np.array([[uvl[l].uv[:] for l in p.loop_indices] for p in F]); P=np.array([[np.r_[co[v],no[v]] for v in p.vertices] for p in F])
    R=raster(uv,P,W,H); y=R[...,1]; z=R[...,2]-E.z; x=R[...,0]-E.x; ny=R[...,4]; f=-(y-E.y)   # f: how far in front of the eyes (negative: behind)
    skin=(np.abs(x)<.05)&(z<-.018)&(z>-.045)&(f>-.03); top=(z>.055)&(f<-.075)|(z>0)&(f<-.13)
    if skin.sum()<20 or top.sum()<20: print(ID,'no head',skin.sum(),top.sum()); json.dump({'hair':0},open(O+'hair.json','w')); continue
    s=np.median(A[skin],0); h=np.median(A[top],0); d=np.linalg.norm(s-h); L=np.array([.3,.6,.1])
    t=((A-h)@(s-h))/max(d*d,1e-6); off=np.linalg.norm((A-h)-t[...,None]*(s-h),axis=2)
    k=np.clip((.62-t)/.27,0,1); k=k*k*(3-2*k)*np.clip((.34-off)/.12,0,1)
    ax=np.abs(x); face=(ax<.058)&(f>-.05)&(z<.036)|(z<-.012)&(f>-.052)|(z<-.045)&(f>-.085)|(z<-.075)&(f>-.115)|((z<-.13)&(f>-.06) if ID[:4] in('woma','girl','nurs','para','doct') or 'woman' in ID else (z<-.095)); 
    if ID in FAIR: # fair hair is too near the colour of the skin: where it grows says more than its colour
        ss=lambda q:np.clip(q,0,1); up=ss((z-FAIR[ID]+.35*np.maximum(-f-.02,0))/.012+.5)*ss((z-.02)/.02); back=ss((-f-.088)/.012+.5); ear=(ax>.066)&(f>-.112)&(f<-.055)&(z<.012)&(z>-.06); k=np.maximum(k*(z>-.02),np.maximum(up,back)); k[ear]=0
    k[face|np.isnan(y)]=0
    strips=bool(hair_mat); cover=float(((k>.5)&(z>.0)).sum()/max((z>.0).sum(),1))
    good=d>.09 and cover>.25
    # spread over the seams so no thin line keeps the old colour
    if good:
        ins=~np.isnan(y); ix=distance_transform_edt(~ins,return_distances=False,return_indices=True); near=distance_transform_edt(~ins)<5; k=np.where(ins,k,np.where(near,k[ix[0],ix[1]],0)); k=np.clip(gaussian_filter(k,.7),0,1)
        Image.fromarray((k*255).astype('uint8')).save(O+'hairmask.png')
        lvl=float(np.average((A**2.2)@L,weights=k+1e-9))
    json.dump({'hair':int(good),'level':round(lvl,4) if good else 0,'strips':strips},open(O+'hair.json','w')); print(ID,'painted',good,'cover %.2f'%cover,'apart %.2f'%d,'strips',strips,'hair',np.round(h,2),'skin',np.round(s,2))
