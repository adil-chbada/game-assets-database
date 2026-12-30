# usage: toon_fight.py <id> ... : attack, hit and (where missing) death for the cartoon animals: the whole body hops, the head bites. They look at -Y here.
import sys; sys.path.insert(0,'/home/user/tools')
from moves import *
import json,shutil,numpy as np
SEA='shark dolphin whale fish_grey fish_striped manta_ray'.split(); BUTT='toon_cow toon_llama toon_sheep toon_horse toon_zebra'.split()
def go(ID):
    P=f'/home/user/out/{ID}/'; keep=P+'v1_first.glb'
    if not os.path.exists(keep): shutil.copyfile(P+'v1.glb',keep)
    reset(); bpy.context.scene.render.fps=30; bpy.ops.import_scene.gltf(filepath=keep); a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if 'Icosphere' in o.name]
    ms=[o for o in bpy.data.objects if o.type=='MESH']; own=sample_clips(a); order=[b.name for b in a.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in a.data.bones}
    fly=ID=='toon_eagle'; sea=ID in SEA; loop=own['fly' if fly else 'swim' if sea else 'idle']; base=loop[0]; V=np.array([(m.matrix_world@v.co)[:] for m in ms for v in m.data.vertices]); lo,hi=V.min(0),V.max(0); L=hi[1]-lo[1]; H=hi[2]-lo[2]; Wd=hi[0]-lo[0]
    head='Head' if 'Head' in par else 'Face' if 'Face' in par else None
    if head is None:
        wt={}
        for m in ms:
            gi={g.index:g.name for g in m.vertex_groups}
            for v in m.data.vertices:
                p=m.matrix_world@v.co
                if p.y<lo[1]+.16*L and p.z>lo[2]+(.0 if sea or fly else .42)*H:
                    for g in v.groups:
                        if gi.get(g.group) in par: wt[gi[g.group]]=wt.get(gi[g.group],0)+g.weight
        head=max(wt,key=wt.get)
        while par[head] and wt.get(par[head],0)>.25*wt[head] and base[par[head]].translation.y<lo[1]+.4*L: head=par[head]
    neck=par[head] if par[head] and par[par[head]] and base[par[head]].translation.y<(lo[1]+hi[1])/2 else None
    ctr=Vector((0,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2)); foot=Vector((0,hi[1]-.25*L,lo[2])); legs=[b for b in order if 'UpLeg' in b]
    def clip(sec,f):
        n=int(round(sec*30)); fr=[]
        for i in range(n+1):
            t=i/n; turn,sh,root=f(t); B=loop[(i%(len(loop)-1)) if (fly or sea) and f is not death else 0]; W,_=fk(B,par,order,turn,Vector((0,0,0))); M=Matrix.Translation(Vector(sh))@root; fr.append({b:M@w for b,w in W.items()})
        return fr
    def nod(x,z=0,y=0):
        d={head:R(Z,z)@R(Y,y)@R(X,x*(.6 if neck else 1))}
        if neck: d[neck]=R(X,x*.4)
        return d
    def attack(t):
        if sea: y=key(t,((0,0),(.3,.12),(.52,-.42),(.68,-.36),(1,0)))*L; p=key(t,((0,0),(.3,-10),(.52,10),(1,0))); return nod(key(t,((0,0),(.3,-14),(.5,18),(.7,-4),(1,0))),0),(0,y,0),about(ctr,R(Z,key(t,((0,0),(.45,0),(.55,9),(.65,-9),(.8,0),(1,0))))@R(X,p))
        if fly: y=key(t,((0,0),(.3,.15),(.6,-.6),(1,0)))*L; z=key(t,((0,0),(.3,.25),(.6,-.35),(1,0)))*H; return nod(key(t,((0,0),(.3,-10),(.6,20),(1,0)))),(0,y,z),about(ctr,R(X,key(t,((0,0),(.25,-22),(.5,34),(.72,-20),(1,0)))))
        butt=ID in BUTT; y=key(t,((0,0),(.32,.10),(.54,-.34),(.66,-.28),(1,0)))*L; z=max(0,bump(t,.34,.46,.60))*H*.10+max(0,bump(t,.68,.82,.98))*H*.04
        p=key(t,((0,0),(.32,3),(.44,-13),(.56,3),(1,0))); n=key(t,((0,0),(.32,34),(.50,30),(.62,-16),(1,0))) if butt else key(t,((0,0),(.32,-20),(.44,-24),(.55,26),(.66,16),(1,0)))
        return nod(n,0,0 if butt else key(t,((0,0),(.5,0),(.62,14),(.76,-10),(1,0)))),(0,y,z),about(foot,R(X,p))
    def hit(t):
        k=ease(t/.16)*(1-ease((t-.22)/.78)); return nod(-14*k,22*k),(-.03*L*k,.12*L*k,.05*H*bump(t,.0,.16,.4)),about(ctr if sea or fly else Vector((0,ctr.y,lo[2])),R(Y,(12 if sea else 7)*k)@R(X,-5*k))
    def death(t):
        if sea: q=ease(t/.7); return nod(10*q,8*q),(0,0,.12*H*ease((t-.3)/.7)),about(ctr,R(Y,168*q)@R(X,7*sin(t*pi)))
        q=max(0,min(1,(t-.12)/.42)); roll=88*q*q-6*bump(t,.54,.62,.72); d=nod(12*ease((t-.4)/.3),14*ease((t-.4)/.3)); h=bump(t,.0,.14,.34)*H*.16; return d,(0,0,h+(Wd/2-(0))*0),about(Vector((min(hi[0],.5*Wd)*.72,0,lo[2])),R(Y,roll))
    own['attack']=clip(.8 if not sea else .9,attack); own['hit']=clip(.45,hit); new=['attack','hit']
    if 'death' not in own and not fly: own['death']=clip(1.2 if not sea else 1.8,death); new.append('death')
    if fly: own['death']=clip(1.2,lambda t:(nod(30*t),(0,0,-1.2*H*t*t),about(ctr,R(Z,300*t)@R(X,40*ease(t*2))))); new.append('death')
    if not sea and not fly and 'death' in new: # lie on the ground, not in it
        S=np.array([[*(m.matrix_world@v.co),1] for m in ms for v in list(m.data.vertices)[::max(1,len(m.data.vertices)//500)]]); rest={b.name:a.matrix_world@b.matrix_local for b in a.data.bones}; idx=[];wg=[]
        for m in ms:
            gi={g.index:order.index(g.name) for g in m.vertex_groups if g.name in par}
            for v in list(m.data.vertices)[::max(1,len(m.data.vertices)//500)]: g=max(((x.weight,gi[x.group]) for x in v.groups if x.group in gi),default=(1,0)); idx.append(g[1])
        for i,W in enumerate(own['death']):
            M=np.array([np.array(W[b]@rest[b].inverted()) for b in order])[idx]; z=np.einsum('vij,vj->vi',M,S)[:,2].min()-lo[2]
            if z<0 or i>len(own['death'])*.55: [W.__setitem__(b,Matrix.Translation((0,0,-z))@W[b]) for b in order]
    bake_full(a,own,30); st=json.load(open(P+'stats.json')); st['v1']['bytes']=export(P+'v1.glb',[a]+ms)
    for c in new: st['clips'][c]={'seconds':round((len(own[c])-1)/30,3),'loop':False,'speed':0}
    json.dump(st,open(P+'stats.json','w'),indent=1); print('DONE',ID,head,neck,new)
for i in sys.argv[1:]:
    go(i)
