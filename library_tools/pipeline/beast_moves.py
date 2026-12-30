# usage: beast_moves.py <id> ... : attack, hit and death for the realistic animals, written by us on their own bones. They look at -Y here.
import sys; sys.path.insert(0,'/home/user/tools')
from moves import *
import json,shutil
import numpy as np
KIND=dict(dog='bite',dog_beagle='bite',wolf='bite',camel='bite',camel_two='bite',horse='rear',donkey='rear',hen='peck',rooster='peck',duck='peck',goose='peck',sparrow='peck')
def go(ID):
    P=f'/home/user/out/{ID}/'; keep=P+'v1_first.glb'
    if not os.path.exists(keep): shutil.copyfile(P+'v1.glb',keep)
    reset(); bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=keep); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Icosphere' in o.name]
    ms=[o for o in bpy.data.objects if o.type=='MESH']; own=sample_clips(a); first=list(own)
    order=[b.name for b in a.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in a.data.bones}; base=own['idle'][0]; rest={b.name:a.matrix_world@b.matrix_local for b in a.data.bones}
    kids={b:[c for c in order if under(c,b,par)] for b in order}
    # the skin, thinned, to know what touches the ground
    V=[];I=[];G=[]
    for m in ms:
        gi={g.index:order.index(g.name) for g in m.vertex_groups if g.name in par}; st=max(1,len(m.data.vertices)//900)
        for v in list(m.data.vertices)[::st]:
            g=sorted(((x.weight,gi[x.group]) for x in v.groups if x.group in gi),reverse=True)[:4]; g+=[(0,0)]*(4-len(g)); V.append([*(m.matrix_world@v.co),1]); G.append([x[0] for x in g]); I.append([x[1] for x in g])
    V=np.array(V);I=np.array(I);G=np.array(G);G/=np.maximum(G.sum(1,keepdims=True),1e-9); Ri=np.array([np.array(rest[b].inverted()) for b in order])
    def skin(W):
        M=np.einsum('nij,njk->nik',np.array([np.array(W[b]) for b in order]),Ri); return np.einsum('vk,vkij,vj->vi',G,M[I],V)
    B=skin(base); z0=B[:,2].min(); H=B[:,2].max()-z0; hx=abs(rest['HindL_Upper'].translation.x); feet=[b for b in order if b.endswith('_Paw')]
    ys=[base[f].translation.y for f in feet]; L=max(max(ys)-min(ys),H*.35); hind=np.mean([base[f].translation.y for f in feet if f.startswith('Hind')]); bird='FrontL_Paw' not in par
    trunk=np.array([par[b] is None or b in('Hips','Spine','Chest','UpperChest','Hump') for b in order]); body=B[(G*trunk[I]).sum(1)>.5]; side=body[:,0].max() if len(body) else hx*2
    neck=[b for b in('Neck','Neck1','Neck2') if b in par]; nn=len(neck)
    def ik(W,f,T):
        c=[f.split('_')[0]+x for x in('_Cannon','_Lower','_Upper')]; keep_=W[f].to_quaternion() if False else base[f]
        for _ in range(14):
            for b in c:
                h=W[b].translation; u=W[f].translation-h; v=T-h
                if u.length<1e-6 or v.length<1e-6: continue
                q=u.rotation_difference(v).to_matrix().to_4x4(); M=about(h.copy(),q)
                for k in kids[b]: W[k]=M@W[k]
            if (W[f].translation-T).length<H*.002: break
        d=Matrix.Translation(W[f].translation)@base[f].to_3x3().to_4x4()@(Matrix.Translation(W[f].translation)@W[f].to_3x3().to_4x4()).inverted()
        for k in kids[f]: W[k]=d@W[k]
    def clip(sec,f):
        n=int(round(sec*30)); fr=[]
        for i in range(n+1):
            turn,sh,root,plant,lie=f(i/n); W,_=fk(base,par,order,turn,Vector(sh)); 
            if root is not None: W={b:root@M for b,M in W.items()}
            for x in feet:
                if plant(x): ik(W,x,base[x].translation)
            z=skin(W)[:,2].min()-z0; up=-z*lie if lie else (-z if z<-H*.012 else 0)
            if up: W={b:Matrix.Translation((0,0,up))@M for b,M in W.items()}
            fr.append(W)
        return fr
    everyone=lambda x:True
    def necks(x,z=0): return {b:R(Z,z/nn)@R(X,x/nn) for b in neck}
    def wings(up,flap=0):
        d={}
        for s in 'LR':
            b=f'Wing{s}_Upper'
            if b in par: sg=1 if base[b].translation.x>0 else -1; d[b]=R(Y,-sg*up); d[f'Wing{s}_Lower']=R(Y,-sg*up*.35)
        return d
    kind=KIND.get(ID,'butt'); big=1.6 if 'camel' in ID else 1
    def attack(t):
        if kind=='bite':
            y=key(t,((0,0),(.3,.09),(.48,-.2),(.62,-.16),(1,0)))*L; z=key(t,((0,0),(.3,-.09),(.48,.0),(1,0)))*H; n=key(t,((0,0),(.3,-16),(.48,26*big),(.6,18*big),(1,0)))
            d=necks(n); d['Head']=R(X,key(t,((0,0),(.3,8),(.46,-22),(.56,4),(1,0)))); d['Jaw']=R(X,key(t,((0,0),(.28,0),(.42,30),(.5,28),(.56,0),(1,0)))); d['Chest']=R(X,key(t,((0,0),(.3,5),(.48,-4),(1,0))))
            for k in('Tail','Tail1'): 
                if k in par: d[k]=R(X,key(t,((0,0),(.35,-18),(.6,-8),(1,0))))
            return d,(0,y,z),None,everyone,0
        if kind=='butt':
            y=key(t,((0,0),(.36,.13),(.52,-.24),(.66,-.18),(1,0)))*L; z=key(t,((0,0),(.36,-.05),(.52,-.01),(1,0)))*H; n=key(t,((0,0),(.36,48),(.5,44),(.64,-14),(1,0)))
            d=necks(n); d['Head']=R(X,key(t,((0,0),(.36,26),(.5,18),(.62,-26),(1,0)))); d['Chest']=R(X,key(t,((0,0),(.36,6),(.6,-5),(1,0)))); return d,(0,y,z),None,everyone,0
        if kind=='rear':
            p=key(t,((0,0),(.12,3),(.42,-40),(.58,-38),(.8,0),(1,0))); r=about(Vector((0,hind-.06*L,z0+H*.5)),R(X,p)); u=ease((-p)/18); k=8*sin(t*2*pi*3)*u
            d=necks(-p*.35); d['Head']=R(X,-p*.3)
            for s,g in(('L',1),('R',-1)): d[f'Front{s}_Upper']=R(X,(-34+k*g)*u); d[f'Front{s}_Lower']=R(X,(72+k*g*2)*u); d[f'Front{s}_Cannon']=R(X,28*u)
            return d,(0,0,-.06*H*u),r,(lambda x:x.startswith('Hind') or p>-1.5),0
        y=key(t,((0,0),(.28,.1),(.45,-.3),(.58,-.24),(1,0)))*H*.5; z=key(t,((0,0),(.28,-.03),(.42,.05),(1,0)))*H; n=key(t,((0,0),(.28,-22),(.46,46),(.56,40),(1,0)))
        d=necks(n); d['Spine']=R(X,key(t,((0,0),(.28,-8),(.46,16),(1,0)))); d['Jaw']=R(X,key(t,((0,0),(.36,18),(.48,0),(1,0)))); d.update(wings(62*bump(t,.05,.32,.85)*(.72+.28*sin(t*2*pi*4)))); return d,(0,y,z),None,everyone,0
    def hit(t):
        k=ease(t/.16)*(1-ease((t-.22)/.78)); d=necks(-16*k,24*k); d['Head']=R(Z,14*k)@R(X,-10*k); d['Spine']=R(Y,5*k)@R(X,4*k); d['Jaw']=R(X,12*k)
        if bird: d.update(wings(48*k))
        return d,(-.02*L*k,.09*L*k,-.045*H*k),None,everyone,0
    def death(t):
        b=ease(t/.3); q=max(0,min(1,(t-.2)/.42)); roll=88*(q*q) - (5*bump(t,.62,.7,.8)); s=ease((t-.45)/.4); d=necks(14*b-20*s,20*s+10*b); d['Head']=R(Z,8*s)@R(X,10*b); d['Jaw']=R(X,9*s)
        for x in('Hind','Front'):
            for g,m in(('L',1),('R',-1)):
                if x+g+'_Upper' in par: j=(1 if x=='Hind' else -1); d[f'{x}{g}_Upper']=R(X,s*j*(10+4*m)); d[f'{x}{g}_Lower']=R(X,s*(16+7*m)*(-j if not bird else 1)*.8)
        for k in('Tail','Tail1','Tail2'):
            if k in par: d[k]=R(X,8*b)@R(Z,6*s)
        if bird: d.update(wings(30*bump(t,.02,.25,.6)+ (8*s)))
        return d,(0,0,-.2*H*b*(1-q)),about(Vector((side*.8,0,z0)),R(Y,roll)),(lambda x:q<=0),ease((t-.2)/.15)
    own['attack']=clip({'rear':1.4,'peck':.7}.get(kind,.95),attack); own['hit']=clip(.5,hit); own['death']=clip(1.1 if bird else 1.5,death)
    bake_full(a,own,30); st=json.load(open(P+'stats.json')); st['v1']['bytes']=export(P+'v1.glb',[a]+ms)
    for c in('attack','hit','death'): st['clips'][c]={'seconds':round((len(own[c])-1)/30,3),'loop':False,'speed':0}
    json.dump(st,open(P+'stats.json','w'),indent=1); print('DONE',ID,first,st['v1']['bytes'],round(H,2),round(L,2))
def under(c,b,par):
    while c:
        if c==b: return True
        c=par[c]
    return False
for i in sys.argv[1:]: go(i)
