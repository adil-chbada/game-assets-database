# usage: cars.py <id> ... : cars, a van, a bus, all from numbers and written by us. No brand, no copy of a real one.
# front to -Y; body = sections along the length; glass, lights and seams lie on the same surface.
import sys; sys.path.insert(0,'/home/user/tools')
from moves import *
from mathutils import noise as N
import bmesh,json,numpy as np
from PIL import Image
sm=lambda t:t*t*(3-2*t)
S=dict(
 car_hatch=dict(L=3.72,W=1.58,z0=.23,belt=.90,tum=.17,top=[(0,.72),(.10,.80),(.92,.93),(1.52,1.37),(1.75,1.415),(2.9,1.395),(3.25,1.33),(3.60,.93),(3.72,.86)],ax=(.70,3.08),r=.275,tw=.17,paint=(.62,.05,.035),
   glass=[[(1.16,.945),(1.60,1.315),(2.06,1.345),(2.06,.945)],[(2.13,.945),(2.13,1.345),(2.80,1.33),(2.98,.945)]],ws=(.985,1.50),rw=(3.27,3.57),seams=[1.10,2.095],seam_low=.36,lamp=(.50,.66,.26,.15),tail=(.60,.78,.17,.24),grille=(.42,.66,.12),taxi=True),
 car_sedan=dict(L=4.62,W=1.74,z0=.24,belt=.93,tum=.17,top=[(0,.73),(.12,.82),(1.38,.955),(2.02,1.37),(2.28,1.415),(2.95,1.40),(3.12,1.36),(3.68,.985),(4.50,.945),(4.62,.86)],ax=(.84,3.60),r=.305,tw=.19,paint=(.055,.075,.12),
   glass=[[(1.62,.975),(2.10,1.325),(2.52,1.345),(2.52,.975)],[(2.59,.975),(2.59,1.345),(3.02,1.325),(3.42,.975)]],ws=(1.44,2.00),rw=(3.15,3.63),seams=[1.56,2.555,3.46],seam_low=.38,lamp=(.60,.67,.34,.15),tail=(.60,.76,.38,.17),grille=(.40,.67,.14)),
 car_4x4=dict(L=4.25,W=1.80,z0=.42,belt=1.20,tum=.09,top=[(0,1.03),(.06,1.10),(1.22,1.19),(1.62,1.79),(1.80,1.86),(4.12,1.85),(4.25,1.72)],ax=(.78,3.28),r=.375,tw=.24,paint=(.115,.14,.085),
   glass=[[(1.42,1.25),(1.72,1.735),(2.28,1.76),(2.28,1.25)],[(2.36,1.25),(2.36,1.76),(3.08,1.76),(3.08,1.25)],[(3.20,1.25),(3.20,1.755),(3.98,1.745),(3.98,1.25)]],ws=(1.255,1.60),rw=None,seams=[1.37,2.32,3.14],seam_low=.55,lamp=(.60,.86,.20,.20),tail=(.74,1.0,.12,.30),grille=(.40,.86,.20),spare=True,rack=True,flat_back=(1.28,1.74,.62)),
 car_pickup=dict(L=5.15,W=1.80,z0=.40,belt=1.10,tum=.13,top=[(0,.95),(.08,1.03),(1.45,1.115),(2.02,1.64),(2.24,1.70),(3.05,1.69),(3.22,1.62),(3.30,1.10),(5.10,1.10),(5.15,1.08)],ax=(.88,4.02),r=.35,tw=.22,paint=(.55,.54,.50),
   glass=[[(1.72,1.14),(2.14,1.58),(2.56,1.605),(2.56,1.14)],[(2.63,1.14),(2.63,1.605),(3.05,1.59),(3.12,1.14)]],ws=(1.49,2.0),rw=None,seams=[1.64,2.595],seam_low=.55,lamp=(.62,.80,.30,.17),tail=(.80,.90,.12,.30),grille=(.42,.80,.17),bed=(3.42,5.06,.62)),
 car_van=dict(L=5.25,W=1.94,z0=.30,belt=1.25,tum=.07,top=[(0,.98),(.08,1.06),(.62,1.24),(1.28,2.06),(1.55,2.24),(1.95,2.30),(5.12,2.28),(5.25,2.16)],ax=(.92,4.12),r=.33,tw=.21,paint=(.74,.74,.71),
   glass=[[(.96,1.26),(1.42,1.90),(2.02,1.94),(2.02,1.26)]],ws=(.66,1.26),rw=None,seams=[.88,2.10,3.42],seam_low=.42,lamp=(.68,.76,.32,.22),tail=(.86,1.05,.12,.55),grille=(.44,.76,.17),flat_back=(1.35,1.98,.60),rail=(2.14,5.0,1.18)),
 car_bus=dict(L=10.6,W=2.50,z0=.36,belt=1.30,tum=.03,top=[(0,2.86),(.10,2.96),(.4,3.02),(10.3,3.02),(10.5,2.96),(10.6,2.86)],ax=(2.55,7.85),r=.48,tw=.27,paint=(.70,.68,.60),
   glass=[[(1.62+i*1.12,1.42),(1.62+i*1.12,2.34),(2.62+i*1.12,2.34),(2.62+i*1.12,1.42)] for i in range(8)],ws=None,rw=None,seams=[],seam_low=.5,lamp=(.86,.72,.36,.22),tail=(1.02,1.0,.16,.42),grille=(.5,.72,.16),front_glass=(1.36,2.52,1.08),flat_back=(1.55,2.40,.95),stripe=(1.02,1.24,(.05,.20,.36)),doors=[(.42,1.42),(5.62,6.62)],bus=True))
def interp(pts,y):
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if y<=b: return p+(q-p)*(y-a)/(b-a)
    return pts[-1][1]
class Car:
    def __init__(s,c): s.c=c; s.L=c['L']; s.hw=c['W']/2
    def z1(s,y):
        # the corners of the roof line are rounded a little
        e=.05; return sum(interp(s.c['top'],min(max(y+d*e,0),s.L)) for d in(-1,-.5,0,.5,1))/5
    def w(s,y,z):
        c=s.c; top=max(p[1] for p in c['top']); u=max(0,(z-c['belt'])/(top-c['belt'])); e=abs(y/s.L-.5)*2; low=max(0,(c['belt']*.62-z)/c['belt'])
        return (s.hw-c['tum']*u**1.1)*(1-.055*max(0,(e-.55)/.45)**2)-.10*low**2+.012*sin(min(1,max(0,(z-c['z0'])/(c['belt']-c['z0'])))*pi)
    def section(s,y,k=0.0):
        z0=s.c['z0']+k; z1=s.z1(y)-k; r=min(.075,(z1-z0)*.3); P=[]; top_w=s.w(y,z1-r)
        for x in(0,.45,.8): P.append((x*(s.w(y,z0+r)-r),z0))
        for a in(0,30,60): P.append((s.w(y,z0+r)-r+r*sin(rad(a))-k*.8,z0+r-r*cos(rad(a))))
        for i in range(9): z=z0+r+(z1-z0-2*r)*i/8; P.append((s.w(y,z)-k*.8,z))
        for a in(30,60,90): P.append((top_w-r+r*cos(rad(a))-k*.8,z1-r+r*sin(rad(a))))
        for x in(.85,.6,.3,0): P.append((x*(top_w-r),z1+.022*(1-x*x)*(1 if s.c.get('bed') is None or y<3.2 else 0)))
        return P
    def side(s,y,z,off,sg): return Vector((sg*(s.w(y,z)+off),y,z))
def mat(n,c,rough=.5,metal=0,emit=None):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; p=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if emit: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=emit
    return m
def mesh(n,V,F,m):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m); me.update(); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); return o
def box(n,c,d,m,bev=.012,rot=None):
    o=mesh(n,[(c[0]+x*d[0]/2,c[1]+y*d[1]/2,c[2]+z*d[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    if rot: M=about(Vector(c),rot); o.data.transform(M)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(d)*.45); b.segments=2 if bev>.02 else 1
    return o
def rounded(P,r,k=4):
    out=[]; n=len(P)
    for i in range(n):
        a,b,c=(Vector((*P[j%n],0)) for j in(i-1,i,i+1)); u=(a-b).normalized(); v=(c-b).normalized(); q=min(r,(a-b).length*.4,(c-b).length*.4)
        for t in range(k+1): t/=k; p=(1-t)**2*(b+u*q)+2*t*(1-t)*b+t*t*(b+v*q); out.append((p.x,p.y))
    return out
def grow(P,d):
    c=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)); return [(c[0]+(x-c[0])*(1+d/max(.05,abs(x-c[0]))) if abs(x-c[0])>.01 else x,c[1]+(y-c[1])*(1+d/max(.05,abs(y-c[1]))) if abs(y-c[1])>.01 else y) for x,y in P]
def sheet(n,P,put,m,r=.05):
    """a flat outline laid on a curved surface: put(a,b) says where; fine enough to follow it"""
    P=rounded(P,r); a0,a1=min(p[0] for p in P),max(p[0] for p in P); b0,b1=min(p[1] for p in P),max(p[1] for p in P); bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,0)) for x,y in P])
    for ax,lo,hi in((0,a0,a1),(1,b0,b1)):
        k=max(1,int((hi-lo)/.22))
        for i in range(1,k):
            co=[0,0,0]; no=[0,0,0]; co[ax]=lo+(hi-lo)*i/k; no[ax]=1; bmesh.ops.bisect_plane(bm,geom=bm.faces[:]+bm.edges[:]+bm.verts[:],plane_co=co,plane_no=no)
    for v in bm.verts: v.co=put(v.co.x,v.co.y)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o)
    return o
def flip_to(o,d):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(d(f.calc_center_median()))<0: f.normal_flip()
    bm.to_mesh(o.data); bm.free()
def wheel(n,c,r,tw,sg,flat=0,steel=True):
    k=28; prof=[(.60,-.36),(.66,-.50),(.80,-.54),(.93,-.50),(.985,-.42),(1,-.30),(1,-.13),(.975,-.12),(.975,-.07),(1,-.06),(1,.06),(.975,.07),(.975,.12),(1,.13),(1,.30),(.985,.42),(.93,.50),(.80,.54),(.66,.50),(.60,.36)]
    def lathe(pr,m,nm):
        V=[];F=[]
        for i in range(k):
            a=2*pi*i/k
            for q,x in pr: V.append((x*tw*sg,cos(a)*q*r,sin(a)*q*r))
        p=len(pr)
        for i in range(k):
            for j in range(p-1): f=(i*p+j,i*p+j+1,((i+1)%k)*p+j+1,((i+1)%k)*p+j); F.append(f if sg<0 else f[::-1])
        return mesh(nm,V,F,m)
    A=lathe(prof,mat('Rubber',(.018,.018,.018),.92),n); B=lathe([(.61,.40),(.62,.44),(.585,.46),(.56,.40),(.53,.22),(.46,.20),(.38,.30),(.22,.34),(.17,.34),(.155,.44),(.0001,.45)],mat('Rim',(.30,.31,.32) if steel else (.06,.06,.06),.38,.75),n+'r'); C=lathe([(.61,-.36),(.50,-.10),(.0001,-.10)],mat('Dark',(.012,.012,.013),.9),n+'c'); parts=[A,B,C]
    for i in range(5):
        a=2*pi*i/5; parts.append(box(n+'n',(.30*tw*sg+.012*sg,cos(a)*.27*r,sin(a)*.27*r),(.02,.028,.028),mat('Chrome',(.55,.56,.57),.22,1),.004))
        parts.append(box(n+'h',(.218*tw*sg,cos(a+.63)*.47*r,sin(a+.63)*.47*r),(.012,.05,.05),mat('Dark',(.012,.012,.013),.9),.01))
    return parts
def join(L,n,smooth=35):
    for o in L:
        only(o)
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    only(*L); bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=n; o.data.name=n
    bpy.ops.object.shade_auto_smooth(angle=rad(smooth)) if False else None
    o.data.set_sharp_from_angle(angle=rad(smooth)); 
    for p in o.data.polygons: p.use_smooth=True
    return o
def go(ID):
    base=ID.replace('_wreck',''); wreck=ID.endswith('_wreck'); c=S[base]; q=Car(c); L=c['L']; reset(); O=f'/home/user/out/{ID}/'; os.makedirs(O+'tex',exist_ok=True)
    Paint=mat('Paint',c['paint'],.32); Glass=mat('Glass',(.018,.024,.026),.06); Black=mat('Black',(.022,.022,.023),.62); Dark=mat('Dark',(.012,.012,.013),.9); Chrome=mat('Chrome',(.55,.56,.57),.22,1); Lamp=mat('Lamp',(.82,.85,.86),.12); Red=mat('Tail',(.36,.012,.01),.2); Amber=mat('Amber',(.72,.24,.02),.2)
    # the body
    ys=sorted(set([0,L]+[round(p[0],3) for p in c['top']]+[round(p[0]+d,3) for p in c['top'] for d in(-.05,.05) if 0<p[0]+d<L]+[round(L*i/28,3) for i in range(29)])); ys=[y for i,y in enumerate(ys) if i==0 or y-ys[i-1]>.018]
    rr=.045; secs=[(0,rr),(.012,rr*.45),(.04,.008)]+[(y,0) for y in ys if .07<y<L-.07]+[(L-.04,.008),(L-.012,rr*.45),(L,rr)]
    V=[];F=[];m=0
    for y,k in secs:
        P=q.section(min(max(y,.0),L),k); ring=P+[(-x,z) for x,z in P[-2:0:-1]]; m=len(ring); V+=[(x,y,z) for x,z in ring]
    n=len(secs)
    for i in range(n-1):
        for j in range(m): F.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    F.append(tuple(range(m))[::-1]); F.append(tuple((n-1)*m+j for j in range(m)))
    body=mesh('Body',V,F,Paint); body.data.materials.append(Dark); only(body); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    cut=[]
    for a in c['ax']:
        for sg in(-1,1):
            k=28; R_=c['r']*1.17; x0,x1=sg*(q.hw-c['tw']-.10),sg*(q.hw+.2); vv=[(x,a+cos(2*pi*i/k)*R_,c['r']+.02+sin(2*pi*i/k)*R_) for x in(x0,x1) for i in range(k)]; ff=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))]; o=mesh('cut',vv,ff,Dark); cut.append(o)
    if c.get('bed'): y0,y1,z=c['bed']; cut.append(box('cut',(0,(y0+y1)/2,z+1),(c['W']-.20,y1-y0,2),Paint,0))
    for o in cut:
        only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        b=body.modifiers.new('c','BOOLEAN'); b.operation='DIFFERENCE'; b.object=o; b.solver='EXACT'; b.material_mode='TRANSFER'; only(body); bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(o)
    parts=[]; out_=lambda p:Vector((p.x,0,0.0))
    def on_side(P,m,off,r=.045,who=(1,-1)):
        for sg in who: o=sheet('s',P,lambda a,b,sg=sg:q.side(a,b,off,sg),m,r); flip_to(o,out_); parts.append(o)
    def on_top(P,m,off,r=.06):
        def put(a,b):
            y=b; d=(q.z1(y+.01)-q.z1(y-.01))/.02; nn=Vector((0,-d,1)).normalized(); W=q.w(y,q.z1(y)-.075); return Vector((a,y,q.z1(y)+.022*(1-min(1,abs(a)/W)**2)))+nn*off
        o=sheet('t',P,put,m,r); flip_to(o,lambda p:Vector((0,0,1))); parts.append(o)
    def on_end(P,m,off,back=False,r=.03):
        o=sheet('e',P,lambda a,b:Vector((a,(L+off if back else -off),b)),m,r); flip_to(o,lambda p:Vector((0,1 if back else -1,0))); parts.append(o)
    G=[g for g in c['glass']]
    for g in G: on_side(grow(g,.022),Black,.003); on_side(g,Glass if not wreck else (Glass if N.noise(Vector((g[0][0],1,2)))>-.1 else Dark),.006)
    if c['ws']:
        a,b=c['ws']; hw=lambda y:q.w(y,q.z1(y)-.05)-.095; on_top([(-hw(a)-.02,a-.025),(hw(a)+.02,a-.025),(hw(b)+.02,b+.025),(-hw(b)-.02,b+.025)],Black,.003); on_top([(-hw(a),a),(hw(a),a),(hw(b),b),(-hw(b),b)],Glass,.007)
        for x in(-.32,.22): p0=(x,a+.0); parts.append(box('wiper',(x+.17,a+.05,q.z1(a+.05)+.026),(.46,.012,.012),Black,.003,R(Y,-4)@R(Z,9)))
    if c['rw']:
        a,b=c['rw']; hw=lambda y:q.w(y,q.z1(y)-.05)-.10; on_top([(-hw(a)-.02,a-.02),(hw(a)+.02,a-.02),(hw(b)+.02,b+.02),(-hw(b)-.02,b+.02)],Black,.003); on_top([(-hw(a),a),(hw(a),a),(hw(b),b),(-hw(b),b)],Glass,.007)
    if c.get('front_glass'): a,b,w_=c['front_glass']; on_end([(-w_-.03,a-.03),(w_+.03,a-.03),(w_+.03,b+.03),(-w_-.03,b+.03)],Black,.004,r=.12); on_end([(-w_,a),(-.02,a),(-.02,b),(-w_,b)],Glass,.009,r=.10); on_end([(.02,a),(w_,a),(w_,b),(.02,b)],Glass,.009,r=.10); on_end([(-.75,b+.10),(.75,b+.10),(.75,b+.32),(-.75,b+.32)],Dark,.006,r=.03)
    if c.get('flat_back'): a,b,w_=c['flat_back']; on_end([(-w_-.025,a-.025),(w_+.025,a-.025),(w_+.025,b+.025),(-w_-.025,b+.025)],Black,.004,True,.07); on_end([(-w_,a),(w_,a),(w_,b),(-w_,b)],Glass,.009,True,.06)
    if base=='car_pickup': W=q.w(3.2,1.5)-.16; o=sheet('b',[(-W,1.14),(W,1.14),(W,1.56),(-W,1.56)],lambda a,b:Vector((a,interp([(1.10,3.305),(1.62,3.225)],b)+.012,b)),Glass,.05); flip_to(o,lambda p:Vector((0,1,0))); parts.append(o)
    # seams: dark lines where the doors part
    zl=c['seam_low']; zt=lambda y:min(q.z1(y)-.10,c['belt']+.0 if not base in('car_van','car_bus') else 99)
    for y in c['seams']:
        t=zt(y); on_side([(y-.004,zl),(y+.004,zl),(y+.004,t),(y-.004,t)],Dark,.0025,.001)
    if len(c['seams'])>1: a,b=c['seams'][0],c['seams'][-1]; on_side([(a,zl-.004),(b,zl-.004),(b,zl+.004),(a,zl+.004)],Dark,.0025,.001)
    if c['ws'] : a=c['ws'][0]-.06; on_top([(-q.hw+.12,a),(q.hw-.12,a),(q.hw-.12,a+.007),(-q.hw+.12,a+.007)],Dark,.002,.001); [on_top([(sg*(q.hw-.115)-.003,.16),(sg*(q.hw-.115)+.003,.16),(sg*(q.hw-.115)+.003,a),(sg*(q.hw-.115)-.003,a)],Dark,.002,.001) for sg in(-1,1)]
    for i,y in enumerate(c['seams'][1:] if not c.get('bus') else []):
        for sg in(-1,1): p=q.side(y-.11,c['belt']-.10,.012,sg); parts.append(box('handle',p,(.024,.13,.026),Black if base!='car_sedan' else Chrome,.006))
    if not c.get('bus'): on_side([(c['ax'][0]+c['r']*1.3,c['belt']-.32),(c['ax'][1]-c['r']*1.3,c['belt']-.32),(c['ax'][1]-c['r']*1.3,c['belt']-.27),(c['ax'][0]+c['r']*1.3,c['belt']-.27)],Black,.010,.012)
    if c.get('stripe'): a,b,col=c['stripe']; on_side([(.15,a),(L-.15,a),(L-.15,b),(.15,b)],mat('Stripe',col,.35),.0035,.02); on_end([(-1.1,a),(1.1,a),(1.1,b),(-1.1,b)],mat('Stripe',col,.35),.003,r=.02)
    if c.get('rail'): a,b,z=c['rail']; on_side([(a,z-.015),(b,z-.015),(b,z+.015),(a,z+.015)],Dark,.004,.004)
    for d in c.get('doors',[]):
        a,b=d; on_side([(a,.42),(b,.42),(b,2.42),(a,2.42)],Black,.004,.05,(-1,)); [on_side([(x,.52),(x+(b-a)/2-.05,.52),(x+(b-a)/2-.05,2.34),(x,2.34)],Glass,.008,.04,(-1,)) for x in(a+.03,(a+b)/2+.02)]
    # ends: lamps, grille, bumpers, plates
    x,z,w_,h=c['lamp']; gx,gz,gh=c['grille']
    on_end([(-gx,gz-gh/2),(gx,gz-gh/2),(gx,gz+gh/2),(-gx,gz+gh/2)],Dark,.006,r=.02)
    for i in range(4): parts.append(box('slat',(0,-.012,gz-gh/2+gh*(i+.5)/4),(gx*1.94,.012,.010),Chrome if base in('car_sedan','car_4x4') else Black,.003))
    for sg in(-1,1):
        on_end([(sg*x-w_/2-.012,z-h/2-.012),(sg*x+w_/2+.012,z-h/2-.012),(sg*x+w_/2+.012,z+h/2+.012),(sg*x-w_/2-.012,z+h/2+.012)],Black,.006,r=.05); parts.append(box('lamp',(sg*x,-.012,z),(w_,.03,h),Lamp if not(wreck and sg>0) else Dark,.014 if base!='car_4x4' else .09))
        parts.append(box('blink',(sg*(x+w_/2+.035) if x+w_/2+.07<q.hw*.94 else sg*(x-w_/2-.05),-.008,z),(.05,.02,h*.9),Amber,.008))
        X,Z_,w2,h2=c['tail']; parts.append(box('tail',(sg*X,L+.010,Z_),(w2,.03,h2),Red,.012)); parts.append(box('blink2',(sg*X,L+.017,Z_+h2*.30),(w2*.9,.03,h2*.24),Amber,.008))
    bz=c['z0']+.13 if not c.get('bus') else .48; bh=.17 if base not in('car_4x4','car_pickup') else .14; bm_=Black if base not in('car_sedan','car_pickup') else Chrome
    for yb,s_ in((-.055,1),(L+.055,-1)):
        parts.append(box('bumper',(0,yb,bz),(c['W']*.965,.15,bh),bm_,.04))
        for sg in(-1,1): parts.append(box('bump2',(sg*(q.hw*.955),yb+s_*.17,bz),(.05,.30,bh*.95),bm_,.02))
        parts.append(box('plate',(0,yb-s_*.081,bz+.0 if yb<0 else bz),(.46,.012,.105),mat('Plate',(.72,.72,.68),.45),.006))
    for sg in(-1,1):
        y=(c['glass'][0][0][0]+.10) if not c.get('bus') else .12; z=(c['belt']+.12) if not c.get('bus') else 2.05; X=q.w(y,z)
        if c.get('bus'): parts+= [box('arm',(sg*(X+.10),-.10,2.3),(.24,.03,.03),Black,.008),box('mirror',(sg*(X+.20),-.12,2.05),(.20,.07,.42),Black,.03)]
        else: parts+= [box('arm',(sg*(X+.04),y,z-.03),(.12,.05,.035),Black,.01),box('mirror',(sg*(X+.13),y-.01,z+.015),(.19,.075,.125 if base!='car_van' else .24),Black,.03),]
    parts.append(box('under',(0,L/2,c['z0']+.03),(c['W']*.72,L*.86,.10),Dark,0)); parts.append(box('pipe',(-q.hw*.55,L-.02,c['z0']-.01),(.05,.22,.05),Chrome,.02))
    if c.get('taxi'):
        parts.append(box('sign',(0,1.98,1.49),(.42,.17,.13),mat('Sign',(.80,.78,.66),.4),.025)); [parts.append(box('bar',(0,y,1.455),(1.02,.03,.025),Black,.006)) for y in(1.85,2.75)]; [parts.append(box('foot',(sg*.50,y,1.425),(.05,.05,.06),Black,.01)) for sg in(-1,1) for y in(1.85,2.75)]; [parts.append(box('rail',(sg*.50,2.3,1.48),(.03,1.0,.025),Black,.006)) for sg in(-1,1)]
    if c.get('rack'):
        for sg in(-1,1): parts.append(box('rail',(sg*.66,2.9,1.955),(.035,2.0,.035),Black,.01)); [parts.append(box('foot',(sg*.66,y,1.91),(.04,.05,.09),Black,.008)) for y in(2.0,2.9,3.8)]
        [parts.append(box('bar',(0,2.0+i*.36,1.955),(1.3,.03,.025),Black,.006)) for i in range(6)]; parts.append(box('snorkel',(-q.hw-.0,1.40,1.55),(.07,.08,.75),Black,.02)); [parts.append(box('step',(sg*(q.hw+.02),(c['ax'][0]+c['ax'][1])/2,.42),(.14,1.55,.04),Black,.012)) for sg in(-1,1)]
    if c.get('spare'):
        for o in wheel('sp',(0,0,0),c['r']*.96,c['tw'],1): o.data.transform(Matrix.Translation((.12,L+.17,1.08))@R(Z,90)); parts.append(o)
    if base=='car_pickup': [parts.append(box('rail',(sg*(q.w(4.2,1.05)-.03),4.2,1.125),(.07,1.72,.04),Black,.012)) for sg in(-1,1)]; on_end([(-.62,.74),(.62,.74),(.62,1.0),(-.62,1.0)],mat('Paint2',tuple(x*.82 for x in c['paint']),.35),.004,True,.03)
    if c.get('bus'): parts.append(box('ac',(0,6.0,3.08),(1.6,2.4,.18),mat('White',(.66,.66,.64),.5),.05)); [parts.append(box('hatch',(0,y,3.05),(.8,.8,.08),mat('White',(.66,.66,.64),.5),.03)) for y in(2.6,8.8)]
    # paint: one picture, painted where each point is on the body
    B=body; only(B); 
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(55),island_margin=.006,scale_to_bounds=True); bpy.ops.object.mode_set(mode='OBJECT')
    from coats import raster
    SZ=1024; P,Nn=raster(B,SZ,SZ,SZ,[0]*len(B.data.vertices)); ok=~np.isnan(P[...,0]); p=P[ok]; no=Nn[ok][:,:3]; st=max(1,len(p)//90000)
    def fb(s,o=0,oc=4): v=np.array([N.fractal(Vector(x)*s+Vector((o,o,o)),1,2,oc) for x in p[::st]]); return np.repeat(v,st)[:len(p)]
    n1,n2=fb(2.2),fb(9,7); streak=np.repeat(np.array([N.fractal(Vector((x[0]*14,x[1]*14,x[2]*1.3)),1,2,3) for x in p[::st]]),st)[:len(p)]
    z=p[:,2]; H=max(t[1] for t in c['top']); col=np.array(c['paint'])[None]*(1+.06*n2[:,None]); lowd=np.clip((c['z0']+.38+.10*n1-z)/.36,0,1); arch=np.zeros(len(p))
    for a in c['ax']: d=np.hypot(p[:,1]-a,z-c['r']); arch=np.maximum(arch,np.clip((c['r']*1.55+.07*n2-d)/.16,0,1)*(np.abs(p[:,0])>q.hw*.6))
    dust=np.clip(.75*lowd+.55*arch+.22*np.clip(no[:,2],0,1)*np.clip(n1+.5,0,1)+.18*np.clip(streak,0,1)*(no[:,2]<.5),0,1)*(1.0 if not wreck else 1.25); dc=np.array([.235,.19,.14])[None]; col=col*(1-dust[:,None]*.62)+dc*dust[:,None]*.62; rough=.30+.45*dust
    rust=np.zeros(len(p))
    if wreck:
        rust=np.clip((n1*1.1+.55*n2+.55*lowd+.6*arch+.35*np.clip(no[:,2],0,1)-.42)*3.0,0,1); rc=np.array([.20,.075,.028])[None]*(1+.75*n2[:,None])+np.array([.10,.035,.0])[None]*np.clip(fb(24,3)[:,None],0,1); col=col*.82*(1-rust[:,None])+np.clip(rc,.012,1)*rust[:,None]; rough=np.maximum(rough+.18,.35+.55*rust)
    srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
    I=np.zeros((SZ,SZ,3),np.float32)+srgb(np.array(c['paint']))[None,None]; I[ok]=srgb(np.clip(col,0,1)); Image.fromarray((np.clip(I,0,1)*255).astype('uint8')).save(O+'tex/v1_c.jpg',quality=92); Q=np.zeros((SZ,SZ,3),np.float32)+np.array([1,.35,0]); Q[ok]=np.stack([np.ones(len(p)),np.clip(rough,0,1),np.zeros(len(p))],-1); Image.fromarray((Q*255).astype('uint8')).save(O+'tex/v1_r.jpg',quality=90)
    Mk=np.zeros((SZ,SZ,3),np.float32)+np.array([0,0,.5]); Mk[ok]=np.stack([dust*.62,rust,np.clip(.5+.5*n2,0,1)],-1); Image.fromarray((np.clip(Mk,0,1)*255).astype('uint8')).save(O+'tex/paintmask.jpg',quality=92)
    B.data.materials[0]=material(ID+'_paint',O+'tex/v1_c.jpg',None,O+'tex/v1_r.jpg'); 
    # one body, four wheels that turn
    whole=join([B]+parts,'Body'); ws=[]
    for a,nm in zip(c['ax'],'FB'):
        for sg,s_ in((-1,'R'),(1,'L')):
            w_=join(wheel('w',(0,0,0),c['r'],c['tw'],sg),'Wheel_'+nm+s_,50); drop=0
            if wreck and (nm+s_) in('FR','BL'): w_.data.transform(Matrix.Translation((0,0,0))@Matrix.Diagonal((1,1,1,1))); [setattr(v,'co',Vector((v.co.x*1.0+(.02*(1 if v.co.x>0 else -1) if v.co.z<-.6*c['r'] else 0),v.co.y,max(v.co.z,-.80*c['r'])))) for v in w_.data.vertices]; drop=.0
            w_.location=(sg*(q.hw-c['tw']*.5-.035),a-L/2,c['r']); ws.append(w_)
    whole.data.transform(Matrix.Translation((0,-L/2,0)))
    if wreck: whole.data.transform(R(Vector((0,1,0)),1.6)@R(Vector((1,0,0)),-.7)); whole.data.transform(Matrix.Translation((0,0,-.035)))
    for w_ in ws: w_.parent=whole
    # every plain colour in one small picture: a car is then three surfaces, a wheel one
    names=[]; 
    for o in [whole]+ws:
        for m_ in o.data.materials:
            if not m_.name.startswith((ID,'Glass')) and m_.name not in names: names.append(m_.name)
    A=np.zeros((8,8*len(names),3),np.float32); Bz=np.zeros((8,8*len(names),3),np.float32)
    for i,nm in enumerate(names):
        pb=[x for x in bpy.data.materials[nm].node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; A[:,i*8:i*8+8]=srgb(np.array(pb.inputs['Base Color'].default_value[:3])); Bz[:,i*8:i*8+8]=(1,pb.inputs['Roughness'].default_value,pb.inputs['Metallic'].default_value)
    Image.fromarray((A*255).round().astype('uint8')).save(O+'tex/parts_c.png'); Image.fromarray((Bz*255).round().astype('uint8')).save(O+'tex/parts_r.png'); PM=material(ID+'_parts',O+'tex/parts_c.png',None,O+'tex/parts_r.png')
    for o in [whole]+ws:
        me=o.data
        if not me.uv_layers: me.uv_layers.new(name='UVMap')
        uv=me.uv_layers[0].data; old=[m_.name for m_ in me.materials]; new=[m_ for m_ in me.materials if m_.name.startswith((ID,'Glass'))]+[PM]; idx=[]
        for p_ in me.polygons:
            nm=old[p_.material_index]
            if nm in names:
                for l in p_.loop_indices: uv[l].uv=((names.index(nm)+.5)/len(names),.5)
                idx.append(len(new)-1)
            else: idx.append([x.name for x in new].index(nm))
        me.materials.clear(); [me.materials.append(x) for x in new]
        for p_,i in zip(me.polygons,idx): p_.material_index=i
    T=[whole]+ws; H=max(v.co.z for v in whole.data.vertices); st_={'v1':{'tris':sum(tris(o) for o in T),'verts':sum(len(o.data.vertices) for o in T),'bones':0,'surfaces':sum(len(o.data.materials) for o in T),'bytes':export(O+'v1.glb',T,anim=False)},'clips':{},'height':round(H,3),'paint':[round(float(x),3) for x in srgb(np.array(c['paint']))]}
    json.dump(st_,open(O+'stats.json','w'),indent=1); print('DONE',ID,st_['v1'],round(H,2))
if __name__=='__main__':
    for i in sys.argv[1:]: go(i)
