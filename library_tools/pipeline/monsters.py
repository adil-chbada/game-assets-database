# usage: monsters.py <id> ... : realistic monsters from our own zombies: other lengths and widths of the bones, another skin
import sys; sys.path.insert(0,'/home/user/tools')
from moves import *
from coats import raster
from mathutils import noise as N
import json,numpy as np
from PIL import Image,ImageFilter
both=lambda **k:{s+b:v for b,v in k.items() for s in('Left','Right')}
SP=dict(
 stalker=dict(base='zombie_man',k=1.06,b={**both(UpperArm=(.80,1.22),LowerArm=(.80,1.38),Hand=(1.08,1.35),UpperLeg=(.80,1.12),LowerLeg=(.80,1.16),Shoulder=(.9,1.0)),'Neck':(.80,1.45),'Head':(.94,1.06),'Spine':(.84,1.06),'Chest':(.90,1.05),'UpperChest':(.92,1.0),'Hips':(.86,1.0)}),
 brute=dict(base='zombie_office',k=1.24,b={**both(UpperArm=(1.62,1.04),LowerArm=(1.70,1.10),Hand=(1.55,1.40),UpperLeg=(1.26,.94),LowerLeg=(1.28,.92),Shoulder=(1.5,1.18),Foot=(1.2,1.12)),'Neck':(1.65,.80),'Head':(.96,.94),'Spine':(1.30,1.0),'Chest':(1.42,1.02),'UpperChest':(1.52,1.04),'Hips':(1.18,1.0)}),
 burnt=dict(base='zombie_doctor',k=1.0,b={**both(UpperArm=(.86,1.0),LowerArm=(.84,1.0),UpperLeg=(.92,1.0),LowerLeg=(.88,1.0)),'Spine':(.92,1.0)}),
 demon=dict(base='zombie_runner',k=1.13,b={**both(UpperArm=(1.26,1.06),LowerArm=(1.20,1.14),Hand=(1.25,1.38),UpperLeg=(1.10,1.02),LowerLeg=(1.02,1.10),Shoulder=(1.25,1.08)),'Neck':(1.28,1.05),'Chest':(1.18,1.02),'UpperChest':(1.26,1.03),'Head':(1.0,1.04)}))
def skin(ID,C,P,Nn,bb):
    sk=np.clip(np.nan_to_num(Nn[...,3:4]),0,1)
    ok=~np.isnan(P[...,0]); p=P[ok]; lo,hi=bb; L=(C*np.array([.3,.59,.11])).sum(-1,keepdims=True); st=max(1,len(p)//70000)
    q3=P[1::3,1::3]; k3=~np.isnan(q3[...,0]); H_,W_=P.shape[:2]
    def grid(f): # one point in nine, then smoothed back to the full picture
        g=np.zeros(k3.shape,np.float32); g[k3]=[f(Vector(x)) for x in q3[k3].tolist()]; w=k3.astype(np.float32); up=lambda a: np.asarray(Image.fromarray(a).resize((k3.shape[1]*3,k3.shape[0]*3),Image.BILINEAR)); r=up(g*w)/np.maximum(up(w),.25); o=np.zeros((H_,W_),np.float32); h=min(H_,r.shape[0]); z=min(W_,r.shape[1]); o[:h,:z]=r[:h,:z]; return o[ok][:,None]
    fb=lambda s,o=0,oc=4: grid(lambda x:N.fractal(x*s+Vector((o,o,o)),1,2,oc))
    cell=lambda s: grid(lambda x:(lambda d:d[1]-d[0])(N.voronoi(x*s)[0]))
    O=C.copy(); c=C[ok]; l=L[ok]; E=None; sat=c.max(1,keepdims=True)-c.min(1,keepdims=True); flesh=np.clip((c[:,:1]-c[:,2:3]-.05)/.08,0,1)*np.clip((l-.10)/.1,0,1)
    if ID=='demon': up=np.clip(sk[ok]*2-.0,0,1); grn=np.clip((c[:,1:2]*1.03-c[:,:1]+.02)/.03,0,1); full=np.clip(sk[ok]*2-1,0,1); flesh=np.maximum(full,up*grn)
    if ID=='stalker': pale=l*np.array([[.93,.97,.90]])*1.12+.03; vein=np.clip(1-cell(17)*9,0,1)*.35; q=c*(1-flesh)*.72+pale*flesh; O[ok]=q*(1-vein*flesh)+np.array([[.25,.22,.30]])*vein*flesh
    if ID=='brute': g=l*np.array([[.86,.90,.70]]); q=c*.45+g*.55; blot=np.clip(fb(6)*1.8,0,1); O[ok]=q*(1-blot*.35)+np.array([[.30,.12,.11]])*blot*.35
    if ID=='burnt':
        n=fb(9); cr=np.clip(1-cell(13)*(8+6*n),0,1); hot=np.clip(fb(3,5)*2.2+.25,0,1)*cr; ch=np.clip(l*.24+.035+.05*n,.012,.3)*np.array([[1.0,.93,.88]]); ash=np.clip(fb(20,2)*1.5-.3,0,1)*.16; O[ok]=ch+ash; E=np.zeros_like(C); E[ok]=hot**1.4*np.array([[1.0,.30,.035]])*1.0
    if ID=='demon':
        n=fb(7); q=np.clip(l*1.7+.08+.16*n,0,.9)*np.array([[.40,.072,.058]]); cloth=1-flesh; q=q*flesh+np.clip(l*.42+.01,0,.3)*np.array([[1.,.93,.9]])*cloth; cr=np.clip(1-cell(11)*10,0,1)*.5; O[ok]=q*(1-cr*flesh)
    return np.clip(O,0,1),E
def go(ID):
    s=SP[ID]; src='/home/user/out/'+s['base']+'/'; O=f'/home/user/out/{ID}/'; os.makedirs(O+'tex',exist_ok=True); reset(); bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=src+'v1.glb'); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Icosphere' in o.name]
    ms=[o for o in bpy.data.objects if o.type=='MESH']; own=sample_clips(a); order=[b.name for b in a.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in a.data.bones}; rest={b.name:(a.matrix_world@b.matrix_local).copy() for b in a.data.bones}; k=s['k']; B=s['b']
    leg=lambda W:(W['LeftUpperLeg'].translation-W['LeftFoot'].translation).length
    AX={}
    for b in order: # which way a bone runs in its own axes: towards the child that lies farthest
        L_=[(rest[b].inverted()@rest[c]).translation for c in order if par[c]==b]; v=max(L_,key=lambda q:q.length) if L_ else None; AX[b]=max(range(3),key=lambda i:abs(v[i])) if v and v.length>1e-4 else AX.get(par[b],1)
    def along(b): t,l=B.get(b,(1,1)); return Vector([l if i==AX[b] else t for i in range(3)])
    def rebuild(W,hk):
        X_={}
        for b in order:
            q=par[b]
            if q is None: M=W[b].copy(); M.translation=M.translation*k; M.translation.z=W[b].translation.z*hk; X_[b]=M; continue
            Lm=W[q].inverted()@W[b]; z_=along(q); v=Lm.translation; 
            if b.endswith('UpperLeg'): z_=Vector((1,1,1))
            Lm.translation=Vector((v.x*z_.x,v.y*z_.y,v.z*z_.z))*k; X_[b]=X_[q]@Lm
        return X_
    first=rebuild(rest,k); hk=k*0+ (leg(first)+ (rest['LeftFoot'].translation.z)*k)/(rest['LeftUpperLeg'].translation.z)*1.0
    # hips so that the feet stand where they stood
    n0=rebuild(rest,k); low=min(n0[b].translation.z for b in('LeftFoot','RightFoot'))-rest['LeftFoot'].translation.z*k; hipz=rest['Hips'].translation.z; hk=(n0['Hips'].translation.z-low)/hipz; R_=rebuild(rest,hk)
    D={b:R_[b]@Matrix.Diagonal((*(along(b)*k),1))@rest[b].inverted() for b in order}
    m=max(ms,key=lambda o:len(o.data.vertices)); v0=np.array([(m.matrix_world@x.co)[:] for x in m.data.vertices]); bb=(v0.min(0),v0.max(0))
    gn={g.index:g.name for g in m.vertex_groups}; skinv=[min(1,sum(g.weight for g in x.groups if gn.get(g.group,'').startswith(('Head','Neck','LeftHand','RightHand','LeftLower','RightLower','LeftIndex','RightIndex','LeftMiddle','RightMiddle','LeftRing','RightRing','LeftLittle','RightLittle','LeftThumb','RightThumb')) and 'Leg' not in gn[g.group])+.5*sum(g.weight for g in x.groups if gn.get(g.group,'').endswith(('UpperArm','Chest')))) for x in m.data.vertices]
    mats=[]; 
    for mm in m.data.materials:
        bs=[n for n in mm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; nd=bs.inputs['Base Color'].links[0].from_node
        while nd.type!='TEX_IMAGE': nd=[i for i in nd.inputs if i.links and i.type=='RGBA'][0].links[0].from_node
        mats.append((mm,bs,nd))
    for i,(mm,bs,nd) in enumerate(mats):
        im=nd.image; S=im.size[0]; px=np.array(im.pixels[:]).reshape(im.size[1],S,4)[::-1]; P,Nn=raster(m,S,S,S,skinv,i); rows=((np.arange(im.size[1])+.5)*S/im.size[1]).astype(int); P=P[rows]; Nn=Nn[rows]
        out,E=skin(ID,px[...,:3].astype(np.float32),P,Nn,bb); al=px[...,3:]; png=al.min()<.99; f=O+f'tex/v1_c{i}.'+('png' if png else 'jpg'); A=(np.concatenate([out,al],-1)*255).round().astype('uint8'); Image.fromarray(A if png else A[...,:3]).save(f,**({} if png else {'quality':92})); nd.image=bpy.data.images.load(f)
        if E is not None and i==0:
            f=O+'tex/v1_e.jpg'; Image.fromarray((np.clip(E,0,1)*255).astype('uint8')).resize((S//2,im.size[1]//2)).save(f,quality=88); t=mm.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f); mm.node_tree.links.new(t.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=2.2
    for o in ms:
        gi={g.index:g.name for g in o.vertex_groups}; Mw=o.matrix_world.copy(); inv=Mw.inverted()
        for x in o.data.vertices:
            p=Mw@x.co; q=Vector(); w=0
            for g in x.groups:
                b=gi.get(g.group)
                if b in D: q+=(D[b]@p)*g.weight; w+=g.weight
            if w>0: x.co=inv@(q/w)
    if ID=='demon': # horns
        H=R_['Head']; hv=[m.matrix_world@x.co for x in m.data.vertices if any(m.vertex_groups[g.group].name=='Head' and g.weight>.8 for g in x.groups)]; top=max(q.z for q in hv); fy=min(q.y for q in hv); cx=sum(q.x for q in hv)/len(hv); hw=max(abs(q.x-cx) for q in hv)
        mt=bpy.data.materials.new('Horn'); mt.use_nodes=True; pb=[n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; pb.inputs['Base Color'].default_value=(.035,.026,.022,1); pb.inputs['Roughness'].default_value=.38; bpy.context.view_layer.update()
        for sg in(1,-1):
            vs=[];fs=[];n=11
            for i in range(n):
                t=i/(n-1); ang=t*1.9; c=Vector((cx+sg*(hw*.55+.075*sin(ang)),fy+.085+.10*t*t,top-.045+.15*t-.03*t*t+.02*sin(ang))); r=.027*(1-t)**.8+.0012; r*=1+.10*(i%2)
                for j in range(8): u=j/8*2*pi; vs.append(c+Vector((cos(u)*r,sin(u)*r,0)))
                if i: fs+=[(8*(i-1)+j,8*(i-1)+(j+1)%8,8*i+(j+1)%8,8*i+j) for j in range(8)]
            me=bpy.data.meshes.new('h'); me.from_pydata(vs,[],fs); me.update(); ob=bpy.data.objects.new('Horn',me); bpy.context.collection.objects.link(ob); me.materials.append(mt); [setattr(p_,'use_smooth',True) for p_ in me.polygons]; g=ob.vertex_groups.new(name='Head'); g.add(range(len(vs)),1,'REPLACE'); only(m,ob); bpy.context.view_layer.objects.active=m; bpy.ops.object.join()
        ms=[o for o in bpy.data.objects if o.type=='MESH']
    clips={c:[rebuild(W,hk) for W in fr] for c,fr in own.items()}
    # the armature itself takes the new lengths
    only(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT'); ai=a.matrix_world.inverted()
    for b in order: e=a.data.edit_bones[b]; ln=e.length; e.use_connect=False
    for b in order: e=a.data.edit_bones[b]; M=ai@R_[b]; ln=e.length*k*B.get(b,(1,1))[1]; e.matrix=M; e.length=ln
    bpy.ops.object.mode_set(mode='OBJECT'); bake_full(a,clips,30)
    st=json.load(open(src+'stats.json')); f_=hk
    for c in st['clips'].values():
        if c.get('speed'): c['speed']=round(c['speed']*f_,3)
    hz=max((o.matrix_world@x.co).z for o in ms for x in o.data.vertices); st['height']=round(hz,3); st['v1']={'tris':sum(tris(o) for o in ms),'verts':sum(len(o.data.vertices) for o in ms),'bones':len(order),'surfaces':sum(len(o.data.materials) for o in ms),'bytes':export(O+'v1.glb',[a]+ms)}; [st.pop(x,None) for x in('hair',)]
    json.dump(st,open(O+'stats.json','w'),indent=1); print('DONE',ID,st['height'],st['v1'],round(hk,2))
if __name__=='__main__':
    for i in sys.argv[1:]: go(i)
