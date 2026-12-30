# ------------------------------------------------ sports
def net(m,A,B,C_,D_,nx,ny,r=.006): # a net between four corners: thin crossing strips
    A,B,C_,D_=map(Vector,(A,B,C_,D_))
    bm=bmesh.new()
    def strip(p,q,n):
        s=(q-p).normalized().cross(n).normalized()*r; bm.faces.new([bm.verts.new(x) for x in(p-s,q-s,q+s,p+s)])
    n=(B-A).cross(D_-A).normalized()
    for i in range(nx+1): t=i/nx; strip(A.lerp(B,t),D_.lerp(C_,t),n)
    for j in range(ny+1): t=j/ny; strip(A.lerp(D_,t),B.lerp(C_,t),n)
    f=bm.faces[:]; g=bmesh.ops.duplicate(bm,geom=f); bmesh.ops.reverse_faces(bm,faces=[x for x in g['geom'] if isinstance(x,bmesh.types.BMFace)])
    me=bpy.data.meshes.new('net'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('net',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); PARTS.append(o)
def sports():
    w=mat('white',(.86,.86,.84),rough=.5); k=mat('black',(.02,.02,.022),rough=.5); o=mat('orange',(.80,.22,.03),rough=.7); r=mat('red',(.66,.04,.03)); b=mat('blue',(.03,.16,.55)); y=mat('yellow',(.88,.62,.04)); gr=mat('steel',(.50,.52,.55),metal=.5,rough=.4); g=mat('grass',(.13,.36,.07),rough=1); g2=mat('grass_light',(.17,.43,.09),rough=1); wd=mat('wood',(.58,.36,.17)); clay=mat('clay',(.55,.20,.09),rough=1); gold=mat('gold',(.85,.55,.10),metal=.7,rough=.3); sil=mat('silver',(.62,.64,.67),metal=.7,rough=.3); brz=mat('bronze',(.45,.22,.08),metal=.6,rough=.35); lamp=mat('lamp',(1,.96,.82)); nw=mat('net',(.80,.80,.78))
    # football: 12 black pieces and 20 white ones
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bmesh.ops.bevel(bm,geom=bm.verts[:],offset=100/3,offset_type='PERCENT',segments=1,affect='VERTICES')
    for f in bm.faces: f.material_index=1 if len(f.verts)==5 else 0
    fs=bm.faces[:]; bmesh.ops.inset_individual(bm,faces=fs,thickness=.018,depth=0); 
    for f in bm.faces:
        if f not in fs: f.material_index=1
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
    for v in bm.verts: v.co=v.co.normalized()*.11
    obj(bm,[w,k],smooth=70); done('ball_football')
    ball(o,.12,n=24); [ring(k,.1202,.0016,rot=q,n=32,k=4) for q in((0,0,0),(90,0,0),(0,90,0))]; [ring(k,.085,.0016,(sx*.085,0,0),(0,90,0),n=24,k=4) for sx in(1,-1)]; done('ball_basketball')
    ball(mat('tennis',(.62,.80,.06),rough=1),.033,n=16); ring(w,.0325,.0011,rot=(35,20,0),n=24,k=4); done('ball_tennis')
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=12,radius=.105)
    for f in bm.faces: f.material_index=int((atan2(*f.calc_center_median().yx)+pi)/(2*pi)*6-.01)%3
    obj(bm,[w,b,y],smooth=70); done('ball_volleyball')
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=12,radius=.2)
    for f in bm.faces: f.material_index=int((atan2(*f.calc_center_median().yx)+pi)/(2*pi)*6-.01)%6
    obj(bm,[r,w,b,w,y,w],smooth=70); done('ball_beach')
    ball(clay,.095,s=(1.55,1,1),n=20); ring(w,.0885,.004,(.055,0,0),(0,90,0),k=4); ring(w,.0885,.004,(-.055,0,0),(0,90,0),k=4); done('ball_rugby')
    ball(b,.108,n=24); [ball(k,.013,(.03*x,.02*yy,.099),n=8) for x,yy in((-1,1),(1,1),(0,-1))]; done('ball_bowling')
    lathe(w,[(0,0),(.026,0),(.033,.02),(.060,.11),(.052,.17),(.028,.235),(.022,.27),(.032,.325),(.030,.355),(.018,.378),(0,.381)],20); ring(r,.0235,.006,(0,0,.25),k=6); ring(r,.0225,.006,(0,0,.275),k=6); done('bowling_pin')
    ball(w,.0215,n=12); done('ball_golf'); ball(w,.037,n=16); ring(r,.0365,.0014,rot=(30,25,0),n=24,k=4); done('ball_baseball')
    def goal(n,W,H,D):
        t=.06
        for x in(-W/2,W/2): cyl(w,t,(x,0,0),(x,0,H),12); cyl(gr,.025,(x,0,H),(x,-D*.45,H),8); cyl(gr,.025,(x,-D*.45,H),(x,-D,0),8); cyl(gr,.025,(x,0,.02),(x,-D,.02),8)
        cyl(w,t,(-W/2-t,0,H),(W/2+t,0,H),12); cyl(gr,.025,(-W/2,-D,.02),(W/2,-D,.02),8); c=.22 if W>4 else .16
        net(nw,(-W/2,-D,.02),(W/2,-D,.02),(W/2,-D*.45,H),(-W/2,-D*.45,H),int(W/c),int(H/c)); net(nw,(-W/2,-D*.45,H),(W/2,-D*.45,H),(W/2,0,H),(-W/2,0,H),int(W/c),max(2,int(D*.45/c)))
        for x in(-W/2,W/2): net(nw,(x,-D,.02),(x,0,.02),(x,0,H),(x,-D*.45,H),max(3,int(D/c)),int(H/c))
        done(n)
    goal('goal_football',7.32,2.44,2.0); goal('goal_small',3.0,2.0,1.1); goal('goal_mini',1.5,1.0,.7)
    cyl(gr,.08,(0,-1.2,0),(0,-1.2,2.9),12); cyl(gr,.06,(0,-1.2,2.8),(0,-.05,3.35),10); box(k,(.7,.9,.12),(0,-1.2,.06),bev=.02); box(w,(1.8,.04,1.05),(0,0,3.4),bev=.01)
    for q in((.62,.02,(0,.025,3.62)),(.62,.02,(0,.025,3.17)),(.02,.45,(-.3,.025,3.395)),(.02,.45,(.3,.025,3.395))): box(r,(q[0]*(1),.01,q[1]) if q[0]>.1 else (.02,.01,q[1]),q[2])
    ring(o,.23,.012,(0,.40,3.05),n=24,k=8); box(o,(.12,.18,.03),(0,.10,3.04))
    for i in range(12):
        a,bb=2*pi*i/12,2*pi*(i+1)/12
        for d in(1,-1): cyl(nw,.004,(.225*cos(a),.40+.225*sin(a),3.04),(.13*cos(a+d*.5),.40+.13*sin(a+d*.5),2.62),4,smooth=0)
    done('hoop_basketball')
    for x in(-6.4,6.4): cyl(k,.05,(x,0,0),(x,0,1.07),10)
    net(k,(-6.4,0,.05),(6.4,0,.05),(6.4,0,.98),(-6.4,0,.98),70,6,.005); box(w,(12.8,.02,.07),(0,0,1.0)); done('net_tennis')
    for x in(-5,5): cyl(b,.05,(x,0,0),(x,0,2.5),10); ball(b,.055,(x,0,2.5),n=10)
    net(k,(-5,0,1.45),(5,0,1.45),(5,0,2.4),(-5,0,2.4),50,8,.005); box(w,(10,.02,.06),(0,0,2.42)); done('net_volleyball')
    cyl(w,.015,(0,0,0),(0,0,1.5),8); poly(r,[(0,0),(.42,.15),(0,.30)],.008,(.01,.004,1.18),(90,0,0)); done('corner_flag')
    lathe(o,[(.03,.0),(.13,.0),(.115,.02),(.05,.075),(.035,.075)],18); done('cone_flat'); box(o,(.34,.34,.03),(0,0,.015),bev=.008); lathe(o,[(.12,.03),(.03,.46),(0,.46)],16); lathe(w,[(.095,.13),(.076,.215)],16); done('cone')
    for x in(-.6,.6): cyl(gr,.018,(x,0,0),(x,0,.9),8); cyl(gr,.018,(x,-.55,.02),(x,.05,.02),8)
    box(w,(1.25,.025,.08),(0,0,.88)); [box(r,(.2,.027,.08),(-.4+i*.4,0,.88)) for i in range(3)]; done('hurdle')
    box(b,(4,.45,.06),(0,0,.45),bev=.01); [box(gr,(.06,.4,.45),(x,0,.22)) for x in(-1.7,0,1.7)]; box(b,(4,.05,.4),(0,-.25,.8),bev=.01)
    for x in(-2.05,2.05): box(gr,(.05,1.2,2),(x,-.1,1.0)) if 0 else cyl(gr,.03,(x,-.5,0),(x,-.5,2.1),8); cyl(gr,.03,(x,-.5,2.1),(x,.7,2.25),8)
    box(mat('roof',(.55,.70,.80),rough=.3),(4.2,1.3,.04),(0,.1,2.2),(7,0,0)); done('bench_team')
    for i in range(4): box(gr,(6,.8,.12),(0,-.8*i,.45*(i+1)-.06)); box([b,r,b,r][i],(5.9,.35,.06),(0,-.8*i-.1,.45*(i+1)+.38),bev=.01); [box(gr,(.05,.3,.38),(x,-.8*i-.1,.45*(i+1)+.19)) for x in(-2.7,0,2.7)]; [box(gr,(.1,.1,.45*(i+1)-.1),(x,-.8*i-.3,(.45*(i+1)-.1)/2)) for x in(-2.8,2.8)]
    for x in(-2.95,2.95): cyl(gr,.025,(x,-2.8,1.8),(x,-2.8,2.9),6)
    cyl(gr,.025,(-2.95,-2.8,2.9),(2.95,-2.8,2.9),6); done('stand_seats')
    cyl(gr,.14,(0,0,0),(0,0,11),10,.09); box(gr,(2.4,.15,1.6),(0,.05,11.4)); [box(lamp,(.42,.08,.42),(-.8+i*.53,.16,11.05+j*.6),bev=.02) for i in range(4) for j in range(2)]; box(k,(.8,.8,.3),(0,0,.15),bev=.03); done('floodlight')
    [cyl(gr,.08,(x,0,0),(x,0,2.4),8) for x in(-1.2,1.2)]; box(k,(3.4,.25,1.6),(0,0,3.1),bev=.03); text(y,'2 : 1',.9,(0,.13,3.0),(90,0,180),.01); text(w,'HOME      AWAY',.22,(0,.13,3.62),(90,0,180),.01); done('scoreboard')
    for i,(x,h,m) in enumerate(((0,.9,gold),(-1.1,.6,sil),(1.1,.4,brz))): box(w,(1.08,1,h),(x,0,h/2),bev=.02); text(m,str(i+1),.42,(x,.505,h*.52),(90,0,180),.012)
    done('podium')
    lathe(gold,[(0,0),(.075,0),(.075,.02),(.03,.05),(.014,.09),(.02,.12),(.05,.16),(.078,.24),(.082,.32),(.072,.32),(.066,.24),(.03,.17),(0,.165)],24); [ring(gold,.045,.008,(sx*.088,0,.245),(90,0,0),n=18,k=6) for sx in(1,-1)]; box(k,(.17,.17,.05),(0,0,-.025),bev=.005); done('trophy_cup')
    for nm,m in(('gold',gold),('silver',sil),('bronze',brz)): lathe(m,[(0,0),(.034,0),(.036,.002),(.036,.005),(.032,.006),(.030,.0045),(0,.0045)],28); text(m,'1' if nm=='gold' else '2' if nm=='silver' else '3',.036,(0,0,.005),None,.0012); [poly(r if s>0 else b,[(0,.034),(s*.03,.15),(s*.03+s*.022,.15),(s*.014,.034)][::s],.0012,(0,0,.002)) for s in(1,-1)]; done('medal_'+nm)
    ring(r,.125,.010,(0,0,.52),(90,0,0),n=24,k=8); PARTS[-1].data.transform(Matrix.Translation((0,0,.52))@Matrix.Scale(1.25,4,(0,0,1))@Matrix.Translation((0,0,-.52))); net(nw,(-.09,0,.41),(.09,0,.41),(.09,0,.63),(-.09,0,.63),8,10,.0012); cyl(r,.009,(-.045,0,.375),(0,0,.27),8); cyl(r,.009,(.045,0,.375),(0,0,.27),8); cyl(k,.016,(0,0,0),(0,0,.27),10); done('racket_tennis')
    lathe(wd,[(0,0),(.022,0),(.024,.01),(.0135,.03),(.0140,.25),(.031,.55),(.033,.78),(.026,.83),(0,.835)],16); lathe(k,[(.0142,.03),(.0148,.25)],14); done('bat_baseball')
    ball(r,.085,(0,0,.16),s=(1,.95,1.1),n=16); ball(r,.045,(.075,.02,.15),s=(.8,.9,1.5),n=12); lathe(w,[(.055,0),(.062,.09),(.055,.10)],16); done('glove_boxing')
    cyl(gr,.014,(-.18,0,.1),(.18,0,.1),10); [lathe(k,[(.03,0),(.1,.01),(.1,.075),(.03,.085)],18,at=(sx*.10-(.0 if sx>0 else .085),0,.1),rot=(0,90,0)) for sx in(1,-1)]; done('dumbbell')
    cyl(gr,.014,(-1.1,0,.225),(1.1,0,.225),10); [lathe(m,[(.03,0),(R,.005),(R,.045),(.03,.05)],24,at=(x,0,.225),rot=(0,90,0)) for x,R,m in((.75,.225,r),(.81,.225,r),(.87,.15,b),(-.80,.225,r),(-.86,.225,r),(-.92,.15,b))]; done('barbell')
    box(k,(.3,1.2,.08),(0,0,.45),bev=.02); [box(gr,(.4,.06,.42),(0,yy,.21)) for yy in(-.45,.45)]; [cyl(gr,.03,(x,.45,0),(x,.45,1.15),8) for x in(-.5,.5)]; box(gr,(1.0,.06,.06),(0,.45,.1)); [ring(gr,.04,.012,(x,.5,1.17),(0,90,0),n=12,k=6) for x in(-.5,.5)]; done('weight_bench')
    cyl(k,.02,(0,0,2.6),(0,0,3.0),6); lathe(r,[(0,1.4),(.17,1.42),(.18,1.5),(.18,2.4),(.17,2.5),(0,2.6)],18); [ring(k,.181,.008,(0,0,z),k=4) for z in(1.6,2.3)]; box(gr,(.1,.1,3.1),(0,-.9,1.55)); box(gr,(.1,1.0,.1),(0,-.45,3.05)); box(gr,(1,1.6,.08),(0,-.6,.04)); done('punching_bag')
    # fields: flat floors with their lines
    def field(n,W,H,base,lines,stripes=None):
        box(base,(W+4,H+4,.1),(0,0,-.05))
        if stripes:
            s=W/stripes[0]; [box(stripes[1],(s,H,.004),(-W/2+s*(i+.5),0,.002)) for i in range(0,stripes[0],2)]
        for l in lines:
            if l[0]=='l': _,x0,y0,x1,y1=l; box(w,(max(abs(x1-x0),0)+.1,max(abs(y1-y0),0)+.1,.004),((x0+x1)/2,(y0+y1)/2,.006))
            elif l[0]=='c':
                _,x,yy,R,a0,a1=l; N=max(8,int(48*(a1-a0)/360)); bm=bmesh.new(); V=[(bm.verts.new((x+(R-.05)*cos(t),yy+(R-.05)*sin(t),.008)),bm.verts.new((x+(R+.05)*cos(t),yy+(R+.05)*sin(t),.008))) for t in[radians(a0+(a1-a0)*i/N) for i in range(N+1)]]; [bm.faces.new((a[0],a[1],c[1],c[0])) for a,c in zip(V,V[1:])]; q=obj(bm,w)
                if q.data.polygons[0].normal.z<0: q.data.flip_normals()
        done('x_'+n) if 0 else done(n)
    R_=lambda x0,y0,x1,y1:[('l',x0,y0,x1,y0),('l',x0,y1,x1,y1),('l',x0,y0,x0,y1),('l',x1,y0,x1,y1)]
    field('pitch_football',60,40,g,R_(-30,-20,30,20)+[('l',0,-20,0,20),('c',0,0,6,0,360),('c',0,0,.15,0,360)]+[z for s in(1,-1) for z in R_(s*30,-11,s*20,11)+R_(s*30,-6,s*26.5,6)+[('c',s*22.5,0,.12,0,360)]],(10,g2))
    field('pitch_small',28,16,g,R_(-14,-8,14,8)+[('l',0,-8,0,8),('c',0,0,2.5,0,360)]+[z for s in(1,-1) for z in R_(s*14,-4,s*10,4)],(8,g2))
    pk=mat('parquet',(.62,.36,.15),rough=.35)
    field('court_basketball',28,15,pk,R_(-14,-7.5,14,7.5)+[('l',0,-7.5,0,7.5),('c',0,0,1.8,0,360)]+[z for s in(1,-1) for z in R_(s*14,-2.45,s*8.2,2.45)+[('c',s*8.2,0,1.8,0,360),('c',s*12.4,0,6.75,90 if s>0 else -90,270 if s>0 else 90)]])
    field('court_tennis',23.77,10.97,clay,R_(-11.885,-5.485,11.885,5.485)+R_(-11.885,-4.115,11.885,4.115)+R_(-6.4,-4.115,6.4,4.115)+[('l',-6.4,0,6.4,0)])
    # a boxing ring
    box(k,(7,7,1),(0,0,.5)); box(mat('canvas',(.62,.66,.72),rough=.9),(6.9,6.9,.06),(0,0,1.03),bev=.02)
    for sx,sy,m in((-1,-1,r),(1,1,b),(1,-1,w),(-1,1,w)): cyl(gr,.06,(sx*3,sy*3,1),(sx*3,sy*3,2.45),10); box(m,(.24,.24,1.15),(sx*2.92,sy*2.92,1.75),(0,0,45),bev=.03)
    for z,m in((1.45,r),(1.8,w),(2.15,b)): [cyl(m,.025,a,c,8) for a,c in(((-3,-3,z),(3,-3,z)),((3,-3,z),(3,3,z)),((3,3,z),(-3,3,z)),((-3,3,z),(-3,-3,z)))]
    [box(gr,(1.2,.3,.06),(2.2,-3.6-.3*i,.8-.25*i)) for i in range(4)]; done('boxing_ring')
# ------------------------------------------------ the bottom of the sea
def tube(m,pts,r0,r1,n=6,cap=True):
    bm=bmesh.new(); prev=None
    for i,p in enumerate(pts):
        p=Vector(p); d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized(); q=d.to_track_quat('Z','Y'); r=r0+(r1-r0)*i/(len(pts)-1); R=[bm.verts.new(p+q@Vector((r*cos(2*pi*j/n),r*sin(2*pi*j/n),0))) for j in range(n)]
        if prev: [bm.faces.new((prev[j],prev[(j+1)%n],R[(j+1)%n],R[j])) for j in range(n)]
        prev=R
    t=bm.verts.new(Vector(pts[-1])+d*r1); [bm.faces.new((prev[j],prev[(j+1)%n],t)) for j in range(n)]; return obj(bm,m)
def sea_floor():
    C={k:mat(k,v,rough=.85) for k,v in dict(coral_red=(.70,.09,.07),coral_pink=(.80,.24,.36),coral_orange=(.85,.34,.05),coral_violet=(.34,.12,.55),coral_yellow=(.85,.62,.12),coral_blue=(.08,.28,.62),sand_=(.72,.58,.36),weed=(.06,.30,.10),weed_light=(.24,.46,.08),weed_red=(.34,.05,.08),stone=(.28,.30,.33),shell=(.82,.66,.54),shell_in=(.90,.72,.70),pearl=(.92,.90,.88),rust=(.24,.10,.05),dark=(.03,.03,.04)).items()}
    rnd=random.Random(7)
    def branch(m,p,d,l,r,k,flat=0):
        p=Vector(p); d=Vector(d).normalized(); mid=p+d*l*.5+Vector((rnd.uniform(-1,1),0 if flat else rnd.uniform(-1,1),0))*l*.08; e=p+d*l; tube(m,[p,mid,e],r,r*.72,6 if r>.02 else 5)
        if k:
            for i in range(3 if rnd.random()<.5 else 2):
                a=rnd.uniform(.35,.85)*(-1 if i%2 else 1); q=Vector((a,0 if flat else rnd.uniform(-.7,.7),0)); q=q if flat else Matrix.Rotation(rnd.uniform(0,2*pi),3,'Z')@q; branch(m,e,d+q,l*rnd.uniform(.62,.84),r*.7,k-1,flat)
    for c in('red','pink','orange','violet'): [branch(C['coral_'+c],(0,0,0),(rnd.uniform(-.5,.5),rnd.uniform(-.5,.5),1),.34,.065,3) for _ in range(3)]; done('coral_branch_'+c)
    for c in('violet','yellow','red'): branch(C['coral_'+c],(0,0,0),(0,0,1),.42,.05,5,1); branch(C['coral_'+c],(0,0,0),(.6,0,1),.36,.045,4,1); branch(C['coral_'+c],(0,0,0),(-.6,0,1),.36,.045,4,1); done('coral_fan_'+c)
    from mathutils import noise
    for c in('pink','yellow','orange'):
        o=ball(C['coral_'+c],.42,s=(1.1,1,.72),sub=4,smooth=0)
        for v in o.data.vertices: q=v.co*9; v.co*=1+.10*(abs(noise.noise(q))*2-.4)
        only(o); bpy.ops.object.shade_smooth_by_angle(angle=radians(28)); done('coral_brain_'+c)
    for c in('orange','violet','blue'):
        for i in range(6):
            a,rr=rnd.uniform(0,6.28),rnd.uniform(0,.24) if i else 0; h=rnd.uniform(.3,.95); r=.055+.05*rnd.random(); lathe(C['coral_'+c],[(r*.6,0),(r,h*.5),(r*1.25,h),(r*.95,h),(r*.7,h*.6),(0,h*.55)],9,at=(rr*cos(a),rr*sin(a),0),smooth=0)
        done('sponge_tube_'+c)
    for c in('blue','pink'):
        for z,R in((.32,.75),(.52,.5),(.22,.4)): x=rnd.uniform(-.25,.25); lathe(C['coral_'+c],[(.06,0),(.05,z*.7),(R*.6,z*.93),(R,z),(R*.97,z+.035),(0,z+.02)],13,at=(x,x*.6,0),smooth=0)
        done('coral_table_'+c)
    def ribbon(m,x,yy,h,w_,sw,ph):
        n=max(5,int(h/.25)); bm=bmesh.new(); V=[]
        for i in range(n+1): t=i/n; a=sin(t*4+ph)*sw*t; ww=w_*(1-t)**.5*(1+.35*sin(t*9+ph)); V.append([bm.verts.new((x+a+s*ww*cos(ph),yy+a*.4+s*ww*sin(ph),t*h)) for s in(-1,1)])
        [bm.faces.new((a[0],a[1],c[1],c[0])) for a,c in zip(V,V[1:])]; f=bm.faces[:]; q=bmesh.ops.duplicate(bm,geom=f); bmesh.ops.reverse_faces(bm,faces=[z for z in q['geom'] if isinstance(z,bmesh.types.BMFace)])
        me=bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('r',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); PARTS.append(o)
    for n,m,h,cnt in(('kelp_tall','weed',4.2,7),('kelp','weed_light',2.2,8),('seaweed_red','weed_red',.8,12),('seaweed','weed',.55,14)):
        for i in range(cnt): a=rnd.uniform(0,6.28); q=rnd.uniform(0,.12+h*.06); ribbon(C[m],q*cos(a),q*sin(a),h*rnd.uniform(.6,1),.035+h*.02,h*.10,rnd.uniform(0,6.28))
        done(n)
    for c in('pink','orange'):
        lathe(C['sand_'],[(.16,0),(.19,.06),(.15,.16),(0,.16)],12,smooth=0)
        for i in range(22): a=i*2.4; q=.13*sqrt(i/22); tube(C['coral_'+c],[(q*cos(a),q*sin(a),.15),(q*1.6*cos(a),q*1.6*sin(a),.27),(q*2.3*cos(a+.3),q*2.3*sin(a+.3),.35)],.018,.013,5)
        done('anemone_'+c)
    for c in('orange','red','violet'):
        bm=bmesh.new(); R=[bm.verts.new((( .2 if i%2==0 else .075)*cos(i*pi/5),(.2 if i%2==0 else .075)*sin(i*pi/5),.008)) for i in range(10)]; t=bm.verts.new((0,0,.05)); bo=bm.verts.new((0,0,0)); [bm.faces.new((R[i],R[(i+1)%10],t)) or bm.faces.new((R[(i+1)%10],R[i],bo)) for i in range(10)]; obj(bm,C['coral_'+c]); done('starfish_'+c)
    def scallop(m,open_=0,s=1):
        bm=bmesh.new(); n=16; c0=bm.verts.new((0,0,0)); A=[]
        for i in range(n+1): a=radians(-78+156*i/n); R=.16*s*(1-.12*abs(sin(a))); A.append((bm.verts.new((R*.55*sin(a),R*.55*cos(a),.045*s+(.010*s if i%2 else 0))),bm.verts.new((R*sin(a),R*cos(a),(.012*s if i%2 else 0)))))
        for a,b_ in zip(A,A[1:]): bm.faces.new((c0,a[0],b_[0])); bm.faces.new((a[0],a[1],b_[1],b_[0]))
        f=bm.faces[:]; q=bmesh.ops.duplicate(bm,geom=f); [setattr(v,'co',v.co-Vector((0,0,.006*s))) for v in q['geom'] if isinstance(v,bmesh.types.BMVert)]; me=bpy.data.meshes.new('s'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.transform(Matrix.Rotation(radians(open_),4,'X')); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); PARTS.append(o); return o
    scallop(C['shell']); done('shell'); o=scallop(C['shell'],0,3.2); o.data.transform(Matrix.Rotation(pi,4,'Y')); scallop(C['shell_in'],48,3.2); ball(C['pearl'],.055,(0,.22,.0),n=14); done('clam_pearl')
    P=[]; 
    for i in range(44): t=i/43; a=t*4*2*pi; R=.13*(1-t)**1.1; P.append((R*cos(a),R*sin(a),.05+t*.32))
    tube(C['shell'],P,.075,.006,7); done('shell_spiral')
    ball(C['dark'],.09,(0,0,.08),n=10); [cyl(C['dark'],.007,Vector((sin(t)*cos(p),sin(t)*sin(p),cos(t)))*.08+Vector((0,0,.08)),Vector((sin(t)*cos(p),sin(t)*sin(p),cos(t)))*.2+Vector((0,0,.08)),4,.001,0) for t,p in[(math.acos(1-1.5*(i+.5)/42),i*2.4) for i in range(42)]]; done('sea_urchin')
    def rock(n,s,seed,m='stone'):
        o=ball(C[m],1,sub=3,smooth=0)
        for v in o.data.vertices: q=v.co*1.1+Vector((seed,0,0)); d=1+.42*noise.noise(q)+.16*noise.noise(q*2.7); v.co=Vector((v.co.x*s[0]*d,v.co.y*s[1]*d,max(v.co.z*s[2]*d,-.12)))
        return o
    rock('a',(1.2,.9,.7),3); done('sea_rock'); rock('b',(.8,.8,1.7),9); done('sea_rock_tall'); rock('c',(2.2,1.6,.55),14); done('sea_rock_flat')
    N=14; bm=bmesh.new(); prev=None # an arch to swim through
    for i in range(N+1):
        a=pi*i/N; c=Vector((2.1*cos(a),0,2.3*sin(a))); u=Vector((cos(a),0,sin(a))); R=[]
        for j in range(8): b_=2*pi*j/8; q=c+(u*cos(b_)+Vector((0,1,0))*sin(b_))*(.62+.3*noise.noise(c+Vector((j*.6,1,0)))+.18*abs(cos(a))); R.append(bm.verts.new(q))
        if prev: [bm.faces.new((prev[j],prev[(j+1)%8],R[(j+1)%8],R[j])) for j in range(8)]
        else: bm.faces.new(R)
        prev=R
    bm.faces.new(prev); obj(bm,C['stone']); done('sea_arch')
    r=C['rust']; cyl(r,.05,(0,0,.1),(0,0,1.7),8); cyl(r,.035,(-.45,0,1.45),(.45,0,1.45),8); ring(r,.12,.03,(0,0,1.85),(90,0,0),n=16,k=6); ring(r,.62,.05,(0,0,.70),(90,0,180),n=14,k=6,arc=.5); [poly(r,[(0,0),(.16,.12),(.02,.30)],.05,(sx*.60-(.03 if sx<0 else 0),.025,.62),(90,0,0) if sx>0 else (90,0,0)) for sx in(1,-1)]; done('anchor')
    lathe(C['sand_'],[(0,0),(.10,.02),(.22,.22),(.23,.38),(.12,.55),(.085,.62),(.12,.68),(.09,.68),(.06,.60),(0,.55)],14); [ring(C['sand_'],.085,.018,(sx*.13,0,.55),(90,0,0),n=12,k=5) for sx in(1,-1)]; PARTS[0].data.transform(Matrix.Identity(4)); done('amphora')
    # a broken boat lying on the sand
    wd=mat('old_wood',(.16,.09,.05),rough=1); wl=mat('old_wood_light',(.25,.15,.08),rough=1)
    for i in range(9):
        t=i/8; w_=1.25*sin(pi*(.12+.80*t))**.7
        P=[(sin(a)*w_,(t-.5)*7,1.35*(1-cos(a))) for a in[radians(x) for x in range(-95,96,19)]]
        if i in(5,6): P=P[:6]
        [cyl(wd,.05,p,q,5,smooth=0) for p,q in zip(P,P[1:])]
    for a in range(-90,91,12):
        if a in(-54,18,66): continue
        a_=radians(a); e=rnd.uniform(.55,1) if a>20 else 1; Q=[(sin(a_)*1.25*sin(pi*(.12+.80*t))**.7,(t-.5)*7,1.35*(1-cos(a_))) for t in[j/8*e for j in range(9)]]
        for p,q in zip(Q,Q[1:]):
            d=Vector(q)-Vector(p); m_=(Vector(p)+Vector(q))/2; o=box(wl if a%24 else wd,(.045,d.length,.24),(0,0,0)); o.data.transform(Matrix.Translation(m_)@d.to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Rotation(-a_+pi/2 if 0 else -(pi/2-abs(a_))*(1 if a_<0 else -1),4,'Y'))
    cyl(wd,.08,(0,-.4,.1),(.9,-.2,3.2),7,.06,0); done('boat_wreck')
