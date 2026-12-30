# usage: coats.py <new id> ... : other animals from ours: a new coat painted on the body itself, a little of the shape, the size
import sys; sys.path.insert(0,'/home/user/tools')
from moves import *
from mathutils import noise as N
import json,shutil,numpy as np
from PIL import Image,ImageFilter
NEW=dict(wolf=('dog',1.06),boar=('pig',1.02),zebra=('donkey',.92),crow=('sparrow',2.7),horse_white=('horse',1.0),bear_none=None)
def lum(c): return (c*np.array([.3,.59,.11])).sum(-1,keepdims=True)
def fbm(p,s): return np.array([N.fractal(Vector(q)*s,1,2,4) for q in p])
def raster(m,W,H,S,eye,only=None):
    """for every pixel of the picture: where on the body it is and which way it looks"""
    P=np.full((S,S,3),np.nan,np.float32); Nn=np.zeros((S,S,4),np.float32); uv=m.data.uv_layers[0].data; M=m.matrix_world; m.data.calc_loop_triangles()
    for t in m.data.loop_triangles:
        if only is not None and t.material_index!=only: continue
        q=np.array([uv[l].uv[:] for l in t.loops]); q=np.c_[(q[:,0]%1.0001)*S,(1-q[:,1]%1.0001)*S]; v=np.array([(M@m.data.vertices[i].co)[:] for i in t.vertices]); n=np.array([(*m.data.vertices[i].normal,eye[i]) for i in t.vertices])
        x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,S)
        if x1<=x0 or y1<=y0: continue
        X_,Y_=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(X_-q[2,0])+(q[2,0]-q[1,0])*(Y_-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X_-q[2,0])+(q[0,0]-q[2,0])*(Y_-q[2,1]))/d; c=1-a-b; k=(a>-.12)&(b>-.12)&(c>-.12); w=np.stack([a,b,c],-1)[k]
        P[y0:y1,x0:x1][k]=w@v; Nn[y0:y1,x0:x1][k]=w@n
    return P,Nn
def coat(ID,C,P,Nn,bb):
    """C colours 0..1 of the source, P where, bb the box of the body"""
    ok=~np.isnan(P[...,0]); p=np.nan_to_num(P); lo,hi=bb; u=(p-lo)/(hi-lo); L=lum(C); soft=lum(np.asarray(Image.fromarray((C*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)))/255.); grain=np.clip(L/np.maximum(soft,.03),.45,1.7)
    f=u[...,1:2]; h=u[...,2:3]; x=np.abs(p[...,0:1]); O=C.copy()
    if ID=='wolf':
        sat=C.max(-1,keepdims=True)-C.min(-1,keepdims=True); base=np.where(h>.0,L*1.1+.10,0); dark=np.clip(1-L/.22,0,1); g=np.array([.80,.77,.72]); O=(base**.9)*g; O=O*(1-dark*.35)+dark*.35*np.array([.30,.29,.29]); keep=np.clip((sat-.30)/.1,0,1)*(C[...,0:1]>C[...,2:3]*2.4)*0
        O=O*np.clip(1.12-.32*np.clip((h-.55)/.3,0,1),.6,1.2)
    if ID=='boar':
        st_=np.zeros((*L.shape[:2],1)); q=p[ok]; j=max(1,len(q)//50000); nz=fbm(q[::j]*np.array([14,3.5,14])/(hi-lo)[2],1.0); st_[ok]=np.repeat(nz,j)[:len(q)][:,None]; O=np.clip(grain**1.6*(1+.75*st_),.35,2.4)*np.array([.17,.135,.108])*(1.25-.5*np.clip((h-.5)/.4,0,1)); face=np.clip((.16-f)/.12,0,1); O=O*(1-face*.35);O=O+np.clip(.12-np.abs(f-.2),0,1)*.25*np.array([.3,.27,.22])*(h<.6)
    if ID=='horse_white': O=np.clip(.66+.26*(grain-1)+.10*L,0,.86)*np.array([1,.985,.955]); m_=np.clip((.13-L)/.07,0,1)*np.clip((.30-h)/.12,0,1); O=O*(1-m_*.75)
    if ID=='crow':
        O=np.clip(grain,.6,1.5)*np.array([.045,.047,.058]); sh=np.clip(Nn[...,2:3],0,1)**2; O=O+sh*np.array([.02,.03,.06])*grain; leg=np.clip((.27-h)/.06,0,1); O=O*(1-leg)+leg*.09*grain
    if ID=='zebra':
        # stripes run down the body, across the legs, and round the neck and face
        q=p[ok][::1]; l=hi-lo; X3=q/l[2]; wob=np.zeros(len(q)); step=max(1,len(q)//60000); idx=np.arange(0,len(q),step); nz=fbm(X3[idx],2.6); wob=np.interp(np.arange(len(q)),idx,nz) if step==1 else nz[np.minimum(np.arange(len(q))//step,len(idx)-1)]
        fy=(q[:,1]-lo[1])/l[2]; hz=(q[:,2]-lo[2])/l[2]; leg=np.clip((.50-hz)/.10,0,1); rear=np.clip((fy-.72*l[1]/l[2])/(.2*l[1]/l[2]),0,1); body=fy*9.5+.9*np.sin(hz*4)*rear*1.6+hz*rear*5; legs=hz*17; ph=body*(1-leg)+legs*leg+wob*.55; s=np.sin(ph*2*np.pi*.92); w=.05+.25*leg-.1; k=np.clip((s-w)*3.2+.5,0,1)[:,None]
        belly=np.clip(-Nn[ok][:,2:3]*1.6-.7,0,1); k=np.maximum(k,belly*.9); muz=np.clip((.075-fy)/.03,0,1)[:,None]; gr=grain[ok]
        col=k*np.array([.86,.84,.79])*np.clip(gr,.7,1.15)+(1-k)*np.array([.055,.05,.05]); hoof=np.clip((.045-hz)/.01,0,1)[:,None]; col=col*(1-np.maximum(muz,hoof))+np.maximum(muz,hoof)*.07; O[ok]=col
    e=Nn[...,3:]>.5; O=np.where(e,C,O)
    return np.clip(np.where(ok[...,None],O,C),0,1)
def go(ID):
    src,k=NEW[ID]; S0=f'/home/user/out/{src}/'; O=f'/home/user/out/{ID}/'; os.makedirs(O+'tex',exist_ok=True); reset(); bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=S0+'v1.glb'); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Icosphere' in o.name]
    ms=[o for o in bpy.data.objects if o.type=='MESH']; own=sample_clips(a); m=max(ms,key=lambda o:len(o.data.vertices))
    mat=m.data.materials[0]; bs=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; nd=bs.inputs['Base Color'].links[0].from_node
    while nd.type!='TEX_IMAGE': nd=[i for i in nd.inputs if i.links and i.type=='RGBA'][0].links[0].from_node
    im=nd.image; S=im.size[0]; px=np.array(im.pixels[:]).reshape(im.size[1],S,4)[::-1]; C=px[...,:3].astype(np.float32)
    v=np.array([(m.matrix_world@x.co)[:] for x in m.data.vertices]); bb=(v.min(0),v.max(0)); P,Nn=raster(m,S,S,S,[max([g.weight for g in x.groups if 'Eye' in m.vertex_groups[g.group].name] or [0]) for x in m.data.vertices]); out=coat(ID,C,P,Nn,bb)
    al=px[...,3:]; A=(np.concatenate([out,al],-1)*255).round().astype('uint8'); png=al.min()<.99; f=O+'tex/v1_c.'+('png' if png else 'jpg'); Image.fromarray(A if png else A[...,:3]).save(f,quality=93) if not png else Image.fromarray(A).save(f)
    nd.image=bpy.data.images.load(f); nd.image.name=ID+'_color'
    gi={g.index:g.name for g in m.vertex_groups}
    if ID in('wolf','boar'):
        for x in m.data.vertices:
            w=sum(g.weight for g in x.groups if gi[g.group] in(('Neck','Neck1','UpperChest') if ID=='wolf' else ('UpperChest','Neck','Chest'))); up=max(0,x.normal.z); x.co+=x.normal*(.018 if ID=='wolf' else .055*up+.010)*w*(1 if m.matrix_world.to_scale().x<1.5 else 1/m.matrix_world.to_scale().x)
    if ID=='boar': # tusks, on the lower jaw
        J=a.matrix_world@a.data.bones['Jaw'].matrix_local; hv=[(m.matrix_world@x.co) for x in m.data.vertices if any(gi[g.group]=='Jaw' and g.weight>.5 for g in x.groups)]; tip=min(q.y for q in hv); zt=max(q.z for q in hv if q.y<tip+.10); hw=max(abs(q.x) for q in hv if q.y<tip+.10)
        for sg in(1,-1):
            pts=[Vector((sg*hw*.8,tip+.075,zt-.02)),Vector((sg*(hw*1.12),tip+.055,zt+.012)),Vector((sg*(hw*1.35),tip+.055,zt+.045)),Vector((sg*(hw*1.38),tip+.072,zt+.075))]; vs=[];fs=[]
            for i,(c,r) in enumerate(zip(pts,(.0085,.0075,.005,.0008))):
                for j in range(6): t=j/6*2*pi; vs.append(c+Vector((cos(t)*r,sin(t)*r,0)))
                if i: fs+=[(6*(i-1)+j,6*(i-1)+(j+1)%6,6*i+(j+1)%6,6*i+j) for j in range(6)]
            me=bpy.data.meshes.new('t'); me.from_pydata(vs,[],fs); me.update(); ob=bpy.data.objects.new('Tusk',me); bpy.context.collection.objects.link(ob); mt=material('tusk',None) if False else bpy.data.materials.new('Tusk'); mt.use_nodes=True; pb=[n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; pb.inputs['Base Color'].default_value=(.78,.71,.56,1); pb.inputs['Roughness'].default_value=.45; me.materials.append(mt)
            for pl in me.polygons: pl.use_smooth=True
            g=ob.vertex_groups.new(name='Jaw'); g.add(range(len(vs)),1,'REPLACE'); md=ob.modifiers.new('Armature','ARMATURE'); md.object=a; ob.parent=a; ob.matrix_parent_inverse=a.matrix_world.inverted(); ob.matrix_world=Matrix(); only(m,ob); bpy.context.view_layer.objects.active=m; bpy.ops.object.join()
        ms=[m]
    if k!=1:
        flatten(a,ms,k)
        for c in own: own[c]=[{b:Matrix.Translation(M.translation*k)@M.to_quaternion().to_matrix().to_4x4()@Matrix.Diagonal((*M.to_scale(),1)) for b,M in fr.items()} for fr in own[c]]
        for c in own:
            for fr in own[c]:
                for b in fr: fr[b]=fr[b]
    bake_full(a,own,30); st=json.load(open(S0+'stats.json')); st['v1']['bytes']=export(O+'v1.glb',[a]+ms); st['height']=round(st['height']*k,3)
    for c in st['clips'].values():
        if c.get('speed'): c['speed']=round(c['speed']*k,3)
    json.dump(st,open(O+'stats.json','w'),indent=1); print('DONE',ID,st['height'],S,'png' if png else 'jpg')
if __name__=="__main__":
    for i in sys.argv[1:]: go(i)
