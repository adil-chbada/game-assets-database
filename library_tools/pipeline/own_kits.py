# kits made from nothing: board games, sports, the bottom of the sea. usage: own_kits.py board_games|sports|sea_floor
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import bmesh,random,json
from math import sin,cos,pi,radians,sqrt,atan2
K=sys.argv[1]; OUT=f'/home/user/dl/kits/m/{K}/'; os.makedirs(OUT,exist_ok=True); reset(); MATS={}; PARTS=[]; made=[]
def mat(n,c,metal=0,rough=.7):
    if n not in MATS:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; MATS[n]=m
    return MATS[n]
def obj(bm,m,at=(0,0,0),rot=None,smooth=0):
    me=bpy.data.meshes.new('p'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('p',me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m,list) else [m]): me.materials.append(x)
    M=Matrix.Translation(at)@(Matrix.Rotation(radians(rot[2]),4,'Z')@Matrix.Rotation(radians(rot[1]),4,'Y')@Matrix.Rotation(radians(rot[0]),4,'X') if rot else Matrix()); me.transform(M)
    if smooth: only(o); bpy.ops.object.shade_smooth_by_angle(angle=radians(smooth))
    PARTS.append(o); return o
def box(m,s,at,rot=None,bev=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES',profile=.6)
    return obj(bm,m,at,rot,35 if bev else 0)
def lathe(m,P,n=20,at=(0,0,0),smooth=35,rot=None): # P [(r,z)]
    bm=bmesh.new(); R=[]
    for r,z in P: R.append([bm.verts.new((r*cos(2*pi*i/n),r*sin(2*pi*i/n),z)) for i in range(n)] if r>1e-5 else [bm.verts.new((0,0,z))])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            q=[a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]]; u=[]; [u.append(x) for x in q if x not in u]
            if len(u)>2: bm.faces.new(u)
    for e in(R[0],R[-1]):
        if len(e)>1: bm.faces.new(e)
    return obj(bm,m,at,rot,smooth)
def cyl(m,r,a,b,n=10,r2=None,smooth=40): # from point a to point b
    a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); o=lathe(m,[(r,0),(r if r2 is None else r2,d.length)],n,smooth=smooth); o.data.transform(Matrix.Translation(a)@q); return o
def ball(m,r,at=(0,0,0),s=(1,1,1),n=20,smooth=60,sub=None):
    bm=bmesh.new()
    if sub: bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    else: bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=n//2+2,radius=r)
    for v in bm.verts: v.co=Vector((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
    return obj(bm,m,at,None,smooth)
def ring(m,R,r,at=(0,0,0),rot=None,n=32,k=6,smooth=60,arc=1):
    bm=bmesh.new(); N=n if arc==1 else n+1; V=[[bm.verts.new(((R+r*cos(2*pi*j/k))*cos(2*pi*arc*i/n),(R+r*cos(2*pi*j/k))*sin(2*pi*arc*i/n),r*sin(2*pi*j/k))) for j in range(k)] for i in range(N)]
    for i in range(n):
        for j in range(k): bm.faces.new((V[i][j],V[(i+1)%N][j],V[(i+1)%N][(j+1)%k],V[i][(j+1)%k]))
    return obj(bm,m,at,rot,smooth)
def poly(m,pts,h,at=(0,0,0),rot=None,bev=0): # a flat shape (x,y) pushed up by h
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,0)) for x,y in pts]); q=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,h),verts=[v for v in q['geom'] if isinstance(v,bmesh.types.BMVert)])
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    return obj(bm,m,at,rot)
def text(m,s,size,at,rot=None,h=.0002):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=h; c.resolution_u=2; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); only(o); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(m)
    o.data.transform(Matrix.Translation(at)@(Matrix.Rotation(radians(rot[2]),4,'Z')@Matrix.Rotation(radians(rot[1]),4,'Y')@Matrix.Rotation(radians(rot[0]),4,'X') if rot else Matrix())); PARTS.append(o); return o
def done(n):
    only(*PARTS)
    if len(PARTS)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=n
    if n.startswith(('goal_','hoop','scoreboard','podium','bench_team','stand_seats','floodlight')): o.data.transform(Matrix.Rotation(pi,4,'Z')) # the front looks at the player
    z=min(v.co.z for v in o.data.vertices)
    if abs(z)>1e-4 and not n.startswith('x_'): o.data.transform(Matrix.Translation((0,0,-z)))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=OUT+n+'.glb',use_selection=True,export_yup=True,export_animations=False,export_texcoords=False); made.append((n,tris(o))); bpy.data.objects.remove(o); PARTS.clear()
# ------------------------------------------------ board games: real size x 1
def board_games():
    W=[('white',mat('ivory',(.80,.70,.52),rough=.4)),('black',mat('ebony',(.035,.022,.018),rough=.35))]; dark=mat('walnut',(.16,.07,.03),rough=.5); light=mat('maple',(.70,.48,.26),rough=.5); felt=mat('felt',(.05,.25,.12),rough=1)
    base=[(.0,0),(.019,0),(.019,.004),(.0165,.006),(.017,.009),(.0125,.013),(.0095,.018)]
    def neck(h): return base+[(.0075,h*.45),(.0068,h*.62),(.0105,h*.64),(.0105,h*.665),(.0080,h*.68)]
    P=dict(pawn=(.046,[(.0055,.030),(.0095,.0345),(.0095,.0405),(.006,.045),(0,.046)]),rook=(.056,None),bishop=(.072,[(.0085,.052),(.0100,.056),(.0085,.063),(.0045,.0685),(.0028,.070),(.0030,.0725),(0,.074)]),queen=(.084,[(.0080,.062),(.0125,.076),(.0100,.078),(.006,.080),(0,.081)]),king=(.092,[(.0080,.068),(.0118,.080),(.0105,.083),(.004,.085),(0,.0855)]))
    for cn,m in W:
        for p,(h,top) in P.items():
            if p=='rook':
                lathe(m,base+[(.0095,.034),(.0092,.036),(.0125,.038),(.0125,.050),(.0095,.050),(.0095,.046),(0,.046)],24)
                for i in range(6): box(m,(.0052,.0036,.006),(.0109*cos(i*pi/3),.0109*sin(i*pi/3),.052),(0,0,i*60+90))
            else: lathe(m,neck(h*.80 if p!='pawn' else .044)+top if p!='pawn' else base+[(.0062,.026),(.0092,.028),(.0092,.0295)]+top,24)
            if p=='queen':
                for i in range(8): ball(m,.0021,(.0113*cos(i*pi/4),.0113*sin(i*pi/4),.0775),n=8)
                ball(m,.0034,(0,0,.083),n=10)
            if p=='king': box(m,(.0036,.0036,.013),(0,0,.0915)); box(m,(.0100,.0036,.0036),(0,0,.0925))
            if p=='bishop': pass
            done(f'chess_{p}_{cn}')
        lathe(m,base+[(.0135,.020),(0,.021)],24) # the knight: a horse's head cut from a board, thinner to the nose
        H=[(-.0095,.018),(.0105,.018),(.0115,.024),(.0085,.031),(.0070,.036),(.0100,.0385),(.0150,.0370),(.0185,.0385),(.0190,.0430),(.0165,.0475),(.0105,.0525),(.0075,.0580),(.0045,.0625),(.0025,.0575),(-.0030,.0560),(-.0085,.0500),(-.0120,.0410),(-.0125,.0300)]
        bm=bmesh.new(); L=[[bm.verts.new((x,s*w*(1-.45*max(0,(x-.006)/.013)),z)) for x,z in H] for s,w in((-1,.0062),(1,.0062))]; n=len(H)
        bm.faces.new(L[0]); bm.faces.new(L[1][::-1]); [bm.faces.new((L[0][i],L[1][i],L[1][(i+1)%n],L[0][(i+1)%n])) for i in range(n)]; bmesh.ops.bevel(bm,geom=[e for e in bm.edges],offset=.0011,segments=1,affect='EDGES'); obj(bm,m,smooth=30); done(f'chess_knight_{cn}')
        lathe(m,[(0,0),(.016,0),(.0172,.0015),(.0172,.0055),(.016,.007),(.0125,.007),(.0118,.0060),(0,.0060)],28); done(f'checker_{cn}')
        for k in(0,1): lathe(m,[(0,0),(.016,0),(.0172,.0015),(.0172,.0055),(.016,.007),(0,.0070)],28,at=(0,0,k*.0072))
        ring(mat('gold',(.83,.55,.12),metal=.6,rough=.35),.0095,.0012,(0,0,.0143),n=24); done(f'checker_king_{cn}')
        ball(m,.011,s=(1,1,.42),n=20); done(f'go_stone_{cn}')
    q=.05
    for nm,A,B in(('chess_board',light,dark),('chess_board_green',W[0][1],felt)):
        box(dark,(q*8+.05,q*8+.05,.016),(0,0,.008),bev=.003)
        for i in range(8):
            for j in range(8): box(A if (i+j)%2 else B,(q,q,.003),((i-3.5)*q,(j-3.5)*q,.0165))
        done(nm)
    col=dict(red=(.62,.03,.03),blue=(.03,.12,.55),green=(.03,.36,.10),yellow=(.85,.55,.03),white=(.86,.84,.78),black=(.02,.02,.022)); C={k:mat(k,v,rough=.35) for k,v in col.items()}
    pip={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
    for c,d in(('white','black'),('red','white'),('black','white')):
        s=.016; box(C[c],(s,s,s),(0,0,0),bev=.0022)
        for n,ax in((1,'Z'),(6,'-Z'),(2,'X'),(5,'-X'),(3,'Y'),(4,'-Y')):
            R=Vector({'X':(1,0,0),'-X':(-1,0,0),'Y':(0,1,0),'-Y':(0,-1,0),'Z':(0,0,1),'-Z':(0,0,-1)}[ax]).to_track_quat('Z','Y').to_matrix().to_4x4()
            for x,y in pip[n]: o=lathe(C[d],[(.0016,-.0003),(.0016,.00025)],10,at=(x*s*.27,y*s*.27,s/2)); o.data.transform(R)
        done(f'dice_{c}')
    for a in range(7):
        for b in range(a+1):
            box(C['white'],(.024,.048,.0075),(0,0,.00375),bev=.0015); box(C['black'],(.019,.0007,.0004),(0,0,.0076))
            for n,o_ in((a,.012),(b,-.012)):
                for x,y in pip.get(n,[]): lathe(C['black'],[(.0021,0),(.0021,.0003)],10,at=(x*.0062,o_+y*.0068,.0074))
            done(f'domino_{a}_{b}')
    def suit(n,m,s,at,flip=0):
        f=-1 if flip else 1
        if n=='diamonds': pts=[(0,1),(.72,0),(0,-1),(-.72,0)]
        elif n in('hearts','spades'):
            pts=[]; 
            for i in range(28):
                t=2*pi*i/28; pts.append((16*sin(t)**3/17,(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/17+.1))
            if n=='spades': pts=[(x,-y+.12) for x,y in pts][::-1]
        else: pts=None
        def P(p,z=0): poly(m,[(x*s*f,y*s*f) for x,y in p],.00012,at)
        if pts: P(pts)
        else:
            for cx,cy in((0,.48),(-.46,-.18),(.46,-.18)): P([(cx+.44*cos(2*pi*i/14),cy+.44*sin(2*pi*i/14)) for i in range(14)])
        if n in('spades','clubs'): P([(-.10,-.1),(-.34,-.98),(.34,-.98),(.10,-.1)][::-1])
    cw,ch=.063,.088
    def blank(m):
        r=.004; pts=[(x*(cw/2-r)+r*cos(a+k*pi/8),y*(ch/2-r)+r*sin(a+k*pi/8)) for x,y,a in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for k in range(5)]; poly(m,pts,.0006)
        poly(C['red'],[(-.027,-.0395),(-.027,.0395),(.027,.0395),(.027,-.0395)],.0001,(0,0,-.0001)) # the back
    for sn in('hearts','diamonds','clubs','spades'):
        m=C['red'] if sn in('hearts','diamonds') else C['black']
        for r in('A','2','3','4','5','6','7','8','9','10','J','Q','K'):
            blank(C['white'])
            for f in(1,-1): text(m,r,.0135,(-f*.0235,f*.0345,.0007),(0,0,0 if f>0 else 180),.00005); suit(sn,m,.0042,(-f*.0235,f*.0235,.0006),f<0)
            suit(sn,m,.017,(0,0,.0006)); 
            if r in 'JQK': text(C['yellow'],r,.018,(0,0,.0009),None,.00005)
            done(f'card_{sn}_{r.lower()}')
    blank(C['white']); text(C['red'],'JOKER',.0115,(0,0,.0007),(0,0,60),.00005); done('card_joker')
    for i in range(12): box(C['white'],(cw,ch,.0014),(random.uniform(-.0006,.0006),random.uniform(-.0006,.0006),.0008+i*.0014),bev=.0002)
    box(C['red'],(.054,.079,.0002),(0,0,.0176)); done('card_deck')
    for c in('red','blue','green','yellow'):
        lathe(C[c],[(0,0),(.0105,0),(.0110,.002),(.0055,.012),(.0045,.019),(.0065,.021),(0,.021)],18); ball(C[c],.0068,(0,0,.026),n=14); done(f'token_{c}')
        n=.0195; lathe(C[c],[(0,0),(n,0),(n,.0033),(0,.0033)],28); [box(C['white'],(.007,.0032,.0035),((n-.0008)*cos(i*pi/3),(n-.0008)*sin(i*pi/3),.00165),(0,0,i*60+90)) for i in range(6)]; ring(C['white'],.0125,.0006,(0,0,.0033),n=24); done(f'chip_{c}')
    q=.022 # ludo / parchis
    box(dark,(q*15+.03,q*15+.03,.012),(0,0,.006),bev=.002); box(C['white'],(q*15,q*15,.002),(0,0,.0125))
    for (sx,sy),c in(((-1,1),'red'),((1,1),'green'),((1,-1),'yellow'),((-1,-1),'blue')):
        box(C[c],(q*6,q*6,.002),(sx*q*4.5,sy*q*4.5,.0131)); box(C['white'],(q*4,q*4,.002),(sx*q*4.5,sy*q*4.5,.0137))
        for ax,ay in((-1,-1),(1,-1),(1,1),(-1,1)): lathe(C[c],[(0,0),(q*.55,0),(q*.55,.001),(0,.001)],18,at=(sx*q*4.5+ax*q,sy*q*4.5+ay*q,.0145))
    for c,dx,dy in(('red',-1,0),('green',0,1),('yellow',1,0),('blue',0,-1)):
        for i in range(1,7): box(C[c],(q*.92,q*.92,.002),(dx*q*i,dy*q*i,.0131))
        sx,sy={'red':(-6,1),'green':(1,6),'yellow':(6,-1),'blue':(-1,-6)}[c]; box(C[c],(q*.92,q*.92,.002),(sx*q,sy*q,.0131))
    for i in range(-7,8):
        for j in(-1.5,-.5,.5,1.5):
            if abs(i)>1: 
                for a,b in(((i-.5)*q,j*q),): 
                    if j in(-1.5,-.5,.5,1.5): box(C['black'],(q,.0006,.0004),(i*q,j*q,.0143)); box(C['black'],(.0006,q,.0004),(j*q,i*q,.0143))
    done('ludo_board')
    lathe(dark,[(0,0),(.034,0),(.036,.002),(.032,.05),(.038,.09),(.0345,.09),(.029,.05),(.029,.006),(0,.006)],28); done('dice_cup')
    box(dark,(.48,.42,.03),(0,0,.015),bev=.004) # backgammon
    for s in(-1,1):
        box(felt,(.205,.38,.004),(s*.1125,0,.030))
        for side in(-1,1):
            for i in range(6): x=s*.1125+(i-2.5)*.034; poly(W[(i+(side>0))%2][1],[(x-.0145,side*.185),(x+.0145,side*.185),(x,side*.03)][::side],.0008,(0,0,.032))
    for a,b in(((-.235,0),(.01,.42)),((.235,0),(.01,.42)),((0,.205),(.48,.01)),((0,-.205),(.48,.01)),((0,0),(.02,.4))): box(dark,(b[0],b[1],.022),(a[0],a[1],.041),bev=.002)
    done('backgammon_board')
exec(open('/home/user/tools/own_kits_b.py').read())
random.seed(4); globals()[K](); print('DONE',K,len(made),'max',sorted(made,key=lambda x:-x[1])[:4])
