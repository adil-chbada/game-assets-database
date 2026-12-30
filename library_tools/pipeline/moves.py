# moves, colours and small face parts that the sources do not have: all written by us
from mlib import *
from math import sin,cos,pi,acos,radians as rad,sqrt,exp
X=Vector((1,0,0)); Y=Vector((0,1,0)); Z=Vector((0,0,1))
def R(ax,deg): return Matrix.Rotation(rad(deg),4,ax)
def about(p,M): return Matrix.Translation(p)@M@Matrix.Translation(-p)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def bump(t,a,b,c): return ease((t-a)/(b-a)) if t<b else 1-ease((t-b)/(c-b))
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: w=ease((t-a)/(b-a)); return x+(y-x)*w
    return ks[-1][1]
def fk(base,par,order,turn,shift=Vector()):
    """base {bone: world}, turn {bone: 4x4 rotation in world axes}; each turn happens about the bone's own head"""
    D={}; W={}
    for b in order:
        p=par[b]; d=D[p] if p else Matrix.Translation(shift)
        if b in turn: d=d@about(base[b].translation,turn[b])
        D[b]=d; W[b]=d@base[b]
    return W,D
# ---------- aliens that float: a head on a tail of six links
def floaters(ID,own,par,order,fps):
    I=own['Alien_Idle']; big=ID=='alien_cyclops'; n0=len(I); S=[f'Spine_{i}' for i in range(1,7)]; out={}
    def at(u): x=(u%1)*(n0-1); return I[int(round(x))]
    def clip(sec,f,loop=False):
        n=int(round(sec*fps)); fr=[]
        for i in range(n+1):
            t=i/n; turn,sh=f(t); fr.append(fk(at(t if loop else 0),par,order,turn,sh)[0])
        return fr
    def wave(t,amp,cyc=1,ax=X): return {S[k]:R(ax,amp*(.4+.16*k)*sin(2*pi*(cyc*t-k*.13))) for k in range(1,6)}
    def move(t): # it leans forward and beats its tail behind it
        d=wave(t,13,2); d['Spine_1']=R(X,26+3*sin(4*pi*t)); return d,Vector((0,0,.05*sin(4*pi*t)+.06))
    def attack(t): # it rears up, then strikes with the tail under it
        a=key(t,((0,0),(.32,-34),(.5,30),(.62,24),(1,0))); w=key(t,((0,0),(.36,26),(.52,-34),(.66,-26),(1,0)))
        return {'Spine_1':R(X,a),**{s:R(X,w*(.45 if k else .2)) for k,s in enumerate(S[1:])}},Vector((0,key(t,((0,0),(.32,.18),(.5,-.55),(.62,-.5),(1,0))),key(t,((0,0),(.32,.14),(.5,-.02),(1,0)))))
    def hit(t):
        k=exp(-4*t)*sin(min(1,t*5)*pi/2)*(1-ease((t-.6)/.4)); return {'Spine_1':R(X,-30*k)@R(Y,12*k),**{s:R(X,14*k) for s in S[1:]}},Vector((0,.28*k,.05*k))
    def look(t):
        a=34*(sin(2*pi*t)) ; return {'Spine_1':R(Z,a)@R(X,8*sin(4*pi*t)),**{s:R(Z,-a*.22) for s in S[1:]}},Vector()
    z0=min(at(0)[S[5]].translation.z,at(0)['Spine_1'].translation.z)
    def death(t): # it turns, loses its height and lies down
        k=ease(t/.62); b=.05*bump(t,.6,.72,.9); q=.5 if big else .95
        return {'Spine_1':R(Z,150*ease(t/.7))@R(X,84*k),**{s:R(X,(5 if big else 9)*k) for s in S[1:]}},Vector((0,0,DROP[ID]*ease(t/.62)**1.6+b))
    def cheer(t):
        d=wave(t,10,3,Y); d['Spine_1']=R(Z,360*ease(t))@R(Y,10*sin(4*pi*t)); return d,Vector((0,0,.28*sin(pi*t)))
    out['walk']=clip(2,move,True); out['attack']=clip(1.25,attack); out['hit']=clip(.7,hit); out['look_around']=clip(3.2,look,True); out['death']=clip(1.7,death); out['cheer']=clip(1.6,cheer)
    return out
DROP={'alien_cyclops':-.55,'alien_eyes':-1.0}
# ---------- a cat, from the skeleton of the source; it looks at -Y
CAT=dict(spine='Bone',chest='Bone.001',neck='Bone.002',head='Bone.003',tail=['Bone.004','Bone.005','Bone.006','Bone.007'],legs={'FL':('Bone.014','Bone.015','Bone.016',1),'FR':('Bone.017','Bone.018','Bone.019',1),'HL':('Bone.008','Bone.009','Bone.010',-1),'HR':('Bone.011','Bone.012','Bone.013',-1)})
def cat(rest,par,order,fps,k):
    U=k; out={}
    def pose(turn,shift,feet,flat={}):
        """feet {leg: (y,z) from where it stands}"""
        W,D=fk(rest,par,order,turn,shift)
        for n,(u,l,e,bend) in CAT['legs'].items():
            H=D[par[u]]@rest[u].translation; dy,dz=feet.get(n,(0,0)); T=rest[e].translation+Vector((0,dy,dz)); T.x=H.x*.5+T.x*.5
            a=(rest[l].translation-rest[u].translation).length; b=(rest[e].translation-rest[l].translation).length; v=T-H; d=min(max(v.length,abs(a-b)+1e-4),(a+b)*.999); v=v.normalized()*d; T=H+v
            ca=(a*a+d*d-b*b)/(2*a*d); ang=acos(max(-1,min(1,ca))); f=v.normalized(); side=X.cross(f).normalized() # points back or ahead
            s=1 if side.y<0 else -1; K=H+f*a*cos(ang)+side*s*bend*a*sin(ang) # front legs: the elbow goes back... hind: the hock goes back
            q=(rest[l].translation-rest[u].translation).normalized().rotation_difference((K-H).normalized()); Du=Matrix.Translation(H)@q.to_matrix().to_4x4()@Matrix.Translation(-rest[u].translation)
            q=(rest[e].translation-rest[l].translation).normalized().rotation_difference((T-K).normalized()); Dl=Matrix.Translation(K)@q.to_matrix().to_4x4()@Matrix.Translation(-rest[l].translation)
            De=Matrix.Translation(T)@R(X,flat.get(n,0))@Matrix.Translation(-rest[e].translation); W[u],W[l],W[e]=Du@rest[u],Dl@rest[l],De@rest[e]
        return W
    def clip(sec,f): n=int(round(sec*fps)); return [f(i/n) for i in range(n+1)]
    def tail(a,sway=0,curl=0): return {b:R(X,a*(1 if i==0 else .3)+curl)@R(Y,sway*(.5+.3*i)) for i,b in enumerate(CAT['tail'])}
    # a gallop: both hind feet, then both front feet, the back bends between them
    ph={'HL':0,'HR':.10,'FL':.52,'FR':.62}; ST=.36; L=.085*U
    def run(t):
        feet={};flat={}
        for n,p in ph.items():
            x=(t-p)%1
            if x<ST: w=x/ST; feet[n]=(-L+2*L*w,0); flat[n]=0
            else: w=(x-ST)/(1-ST); feet[n]=(L-2*L*ease(w),.055*U*sin(pi*w)); flat[n]=38*sin(pi*w)
        b=sin(2*pi*(t+.02)); return pose({'Bone':R(X,-7*b),'Bone.001':R(X,13*b),'Bone.002':R(X,-6*b+8),'Bone.003':R(X,-2*b-6),**tail(-62+10*sin(2*pi*t+1),4*sin(2*pi*t))},Vector((0,0,U*(-.022+.012*cos(4*pi*t)))),feet,flat)
    out['run']=clip(.42,run); SP=2*L/(ST*.42)
    pw={'HL':0,'FL':.25,'HR':.5,'FR':.75}; SW=.62; LW=.06*U
    def walk(t):
        feet={};flat={}
        for n,p in pw.items():
            x=(t-p)%1
            if x<SW: feet[n]=(-LW+2*LW*x/SW,0)
            else: w=(x-SW)/(1-SW); feet[n]=(LW-2*LW*ease(w),.026*U*sin(pi*w)); flat[n]=24*sin(pi*w)
        b=sin(2*pi*t); return pose({'Bone':R(Z,4*b)@R(Y,1.5*b),'Bone.001':R(Z,-8*b),'Bone.002':R(Z,4*b)@R(X,2*cos(4*pi*t)),'Bone.003':R(X,-2*cos(4*pi*t)),**tail(4,9*sin(2*pi*t+.6))},Vector((0,0,U*(-.008+.003*cos(4*pi*t)))),feet,flat)
    out['walk']=clip(.66,walk); SPW=2*LW/(SW*.66)
    def sitpose(t,g=1): # hips on the ground, front legs straight
        d=pose({'Bone':R(X,-38*g),'Bone.001':R(X,-6*g),'Bone.002':R(X,22*g),'Bone.003':R(X,20*g+3*sin(2*pi*t))@R(Z,22*g*sin(2*pi*t)),**{b:R(X,(74 if i==0 else -16)*g)@R(Z,(26*g if i else 0)+8*g*sin(2*pi*t-i*.7)) for i,b in enumerate(CAT['tail'])}},Vector((0,-.028*U*g,-.083*U*g)),{'HL':(-.062*U*g,0),'HR':(-.062*U*g,0),'FL':(.035*U*g,0),'FR':(.035*U*g,0)}); return d
    out['sit']=clip(3.4,lambda t:sitpose(t)); out['sit_down']=clip(.7,lambda t:sitpose(0,ease(t)))
    def lick(t): # it washes a front paw
        d=t*2*pi; s=pose({'Bone':R(X,-38),'Bone.001':R(X,-6),'Bone.002':R(X,34),'Bone.003':R(X,26+9*sin(3*d)),**{b:R(X,(74 if i==0 else -16))@R(Z,26 if i else 0) for i,b in enumerate(CAT['tail'])}},Vector((0,-.028*U,-.083*U)),{'HL':(-.062*U,0),'HR':(-.062*U,0),'FL':(.035*U,0),'FR':(-.03*U,.135*U+.012*U*sin(3*d))},{'FR':-50}); return s
    out['wash']=clip(2.4,lick)
    def jump(t): # crouch, fly, land
        c=bump(t,0,.2,.34)+.8*bump(t,.7,.82,1); a=max(0,min(1,(t-.3)/.42)); h=4*a*(1-a)*.34*U; p=key(t,((0,0),(.2,4),(.4,-26),(.6,4),(.74,18),(1,0))); up=h if .3<t<.72 else 0
        f={n:((-.05 if n[0]=='F' else .05)*U*sin(pi*a),up+(.03*U*sin(pi*a))) for n in CAT['legs']}
        return pose({'Bone':R(X,p),'Bone.002':R(X,-p*.6),**tail(-40*sin(pi*a)-10*c)},Vector((0,0,up-.05*U*c)),f,{n:30*sin(pi*a) for n in f})
    out['jump']=clip(.95,jump)
    def eat(t): b=2+2*sin(8*pi*t); return pose({'Bone':R(X,9),'Bone.001':R(X,12),'Bone.002':R(X,44+b),'Bone.003':R(X,4-b*2),**tail(-20,7*sin(2*pi*t))},Vector((0,0,-.022*U)),{'FL':(-.01*U,0),'FR':(-.03*U,0)})
    out['eat']=clip(2,eat)
    def stretch(t): g=bump(t,0,.4,1); return pose({'Bone':R(X,20*g),'Bone.001':R(X,16*g),'Bone.002':R(X,-26*g),'Bone.003':R(X,-22*g),**tail(18*g)},Vector((0,.012*U*g,-.008*U*g)),{'FL':(-.075*U*g,0),'FR':(-.075*U*g,0)})
    out['stretch']=clip(2.2,stretch)
    def lie(t): b=.004*U*sin(2*pi*t); return pose({'Bone':R(X,0),'Bone.002':R(X,-12),'Bone.003':R(X,10+2*sin(2*pi*t)),**{b_:R(X,(70 if i==0 else 2))@R(Z,24 if i else 30) for i,b_ in enumerate(CAT['tail'])}},Vector((0,0,-.112*U+b)),{'HL':(-.075*U,0),'HR':(-.075*U,0),'FL':(-.06*U,0),'FR':(-.05*U,0)})
    out['lie']=clip(3,lie)
    return out,SP,SPW
def pets(own,rest,par,order,fps,h): # little animals made of blocks: what the pack does not bring
    legs=[b for b in order if b.startswith('leg')]; has=set(order)
    def T(d): return {k:v for k,v in d.items() if k in has}
    def clip(sec,f): n=int(round(sec*fps)); return [f(i/n) for i in range(n+1)]
    def P(turn,up=0,fwd=0): return fk(rest,par,order,T(turn),Vector((0,-fwd,up)))[0]
    wing=lambda a:{'wing-left':R(Y,-a),'wing-right':R(Y,a)}
    idle=lambda t:P({'body':R(X,1.5*sin(2*pi*t))@R(Z,1.2*sin(2*pi*t)),'tail':R(Z,16*sin(4*pi*t)),**wing(4+4*sin(2*pi*t))},0)
    def jump(t): a=max(0,min(1,(t-.2)/.6)); u=4*a*(1-a); return P({'body':R(X,-14*sin(2*pi*a)),**{l:R(X,(-34 if 'front' in l else 34)*u) for l in legs},**wing(60*u)},h*.8*u)
    def eat(t): return P({'body':R(X,16*bump(t,0,.2,1)+6*sin(10*pi*t)*bump(t,.1,.5,1)),'tail':R(Z,10*sin(6*pi*t))})
    def attack(t): a=bump(t,.0,.4,1); return P({'body':R(X,22*bump(t,.2,.45,.9)-10*bump(t,0,.15,.35))},h*.12*a,h*.55*a)
    def death(t): e=ease(t*1.5); return {b:Matrix.Rotation(rad(88*e),4,'Y')@M+0*M if 0 else Matrix.Translation((0,0,h*.30*e))@Matrix.Rotation(rad(90*e),4,'Y')@M for b,M in P({l:R(X,20*e*(-1 if 'front' in l else 1)) for l in legs}).items()}
    return dict(idle=clip(2,idle),jump=clip(.8,jump),eat=clip(1.6,eat),attack=clip(.6,attack),death=clip(.8,death))
def new_moves(ID,own,rest,par,order,fps,h):
    if ID.startswith('pet_'): return pets(own,rest,par,order,fps,h),{}
    if ID.startswith('alien_'): return floaters(ID,own,par,order,fps),{'walk':1.1 if ID=='alien_cyclops' else 1.4}
    if ID=='toon_cat': c,s,w=cat(rest,par,order,fps,1.0); return c,{'run':s,'walk':w}
    if ID in('toon_dog','toon_wolf','toon_fox'): U=h/.42; c,s,w=cat(rest,par,order,fps,U); return {**c,'attack':c.pop('stretch')} if 0 else c,{'run':s,'walk':w}
    return {},{}
LOOPS=('sit','wash','eat','lie','drive','pistol_idle','rifle_idle','crouch','wheelchair_sit','wheelchair_move')
# ---------- colours by place
DOGS={'toon_dog':((.50,.27,.10),(.16,.08,.035),(.90,.80,.62)),'toon_wolf':((.30,.32,.35),(.11,.12,.14),(.72,.73,.74)),'toon_fox':((.80,.24,.035),(.07,.045,.035),(.94,.90,.84))}
def dogs(ID,m): # main, dark, light; by the place on the body
    C=dict(zip(('dog_main','dog_dark','dog_light'),DOGS[ID])); ms={}; m.data.materials.clear()
    for k in C: ms[k]=len(m.data.materials); m.data.materials.append(bpy.data.materials.new(k))
    vg={g.index:g.name for g in m.vertex_groups}; H=[]; B=[]
    for p in m.data.polygons:
        g={}
        for v in p.vertices:
            for q in m.data.vertices[v].groups: g[vg[q.group]]=g.get(vg[q.group],0)+q.weight
        B.append(max(g,key=g.get)); H+=[p.center.copy()] if B[-1]=='Bone.003' else []
    y0,y1=min(-c.y for c in H),max(-c.y for c in H); z0,z1=min(c.z for c in H),max(c.z for c in H); top=max(v.co.z for v in m.data.vertices)
    T=[p.center.z for p,b in zip(m.data.polygons,B) if b==CAT['tail'][-1]]; feet=('Bone.010','Bone.013','Bone.016','Bone.019'); low=('Bone.009','Bone.012','Bone.015','Bone.018')
    for p,b in zip(m.data.polygons,B):
        c=p.center; n=p.normal; k='dog_main'
        if b in feet or b in low: k='dog_dark' if ID=='toon_fox' else 'dog_light' if b in feet or ID=='toon_wolf' else k
        elif b=='Bone.003':
            f=(-c.y-y0)/(y1-y0); h=(c.z-z0)/(z1-z0)
            if f>.93: k='dog_dark'
            elif f>.52 and h<.42: k='dog_light'
            elif h>.74: k='dog_dark' if ID!='toon_wolf' or n.y>-.2 else 'dog_main'
        elif b==CAT['tail'][-1]: k='dog_light' if ID!='toon_wolf' else 'dog_dark'
        elif b=='Bone.007' : k='dog_light'
        elif n.z<-.45: k='dog_light'
        elif n.z>.55 and ID!='toon_fox': k='dog_dark'
        p.material_index=ms[k]
    return C
def colours(ID,m):
    if ID in DOGS: return dogs(ID,m)
    if ID!='toon_cat': return {}
    C={'cat_orange':(.78,.30,.07),'cat_dark':(.40,.12,.025),'cat_cream':(.92,.80,.62),'cat_ear':(.85,.42,.36)}
    ms={}; m.data.materials.clear()
    for k in C: ms[k]=len(m.data.materials); m.data.materials.append(bpy.data.materials.new(k))
    vg={g.index:g.name for g in m.vertex_groups}
    for p in m.data.polygons:
        c=p.center; n=p.normal; g={}
        for v in p.vertices:
            for q in m.data.vertices[v].groups: g[vg[q.group]]=g.get(vg[q.group],0)+q.weight
        b=max(g,key=g.get); k='cat_orange'; y=-c.y # y grows to the nose
        if b in('Bone.010','Bone.013','Bone.016','Bone.019') or c.z<.028: k='cat_cream'
        elif b=='Bone.003':
            if y>.268 and c.z<.268: k='cat_cream'
            elif c.z>.30 and n.y<-.2: k='cat_ear'
            elif c.z>.285 and abs(c.x)<.018: k='cat_dark'
        elif b in CAT['tail']: k='cat_dark' if b=='Bone.007' or int(c.z/.034)%2 else 'cat_orange'
        elif n.z<-.55 and b in('Bone','Bone.001','Bone.002'): k='cat_cream'
        elif n.z>.3 and int((y+1)/.036)%2: k='cat_dark'
        p.material_index=ms[k]
    return C
# ---------- eyes and noses: {'x':, 'z':, 'r':(w,h), 'c': colour}; the point of the skin is found by a ray from the front
FACE={
 'toon_cat':dict(bone='Bone.003',parts=[dict(x=.026,z=.272,r=(.0085,.0105),c=(.30,.62,.12)),dict(x=.026,z=.272,r=(.0035,.0092),c=(.01,.01,.012),out=.0034),dict(x=0,z=.258,r=(.0062,.0042),c=(.72,.22,.22))]),
 'rpg_wizard':dict(bone='Head',parts=[dict(x=.066,z=1.330,r=(.021,.026),c=(.02,.016,.02)),dict(x=.058,z=1.340,r=(.006,.0075),c=(.95,.95,.95),out=.002)]),
 'rpg_warrior':dict(bone='Head',parts=[dict(x=.070,z=1.330,r=(.021,.028),c=(.02,.016,.02)),dict(x=.062,z=1.341,r=(.006,.0075),c=(.95,.95,.95),out=.002)])}
def face(ID,m,flat,tex=None):
    """adds the parts to the mesh; returns {material: colour} when the model uses a palette, or picks a point of the picture"""
    F=FACE.get(ID); C={}
    if not F: return C
    from mathutils.bvhtree import BVHTree
    vs=[v.co.copy() for v in m.data.vertices]; T=BVHTree.FromPolygons(vs,[p.vertices[:] for p in m.data.polygons]); obs=[]
    for i,p in enumerate(F['parts']):
        for sx in((1,-1) if p['x'] else (1,)):
            h=T.ray_cast(Vector((p['x']*sx,-5,p['z'])),Vector((0,1,0)),10); assert h[0] is not None,(ID,p)
            n=h[1] if h[1].y<0 else -h[1]; n=(n+Vector((0,-1.0,0))).normalized(); xa=Vector((1,0,0)); xa=(xa-n*xa.dot(n)).normalized(); za=n.cross(xa) if n.cross(xa).z>0 else xa.cross(n)
            if sx<0 and p.get('out') and ID.startswith('rpg'): c0=h[0]+xa*.012 # the light in both eyes comes from one side
            else: c0=h[0]
            c0=c0+n*(.0012+p.get('out',0)); N=10; V=[c0+n*min(p['r'])*.35]+[c0+xa*p['r'][0]*cos(2*pi*k/N)+za*p['r'][1]*sin(2*pi*k/N) for k in range(N)]
            fs=[(0,1+k,1+(k+1)%N) for k in range(N)]; me=bpy.data.meshes.new('part'); me.from_pydata(V,[],fs); me.update()
            if sum((q.normal.dot(n)) for q in me.polygons)<0: me.flip_normals()
            o=bpy.data.objects.new('part',me); bpy.context.scene.collection.objects.link(o); nm=f'part_{i}'; mt=bpy.data.materials.get(nm) or bpy.data.materials.new(nm); me.materials.append(mt); C[nm]=p['c']
            o.vertex_groups.new(name=F['bone']).add(list(range(len(V))),1,'ADD')
            uv=me.uv_layers.new(name=m.data.uv_layers[0].name if m.data.uv_layers else 'UVMap')
            if tex is not None: # the point of the picture nearest to this colour
                import numpy as np
                A=np.asarray(tex.convert('RGB')).astype(float)/255; w=np.array(to_srgb(p['c'][0]) if False else [to_srgb([x])[0] for x in p['c']]); d=((A-w)**2).sum(2); yy,xx=np.unravel_index(d.argmin(),d.shape); print('eye colour',p['c'],'nearest',A[yy,xx].round(2),'at',xx,yy)
                for l in uv.data: l.uv=((xx+.5)/A.shape[1],1-(yy+.5)/A.shape[0])
            obs.append(o)
    only(m)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=m; bpy.ops.object.join(); return C

def side_eyes(m,E,pal):
    """round eyes on both sides of a head. E: y = part of the length from the nose, z = part of the height, r = metres, d = how much it looks ahead; bone = measure on this bone alone; the colours go into free squares of the palette"""
    from mathutils.bvhtree import BVHTree
    from PIL import Image
    vg={g.index:g.name for g in m.vertex_groups}; vs=[v.co.copy() for v in m.data.vertices]
    sel=[v.co for v in m.data.vertices if not E.get('bone') or any(vg[q.group]==E['bone'] and q.weight>.5 for q in v.groups)]
    y0,y1=min(c.y for c in sel),max(c.y for c in sel); z0,z1=min(c.z for c in sel),max(c.z for c in sel)
    T=BVHTree.FromPolygons(vs,[p.vertices[:] for p in m.data.polygons]); im=Image.open(pal).convert('RGB'); W,Hh=im.size
    big=Image.new('RGB',(W,Hh+4)); big.paste(im,(0,4)); cs=[E.get('white',(236,236,230)),E.get('dark',(14,12,12))]
    for i,c in enumerate(cs):
        for x in range(W):
            for y in range(4):
                if (x<W//2)==(i==0): big.putpixel((x,y),tuple(c))
    big.save(pal); uvl=m.data.uv_layers[0]
    for l in uvl.data: l.uv=(l.uv[0],l.uv[1]*Hh/(Hh+4))
    obs=[]
    for sx in(1,-1):
        d=Vector((-sx,E.get('d',.25),0)).normalized(); at=Vector((0,y0+E['y']*(y1-y0),z0+E['z']*(z1-z0))); h=T.ray_cast(at-d*(5+abs(y1-y0)),d,50)
        if h[0] is None: print('no eye',sx); continue
        n=h[1] if h[1].dot(d)<0 else -h[1]; n=(n-d*.8).normalized(); xa=Vector((0,0,1)).cross(n).normalized(); za=n.cross(xa); g0=m.data.polygons[h[2]].vertices[0]; bone=vg[max(m.data.vertices[g0].groups,key=lambda q:q.weight).group]
        for k,(r,o,i) in enumerate(((E['r'],.12,0),(E['r']*.62,.3,1)) if not E.get('plain') else ((E['r'],.12,1),)):
            N=10; c0=h[0]+n*E['r']*o; V=[c0+n*r*.3]+[c0+(xa*cos(2*pi*j/N)+za*sin(2*pi*j/N))*r for j in range(N)]; me=bpy.data.meshes.new('eye'); me.from_pydata(V,[],[(0,1+j,1+(j+1)%N) for j in range(N)]); me.update()
            ob=bpy.data.objects.new('eye',me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m.data.materials[0]); ob.vertex_groups.new(name=bone).add(list(range(len(V))),1,'ADD')
            uv=me.uv_layers.new(name=uvl.name)
            for l in uv.data: l.uv=((.25 if i==0 else .75),1-2/(Hh+4))
            obs.append(ob)
    only(m); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=m; bpy.ops.object.join(); return
