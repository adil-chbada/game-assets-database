# usage: rb_animal.py <Folder> <id> ; walking made by us, there is no clip in the source
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,glob
from math import sin,cos,pi,atan2,acos,sqrt,hypot,radians as rad
src,ID=sys.argv[1:3]; R='/home/user/dl/rbf/Assets/Animals/'+src+'/'; OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True)
P={'neck_up':0,'graze':1,'run':'gallop','lift':1.0,'head':0,'net':40,'tail':0}
P.update({'deer':{'neck_up':-78,'head':38,'net':4},'camel':{'run':'pace','lift':.8,'net':50,'tail':-55},'dog':{'graze':0,'runtail':45},'horse':{'tail':-62,'net':34},'rooster':{'net':62},'hen':{'net':62},'duck':{'net':50},'goose':{'net':50},'sparrow':{'net':50},'camel_two':{'run':'pace','lift':.8,'net':50,'tail':-55},'dog_beagle':{'graze':0,'runtail':30},'donkey':{'tail':-40,'net':34},'cow':{'tail':-30,'net':34},'bull':{'tail':-30,'net':34}}.get(ID,{}))
BIRD='Bird' in src; FPS=30
NAME={'Pelvis':'Hips','Spine':'Spine','Spine1':'Chest','Spine2':'UpperChest','Neck':'Neck','Neck1':'Neck1','Neck2':'Neck2','Head':'Head','Ear R':'EarR','Ear L':'EarL','Xtra Mouth':'Jaw','Mouth':'Jaw','Xtra Eye L':'EyeL','Xtra Eye R':'EyeR','Tail':'Tail','Tail1':'Tail1','Tail2':'Tail2','Tail3':'Tail3','XtraBack02':'Hump','Ponytail1':'EarR','Ponytail2':'EarL'}
for s in 'LR':
    NAME.update({f'{s} Clavicle':f'Front{s}_Shoulder',f'{s} UpperArm':f'Front{s}_Upper',f'{s} Forearm':f'Front{s}_Lower',f'{s} Hand':f'Front{s}_Cannon',f'{s} Finger0':f'Front{s}_Paw',f'{s} Finger01':f'Front{s}_Hoof',
     f'{s} Thigh':f'Hind{s}_Upper',f'{s} Calf':f'Hind{s}_Lower',f'{s} Foot':f'Hind{s}_Cannon',f'{s} Toe0':f'Hind{s}_Paw',f'{s} Toe01':f'Hind{s}_Hoof',f'{s} Toe1':f'Hind{s}_BackToe'})
    if BIRD: NAME.update({f'{s} Clavicle':f'Wing{s}_Shoulder',f'{s} UpperArm':f'Wing{s}_Upper',f'{s} Forearm':f'Wing{s}_Lower',f'{s} Hand':f'Wing{s}_Hand',f'{s} Finger0':f'Wing{s}_Tip'})
def load(ours):
    reset(); bpy.ops.import_scene.fbx(filepath=R+f'Export/{src}.fbx')
    a=bpy.data.objects['Bip01']; m=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
    for o in list(bpy.data.objects):
        if o not in(a,m): bpy.data.objects.remove(o)
    a.animation_data_clear()
    for pb in a.pose.bones: pb.matrix_basis=Matrix()
    mw=m.matrix_world.copy(); m.parent=None; m.matrix_world=mw
    for o in(a,m): only(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m.parent=a
    for md in m.modifiers:
        if md.type=='ARMATURE': md.object=a
    a.name='Skeleton'; m.name='Body'
    only(a); bpy.ops.object.mode_set(mode='EDIT'); eb=a.data.edit_bones; pre=eb[0].name.split(' ',1)[0]
    up=[b for b in('Spine2','Spine1','Spine') if f'{pre} {b}' in eb][0]
    for s in 'LR':
        eb[f'{pre} {s} Thigh'].parent=eb[f'{pre} Pelvis']; eb[f'{pre} {s} Clavicle'].parent=eb[f'{pre} {up}']
    if ours:
        for b in list(eb):
            if b.name.split(' ',1)[1] not in NAME:
                p=b.parent.name; n=b.name; eb.remove(b)
                if n in m.vertex_groups:
                    g=m.vertex_groups[n].index; t=m.vertex_groups[p]
                    for v in m.data.vertices:
                        for q in v.groups:
                            if q.group==g: t.add([v.index],q.weight,'ADD')
                    m.vertex_groups.remove(m.vertex_groups[n])
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in a.data.bones:
        o=b.name; n=NAME.get(o.split(' ',1)[1],o); b.name=n
        if o in m.vertex_groups: m.vertex_groups[o].name=n
    return a,m
X=Vector((1,0,0)); Z=Vector((0,0,1)); Y=Vector((0,1,0)); Q=Quaternion
def ang(v): return atan2(v.z,v.y)
def rx(v,t): return Vector((v.x,v.y*cos(t)-v.z*sin(t),v.y*sin(t)+v.z*cos(t)))
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
class Rig:
    def __init__(s,a):
        s.H={b.name:b.head_local.copy() for b in a.data.bones}; s.T={b.name:b.tail_local.copy() for b in a.data.bones}
        s.par={b.name:(b.parent.name if b.parent else None) for b in a.data.bones}; s.order=[b.name for b in a.data.bones]
        s.rot={b.name:b.matrix_local.to_quaternion() for b in a.data.bones}
        s.legs=[l for l in('HindL','HindR','FrontL','FrontR') if l+'_Paw' in s.H]
        s.L=s.H['HindL_Upper'].z
        s.end={l:(l+'_Hoof' if l+'_Hoof' in s.H else l+'_Paw') for l in s.legs}
    def solve(s,extra,hipoff,feet):
        """extra: bone->world quaternion added on top of its parent; feet: leg->(dy,dz,cannon,paw,shoulder)"""
        D={};Pz={};W={};over=0
        for b in s.order:
            p=s.par[b]
            Pz[b]=(Pz[p]+D[p]@(s.H[b]-s.H[p])) if p else s.H[b]+hipoff
            base=D[p] if p else Q()
            leg=b.split('_')[0]
            if leg in s.legs and feet and leg in feet:
                part=b.split('_')[1]; dy,dz,can,paw,sh=feet[leg]
                if part=='Shoulder': D[b]=base@Q(X,sh)
                elif part=='Upper':
                    A,B,C,E=[s.H[leg+x] for x in('_Upper','_Lower','_Cannon','_Paw')]
                    l1=hypot((B-A).y,(B-A).z); l2=hypot((C-B).y,(C-B).z)
                    # cannon and paw first, from the ground up, then two bones between hip and hock
                    ex=s.H[s.end[leg]]; tgt=Vector((0,ex.y+dy,ex.z+dz))
                    if s.end[leg].endswith('Hoof'):
                        v=rx(E-ex,paw*.5); E2=Vector((0,tgt.y+v.y,tgt.z+v.z))
                    else: E2=tgt
                    v=rx(C-E,can); C2=Vector((0,E2.y+v.y,E2.z+v.z))
                    h=Pz[b]; d=Vector((0,C2.y-h.y,C2.z-h.z)); r=d.length; mx=(l1+l2)*.995; over=max(over,r/mx)
                    r=min(max(r,abs(l1-l2)*1.02),mx)
                    # which way the joint bends, read from the rest pose
                    rs=(B-A).y*(C-A).z-(B-A).z*(C-A).y; sg=1 if rs>0 else -1
                    al=acos(max(-1,min(1,(l1*l1+r*r-l2*l2)/(2*l1*r)))); t=ang(d)
                    a1=t-sg*al; K=Vector((0,h.y+l1*cos(a1),h.z+l1*sin(a1))); a2=atan2(h.z+r*sin(t)-K.z,h.y+r*cos(t)-K.y)
                    s.tmp=(a1-ang(B-A),a2-ang(C-B),can,paw); D[b]=Q(X,s.tmp[0])
                elif part=='Lower': D[b]=Q(X,s.tmp[1])
                elif part=='Cannon': D[b]=Q(X,s.tmp[2])
                elif part=='Paw': D[b]=Q(X,s.tmp[3]*(.5 if s.end[leg].endswith('Hoof') else 1))
                elif part=='Hoof': D[b]=Q(X,s.tmp[3])
                else: D[b]=D[p]
            else: D[b]=base@extra.get(b,Q())
            W[b]=Matrix.LocRotScale(Pz[b],D[b]@s.rot[b],None)
        s.over=over; s.P=Pz; return W
def neckbones(r): return [b for b in('Neck','Neck1','Neck2') if b in r.H]
def base_neck(r):
    nb=neckbones(r); e={b:Q(X,rad(P['neck_up'])/len(nb)) for b in nb}; e['Head']=Q(X,rad(P['head']))
    if P['tail']:
        for b,k in(('Tail',.55),('Tail1',.3),('Tail2',.15)):
            if b in r.H: e[b]=Q(X,rad(P['tail'])*k*(1 if not getattr(r,'fast',0) else .45))
    return e
def add(e,b,q): e[b]=e.get(b,Q())@q
GA={'walk':dict(Fr=.13,duty=.64,S=.66,ph=dict(HindL=0,FrontL=.23,HindR=.5,FrontR=.73),lift=.13,bob=.010),
 'trot':dict(Fr=.85,duty=.44,S=.62,ph=dict(HindL=0,FrontR=.02,HindR=.5,FrontL=.52),lift=.20,bob=.030),
 'gallop':dict(Fr=4.0,duty=.27,S=.74,ph=dict(HindL=0,HindR=.11,FrontL=.40,FrontR=.53),lift=.27,bob=.045),
 'pace':dict(Fr=2.2,duty=.38,S=.95,ph=dict(HindL=0,FrontL=.06,HindR=.5,FrontR=.56),lift=.22,bob=.035)}
if BIRD: GA={'walk':dict(Fr=.16,duty=.62,S=1.0,ph=dict(HindL=0,HindR=.5),lift=.28,bob=.02),'run':dict(Fr=1.6,duty=.42,S=1.25,ph=dict(HindL=0,HindR=.5),lift=.4,bob=.05)}
info={}
def gait(r,name,g):
    L=r.L; v=sqrt(g['Fr']*9.81*L); S=g['S']*L; T=S/(g['duty']*v); n=max(8,round(T*FPS)); T=n/FPS; S=v*g['duty']*T
    info[name]={'seconds':round(T,3),'loop':True,'speed':round(v,3)}
    run=g['Fr']>1.5 and not BIRD
    r.fast=run
    def frame(i,drop):
        r.fast=run; t=i/n; feet={}; w=2*pi*t; e=base_neck(r)
        A=g['bob']*L; bob=A*sin(2*w+.6) if not run else A*1.3*sin(w-1.9)
        pitch=0 if not run else rad(4.5)*sin(w-.5)
        yaw=rad(2.2)*sin(w) if not run else 0
        hip=Vector((.012*L*sin(w+.5),0,bob-drop))
        e['Hips']=Q(X,pitch)@Q(Z,yaw)@Q(Y,rad(1.6)*sin(w+.4))
        for b,k in(('Spine',.4),('Chest',.6),('UpperChest',.6)):
            if b in r.H: add(e,b,Q(Z,-yaw*k)); add(e,b,Q(X,(rad(5)*sin(w+1.2)*k if run else -pitch*.3)))
        nb=neckbones(r); nod=rad(3.2)*sin(2*w+1.6) if not run else rad(6)*sin(w+2.4)
        if BIRD: # the head holds still, then jumps forward: twice a cycle
            u=(2*t)%1; hold=.62; back=(u/hold if u<hold else 1-smooth((u-hold)/(1-hold)))-.5
            a0=rad(24)*back; add(e,nb[0],Q(X,a0)); add(e,nb[-1],Q(X,-a0*.9))
        else:
            for b in nb: add(e,b,Q(X,nod/len(nb)))
            add(e,'Head',Q(X,-nod*.7-pitch*.5))
        for k,b in enumerate(('Tail','Tail1','Tail2','Tail3')):
            if b in r.H: add(e,b,Q(Z,rad(5)*sin(w-.7*k))); add(e,b,Q(X,(rad(P.get('runtail',-13)*(1 if k<1 else .3)) if run and k<2 else rad(2)*sin(2*w-.6*k))))
        for l in r.legs:
            u=(t-g['ph'][l])%1; d=g['duty']; hind=l.startswith('Hind'); lift=g['lift']*L*P['lift']*(1 if hind else 1.05)
            bias=(-.04 if hind else .03)*L*(0 if BIRD else 1)
            if u<d:
                s=u/d; dy=-S/2+S*s; dz=0; off=smooth((s-.78)/.22); can=rad(10 if hind else 5)*(s-.5)*(1 if hind else 1.4)*2
                paw=rad(44)*off; dz=.05*L*off
                if BIRD: can=rad(34)*(s-.5)
            else:
                s=(u-d)/(1-d); m=-v*(1-d)*T*-1 # speed at both ends equals the ground's
                h00=2*s**3-3*s*s+1;h10=s**3-2*s*s+s;h01=-2*s**3+3*s*s;h11=s**3-s*s
                dy=h00*S/2+h10*m*.6-h01*S/2+h11*m*.6
                k=sin(pi*s**.85); dz=lift*k+.05*L*(1-smooth(s/.35))
                c0=rad(10 if hind else 7); fl=sin(pi*min(1,s*1.15))
                can=(c0*(1-2*smooth(s))+ (rad(34)*fl if hind else rad(62)*fl))
                if BIRD: can=rad(17)*(1-2*smooth(s))+rad(40)*fl
                paw=rad(44)*(1-smooth((s-.1)/.8))+rad(38)*fl
            sh=0 if hind else rad(9)*cos(2*pi*(t-g['ph'][l])+.0)*-1
            feet[l]=(dy+bias,dz,can,paw,sh)
        return r.solve(e,hip,feet)
    drop=0
    for _ in range(14):
        mx=0
        for i in range(n): frame(i,drop); mx=max(mx,r.over)
        if mx<=1.0 or drop>=(.05 if not run else .07)*L: break
        drop+=.012*L
    info[name]['stretch']=round(mx,3); info[name]['drop']=round(drop/L,3)
    return n+1,lambda i:frame(i%n,drop)
def stand(r,name,sec,fn):
    n=round(sec*FPS); info[name]={'seconds':sec,'loop':True,'speed':0}
    def frame(i):
        t=(i%n)/n; w=2*pi*t; r.fast=0; e=base_neck(r); hz=fn(e,t,w,r)
        return r.solve(e,Vector((0,0,hz or 0)),{l:(0,0,0,0,0) for l in r.legs})
    return n+1,frame
def breathe(e,t,w,r,k):
    if 'Chest' in r.H: add(e,'Chest',Q(X,rad(.7)*sin(k*w)))
    return .004*r.L*sin(k*w)-.012*r.L
def tail(e,w,r,k,a):
    for j,b in enumerate(('Tail','Tail1','Tail2','Tail3')):
        if b in r.H: add(e,b,Q(Z,rad(a)*sin(k*w-.8*j)))
def pulse(t,a,b,c,d): return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))
def idle(e,t,w,r):
    nb=neckbones(r); lk=pulse(t,.08,.16,.34,.44)*28-pulse(t,.5,.58,.78,.9)*34
    for b in nb: add(e,b,Q(Z,rad(lk)/len(nb)*.6))
    add(e,'Head',Q(Z,rad(lk)*.5)@Q(X,rad(2)*sin(2*w)))
    for s,b in((1,'EarL'),(-1,'EarR')):
        if b in r.H: add(e,b,Q(Z,rad(18)*(pulse(t,.2,.23,.25,.28)+pulse(t,.62,.65,.67,.7))*s))
    tail(e,w,r,4 if ID=='dog' else 2,9 if ID=='dog' else 7); return breathe(e,t,w,r,3 if not BIRD else 5)
def graze(e,t,w,r):
    nb=neckbones(r); down=pulse(t,.02,.2,.8,.98) if not BIRD else sum(pulse(t,c,c+.05,c+.07,c+.13) for c in(.1,.26,.42,.72))
    bend(e,r,r.gz,down)
    nib=rad(5)*sin(9*w)*down if not BIRD else 0
    add(e,'Head',Q(X,nib)@Q(Z,rad(9)*sin(2*w)*down))
    if 'Jaw' in r.H: add(e,'Jaw',Q(X,rad(7)*(.5+.5*sin(11*w))*down*(0 if BIRD else 1)))
    tail(e,w,r,3,8); return breathe(e,t,w,r,3)
def bend(e,r,g,down):
    nb=neckbones(r); wt=(.62,.25,.13)[:len(nb)]; k=sum(wt); body=rad(26 if BIRD else 5)*down
    add(e,'Hips' if BIRD else ('UpperChest' if 'UpperChest' in r.H else 'Chest'),Q(X,body)); g=g*down
    for b,w in zip(nb,wt): add(e,b,Q(X,g*w/k))
    add(e,'Head',Q(X,(rad(P['net'])-body-g-rad(P['neck_up'])-rad(P['head']))*down))
def find_graze(r):
    # turn the neck until the muzzle reaches the grass
    goal=.012*r.L; best=(9,0)
    for k in range(0,150):
        e=base_neck(r); bend(e,r,rad(k),1); W=r.solve(e,Vector((0,0,-.012*r.L)),{l:(0,0,0,0,0) for l in r.legs})
        z=(W['Head']@(Matrix.LocRotScale(r.H['Head'],r.rot['Head'],None).inverted()@r.muz)).z
        best=min(best,(abs(z-goal),k))
    r.gz=rad(best[1]); info['graze_deg']=(best[1],round(best[0],3))
def clips(a):
    r=Rig(a); me=a.children[0].data; hz=r.H['Head'].z; r.muz=min((v.co for v in me.vertices if abs(v.co.z-hz)<.35*r.L),key=lambda c:c.y+.6*c.z*(1 if not BIRD else 0)).copy(); c={'idle':stand(r,'idle',6.0,idle)}
    if P['graze']: find_graze(r); c['graze' if not BIRD else 'peck']=stand(r,'graze' if not BIRD else 'peck',6.0 if not BIRD else 3.2,graze)
    if BIRD: c['walk']=gait(r,'walk',GA['walk']); c['run']=gait(r,'run',GA['run'])
    else: c['walk']=gait(r,'walk',GA['walk']); c['trot']=gait(r,'trot',GA['trot']); c['run']=gait(r,'run',GA[P['run']])
    return c
def tx(k):
    c=[p for p in glob.glob(R+'Textures/*.tga') if (k in os.path.basename(p) or (k=='bump' and 'normal' in p)) and 'saddle' not in p and 'opacity' not in p]
    assert c,(k,os.listdir(R+'Textures')); return c[0]
def nrm(sz):
    if 'normal' in tx('bump'): return load_img(tx('bump'),(sz,sz)).convert('RGB')
    h=np.asarray(load_img(tx('bump'),(sz,sz)).convert('L')).astype(float)/255; k=2.6*sz/1024
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    v=np.dstack([-dx,dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2,keepdims=True); return Image.fromarray(((v*.5+.5)*255).astype('uint8'))
def orm(sz):
    a=np.asarray(load_img(tx('specular'),(sz,sz)).convert('L')).astype(float)/255; r=(np.clip(.95-.6*a,.45,.95)*255).astype('uint8'); return Image.fromarray(np.dstack([r*0+255,r,r*0]))
stats={}
for ver,ours,cs,ns,os_ in(('v0',False,2048,2048,2048),('v1',True,1024,1024,512)):
    a,m=load(ours); q=95 if ver=='v0' else 91
    p=[TMP+f'{ver}_{k}.jpg' for k in('c','n','r')]; load_img(tx('color'),(cs,cs)).convert('RGB').save(p[0],quality=q); nrm(ns).save(p[1],quality=q); orm(os_).save(p[2],quality=q)
    m.data.materials.clear(); m.data.materials.append(material(ID,*p,double=False))
    bpy.context.view_layer.update(); bake_clips(a,clips(a),FPS)
    if ours: only(m); bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    stats[ver]={'tris':tris(m),'verts':len(m.data.vertices),'bones':len(a.data.bones),'surfaces':1,'bytes':export(OUT+ver+'.glb',[a,m])}
stats['clips']={k:v for k,v in info.items() if isinstance(v,dict)}; stats['height']=round(max(v.co.z for v in m.data.vertices),3)
json.dump(stats,open(OUT+'stats.json','w'),indent=1); print('DONE',ID,stats,info.get('graze_deg'))
