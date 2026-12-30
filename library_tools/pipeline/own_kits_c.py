# things to wear, for a head 15.6 cm wide and 20 deep; the middle of the skull is 0,0,0, its top is z .105, the face looks to -Y. usage: own_kits_c.py
import sys; sys.argv=['x','wear']
exec(open('/home/user/tools/own_kits.py').read().split('# ------------------------------------------------ board games')[0])
def done(n):
    only(*PARTS)
    if len(PARTS)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=n; o.data.transform(Matrix.Translation((0,0,UP.get(n,0)))); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=OUT+n+'.glb',use_selection=True,export_yup=True,export_animations=False,export_texcoords=False); made.append((n,tris(o))); bpy.data.objects.remove(o); PARTS.clear()
UP=dict(head_cap=.029,head_cap_red=.029,head_beanie=.026,head_turban=.022,head_turban_veil=.0,head_hat_straw=.028,head_hat_cowboy=.012,head_hat_top=.014,head_hat_witch=.018,head_helm_army=.014,head_helm_nose=.010,head_crown=.006)
def oval(o,sx=1.0,sy=1.25,fn=None): # heads are deeper than wide
    for v in o.data.vertices:
        v.co.x*=sx; v.co.y*=sy
        if fn: v.co=Vector(fn(*v.co))
    return o
def shell(m,P,n=28,t=.004,fn=None,smooth=50,sy=1.22): # a dome open below, with an inside
    Q=[(max(0,r-t),z-(t if r<.02 else 0)) for r,z in reversed(P)]; bm=bmesh.new(); R=[]
    for r,z in P+Q: R.append([bm.verts.new((r*cos(2*pi*i/n),r*sin(2*pi*i/n),z)) for i in range(n)] if r>1e-5 else [bm.verts.new((0,0,z))])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            q=[a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]]; u=[]; [u.append(x) for x in q if x not in u]
            if len(u)>2:
                try: bm.faces.new(u)
                except ValueError: pass
    o=obj(bm,m,smooth=smooth); return oval(o,1,sy,fn)
steel=mat('steel',(.42,.43,.45),1,.32); dsteel=mat('steel_dark',(.10,.105,.115),1,.42); gold=mat('gold',(.83,.56,.17),1,.28); brass=mat('brass',(.55,.38,.14),1,.4)
lea=mat('leather',(.17,.075,.03),0,.7); dlea=mat('leather_dark',(.05,.03,.02),0,.7); red=mat('red',(.42,.03,.025),0,.8); black=mat('black',(.018,.018,.02),0,.5); white=mat('white',(.72,.70,.66),0,.8); olive=mat('olive',(.12,.14,.06),0,.85); yel=mat('yellow',(.80,.48,.03),0,.35); straw=mat('straw',(.62,.46,.20),0,.95); blue=mat('blue',(.04,.10,.30),0,.8); green=mat('green',(.05,.22,.08),0,.8); violet=mat('violet',(.10,.04,.18),0,.9); lens=mat('lens',(.01,.012,.016),.0,.08); orange=mat('orange',(.75,.22,.02),0,.5); wool=mat('wool',(.30,.10,.09),0,1.0)
dome=lambda r,h,z0,k=7:[(r*cos(a),z0+h*sin(a)) for a in[pi/2*i/k for i in range(k+1)]]
# knight: a closed helmet with a slit
def kn(x,y,z): 
    if y<0: y*=1.0+.16*max(0,1-abs(x)/.09)*(1 if z<.05 else .4)
    return x,y,z
shell(steel,[(.088,-.155),(.094,-.10),(.096,-.03),(.097,.03),(.088,.075),(.060,.112),(.025,.130),(0,.134)],fn=kn); [box(lens,(.050,.018,.011),(s*.035,-.1135,.012),(0,0,s*27)) for s in(1,-1)]; box(brass,(.012,.012,.20),(0,-.142,-.045),bev=.003)
for s in(1,-1):
    for i in range(2): box(lens,(.006,.016,.026),(s*(.028+.018*i),-[.124,.111,.094][i],-.075),(0,0,s*(16+9*i)))
    ball(brass,.012,(s*.098,0,.02),n=10)
ring(brass,.098,.005,(0,0,-.002)); oval(PARTS[-1],1,1.22); done('head_helm_knight')
# a helmet with a bar over the nose
shell(steel,[(.094,-.005),(.095,.03),(.084,.078),(.052,.122),(.012,.150),(0,.153)]); ring(brass,.095,.0065,(0,0,0)); oval(PARTS[-1],1,1.22); box(steel,(.020,.008,.085),(0,-.119,-.035),(8,0,0),bev=.003); [cyl(brass,.004,(cos(a)*.095,sin(a)*.115,.0),(0,0,.15),5) for a in[]]; ball(brass,.012,(0,0,.155),n=10); done('head_helm_nose')
# old Greek helmet with a crest
def gr(x,y,z): return (x,y*(1.10 if y<0 else 1),z)
shell(brass,[(.086,-.12),(.090,-.06),(.095,0),(.094,.05),(.075,.097),(.040,.120),(0,.127)],fn=gr); [box(lens,(.040,.018,.020),(s*.038,-.115,.006),(0,0,s*22)) for s in(1,-1)]; box(lens,(.022,.012,.10),(0,-.120,-.07)); box(brass,(.012,.012,.06),(0,-.143,-.012),bev=.002)
for i in range(22): a=radians(-28+i*9.2); box(red,(.020,.020,.075),(0,-cos(a)*.128,.015+sin(a)*.135),(0,0,0)); o=PARTS[-1]; c=Vector((0,-cos(a)*.128,.015+sin(a)*.135)); o.data.transform(Matrix.Translation(c)@Matrix.Rotation(-(pi/2-a) if 0 else (a-pi/2)*-1*-1,4,'X')@Matrix.Translation(-c))
done('head_helm_crest')
# soldier
def ar(x,y,z): return (x*(1.06 if z<.03 and abs(x)>.06 else 1),y,z-(.022 if y>.03 and z<.02 else 0)-(.018 if abs(x)>.065 and z<.01 else 0))
shell(olive,[(.108,-.005),(.104,.02),(.098,.065),(.070,.108),(.030,.126),(0,.129)],fn=ar,t=.008); cyl(black,.004,(.092,-.01,-.02),(.045,-.075,-.128),5); cyl(black,.004,(-.092,-.01,-.02),(-.045,-.075,-.128),5); cyl(black,.005,(.045,-.075,-.128),(-.045,-.075,-.128),5); box(black,(.035,.012,.028),(0,-.121,.055),bev=.003); done('head_helm_army')
# building site
shell(yel,[(.100,.0),(.100,.03),(.090,.075),(.060,.108),(.025,.121),(0,.123)],t=.006); o=poly(yel,[(cos(a)*.106,-sin(a)*.106*1.22-(.034*max(0,sin(a)))) for a in[pi*i/14 for i in range(15)]]+[(-cos(a)*.09,-sin(a)*.09*1.22) for a in[pi*i/14 for i in range(15)]],.006,(0,0,-.004)); [box(yel,(.012,.21,.012),(x,0,.112-abs(x)*.55),bev=.004) for x in()]; ring(yel,.102,.005,(0,0,.0)); oval(PARTS[-1],1,1.22)
for x in(-.03,0,.03):
    pts=[(x,sin(a)*.122,.0+cos(a)*(.127-abs(x)*.12)) for a in[radians(-72+i*18) for i in range(9)]]; [cyl(yel,.0055,p,q,5) for p,q in zip(pts,pts[1:])]
done('head_hard_hat')
def cap(n,m,m2,peak=True):
    shell(m,[(.094,-.004),(.094,.03),(.086,.075),(.058,.106),(.024,.118),(0,.120)],t=.004); ball(m2,.008,(0,0,.121),n=8)
    if peak: o=poly(m2,[(cos(a)*.078,-sin(a)*.085) for a in[pi*i/12 for i in range(13)]],.004,(0,-.088,-.004),(10,0,0))
    done(n)
cap('head_cap',blue,blue); cap('head_cap_red',red,black)
shell(wool,[(.099,-.03),(.101,.0),(.094,.055),(.070,.105),(.030,.135),(0,.140)],t=.006); ring(wool,.099,.014,(0,0,-.012),k=8); oval(PARTS[-1],1,1.22); ball(white,.028,(0,0,.158),n=14); done('head_beanie')
lathe(red,[(0,.0),(.096,.0),(.092,.03),(.076,.135),(0,.138)],28); oval(PARTS[-1],1,1.2); cyl(black,.003,(0,0,.138),(.0,.055,.141),5); cyl(black,.003,(0,.055,.141),(.0,.098,.10),5); cyl(black,.007,(0,.098,.10),(0,.108,.03),7,.010); done('head_tarboosh')
# turban: bands wound round
lathe(white,dome(.088,.112,.0),24); oval(PARTS[-1],1,1.2)
for i,(R,r,z,tx,ty) in enumerate(((.094,.021,.004,10,0),(.097,.022,.022,-13,8),(.096,.022,.040,14,-9),(.091,.021,.056,-9,-10),(.080,.020,.075,12,8),(.060,.019,.092,-10,4),(.036,.018,.104,6,0))): ring(white,R,r,(0,0,z),(tx,ty,0),n=28,k=8); oval(PARTS[-1],1,1.16)
done('head_turban')
lathe(blue,dome(.088,.112,.0),24); oval(PARTS[-1],1,1.2)
for i,(R,r,z,tx,ty) in enumerate(((.094,.021,.004,10,0),(.097,.022,.022,-13,8),(.096,.022,.040,14,-9),(.091,.021,.056,-9,-10),(.080,.020,.075,12,8),(.060,.019,.092,-10,4),(.036,.018,.104,6,0))): ring(blue,R,r,(0,0,z),(tx,ty,0),n=28,k=8); oval(PARTS[-1],1,1.16)
[p.data.transform(Matrix.Translation((0,0,.020))) for p in PARTS]
shell(blue,[(.092,-.135),(.093,-.09),(.090,-.045),(.086,-.030)],t=.005,fn=lambda x,y,z:(x*1.03,y*(1.24 if y<0 else 1),z)); done('head_turban_veil')
def hat(n,m,m2,R,h,curl=0,top=.09,dent=0):
    P=[(0,.0),(.096,.0),(.094,.03),(top,h-.012),(top-.014,h),(0,h-dent)]; lathe(m,P,28); oval(PARTS[-1],1,1.2); ring(m2,.0965,.008,(0,0,.012),k=6); oval(PARTS[-1],1,1.2)
    bm=bmesh.new(); g=[(.090,.004),(.13,.0),(R*.8,-.004),(R,.0),(R,.004),(R*.8,.0),(.13,.004),(.090,.008)]; V=[[bm.verts.new((r*cos(2*pi*i/36),r*sin(2*pi*i/36)*1.12,z+(curl*max(0,abs(cos(2*pi*i/36))-.35)*(r/R)**3))) for r,z in g] for i in range(36)]
    for i in range(36):
        for j in range(7): bm.faces.new((V[i][j],V[(i+1)%36][j],V[(i+1)%36][j+1],V[i][j+1]))
    obj(bm,m,smooth=50); done(n)
hat('head_hat_straw',straw,red,.25,.10,-.02); hat('head_hat_cowboy',lea,dlea,.20,.125,.115,.078,.022); hat('head_hat_top',black,red,.15,.17,.02,.092)
lathe(violet,[(0,0),(.096,0),(.088,.05),(.060,.15),(.030,.24),(0,.31)],20); oval(PARTS[-1],1,1.2)
for v in PARTS[-1].data.vertices: v.co.y+=max(0,v.co.z-.12)**2*2.4; v.co.x+=max(0,v.co.z-.18)*.25
ring(gold,.095,.009,(0,0,.014)); oval(PARTS[-1],1,1.2); lathe(violet,[(.088,.004),(.22,-.006),(.22,.0),(.088,.012)],32); oval(PARTS[-1],1,1.1); done('head_hat_witch')
o=lathe(gold,[(.092,.03),(.096,.03),(.100,.075),(.096,.075)],40)
for i in range(8): a=2*pi*i/8; poly(gold,[(-.030,0),(.030,0),(0,.052)],.004,(cos(a)*.098,sin(a)*.098,.070),(90,0,degrees(a)+90) if 0 else (90,0,a*180/pi+90)); ball(red if i%2 else blue,.008,(cos(a)*.101,sin(a)*.101,.052),n=8); ball(gold,.007,(cos(a)*.098,sin(a)*.098,.124),n=8)
[oval(p,1,1.18) for p in PARTS]; done('head_crown')
# over the face
[ (ring(black,.024,.0032,(s*.033,-.112,-.012),(90,0,0),n=20,k=5),cyl(lens,.022,(s*.033,-.111,-.012),(s*.033,-.113,-.012),18)) for s in(1,-1)]; cyl(black,.003,(-.010,-.114,-.008),(.010,-.114,-.008),5); [cyl(black,.0028,(s*.056,-.110,-.008),(s*.081,-.005,-.004),5) for s in(1,-1)]; done('face_sunglasses')
gl=mat('glass_clear',(.75,.88,.95),0,.05); [ (ring(brass,.024,.0022,(s*.033,-.112,-.012),(90,0,0),n=20,k=5)) for s in(1,-1)]; cyl(brass,.002,(-.010,-.114,-.008),(.010,-.114,-.008),5); [cyl(brass,.002,(s*.056,-.110,-.008),(s*.081,-.005,-.004),5) for s in(1,-1)]; done('face_glasses')
def gm(x,y,z): return x,y,z
ball(black,1,(0,-.055,-.045),(.074,.072,.088),n=20); [ (ring(dsteel,.028,.006,(s*.036,-.112,-.010),(84,0,s*18),n=18,k=6),cyl(lens,.026,(s*.036,-.108,-.010),(s*.038,-.115,-.010),18)) for s in(1,-1)]; cyl(dsteel,.026,(0,-.11,-.075),(0,-.150,-.088),14,.024); cyl(olive,.040,(.052,-.10,-.080),(.088,-.135,-.095),16); ring(black,.090,.007,(0,.005,.02),(0,0,0)); oval(PARTS[-1],1,1.22); ring(black,.088,.006,(0,.0,-.035)); oval(PARTS[-1],1,1.22); done('face_gas_mask')
o=poly(black,[(-.024,.020),(.024,.020),(.026,-.005),(0,-.026),(-.026,-.005)],.005,(.033,-.106,-.012),(90,0,0)); ring(black,.0955,.0025,(0,0,.012),(0,6,0)); oval(PARTS[-1],1,1.18); done('face_eye_patch')
shell(red,[(.080,-.13),(.086,-.09),(.087,-.045),(.083,-.028)],t=.004,fn=lambda x,y,z:(x*1.03,y*(1.24 if y<0 else 1),z)); done('face_scarf')
P=[(sin(a)*.104,0,cos(a)*.128) for a in[radians(-88+i*16) for i in range(12)]]; [cyl(black,.007,p,q,6) for p,q in zip(P,P[1:])]; [ (cyl(black,.040,(s*.086,0,-.01),(s*.112,0,-.01),18),cyl(red,.026,(s*.112,0,-.01),(s*.115,0,-.01),16)) for s in(1,-1)]; done('head_headphones')
# on the back: 0,0,0 touches the spine between the shoulder blades, +Y is away from it
box(green,(.30,.15,.40),(0,.085,-.13),bev=.045); box(olive,(.22,.06,.18),(0,.175,-.21),bev=.022); box(green,(.29,.16,.09),(0,.09,.075),bev=.03); cyl(wool,.055,(-.17,.09,.155),(.17,.09,.155),14); [box(lea,(.022,.168,.012),(s*.08,.095,.05),bev=.003) for s in(1,-1)]; [box(brass,(.026,.008,.026),(s*.08,.182,.02),bev=.002) for s in(1,-1)]
for s in(1,-1):
    P=[(s*.10,.02,.06),(s*.115,-.03,.115),(s*.12,-.12,.12),(s*.125,-.20,.06),(s*.13,-.215,-.04),(s*.135,-.17,-.14),(s*.14,-.06,-.20),(s*.13,.03,-.23)]; [box(lea,(.035,(Vector(q)-Vector(p)).length*1.08,.010),(0,0,0)).data.transform(Matrix.Translation((Vector(p)+Vector(q))/2)@(Vector(q)-Vector(p)).to_track_quat('Y','Z').to_matrix().to_4x4()) for p,q in zip(P,P[1:])]
done('back_pack')
for s in(1,-1): lathe(yel,[(0,-.34),(.05,-.335),(.072,-.31),(.072,.04),(.05,.085),(.018,.10),(.018,.12),(0,.12)],18,(s*.078,.095,0)); cyl(dsteel,.02,(s*.078,.095,.11),(s*.078,.095,.15),10)
[box(black,(.32,.16,.028),(0,.07,z),bev=.006) for z in(-.22,-.02)]; box(black,(.24,.03,.36),(0,.015,-.13),bev=.01); cyl(black,.011,(.078,.095,.14),(-.078,.095,.14),8); done('back_air_tanks')
lathe(lea,[(0,-.30),(.045,-.30),(.058,.10),(.062,.10),(.062,.12),(.050,.12),(.045,.0),(0,.0)],14,(0,.07,0),rot=None); PARTS[-1].data.transform(Matrix.Translation((0,.07,-.05))@Matrix.Rotation(radians(28),4,'Y')@Matrix.Translation((0,-.07,.05)))
for i in range(7):
    a=2*pi*i/7; x,y=cos(a)*.028,sin(a)*.028+.07; q0=PARTS[:]; cyl(straw,.004,(x,y,-.1),(x*1.2,y,.22),5); [poly(red if i%2 else white,[(0,0),(.018,.015),(.018,.06),(0,.075)],.0015,(x*1.2,y,.145),(90,0,90*j)) for j in range(4)]
    for p in PARTS[len(q0):]: p.data.transform(Matrix.Translation((0,.07,-.05))@Matrix.Rotation(radians(28),4,'Y')@Matrix.Translation((0,-.07,.05)))
done('back_quiver')
def cape(n,m):
    bm=bmesh.new(); C=15;R_=14; V=[]
    for j in range(R_):
        t=j/(R_-1); w=.19+.17*t; row=[]
        for i in range(C): u=i/(C-1)*2-1; row.append(bm.verts.new((u*w,.015+.10*t+.028*cos(u*pi*3.5)*t+.02-(.10*(abs(u)**3))*(1-t),.13-1.12*t-(.03*u*u*(1-t)))))
        V.append(row)
    for j in range(R_-1):
        for i in range(C-1): bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
    o=obj(bm,m,smooth=80); only(o); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.006; bpy.ops.object.modifier_apply(modifier='s'); P=[(sin(a)*.125,-cos(a)*.10-.035,.135+.02*cos(a)) for a in[radians(-180+i*24) for i in range(16)]]; [cyl(m,.022,p,q,7) for p,q in zip(P,P[1:])]; ball(gold,.02,(0,-.15,.155),n=10); done(n)
cape('back_cape',red); cape('back_cape_black',black)
o=ball(white,1,(0,0,0),(.05,.05,.05),n=4) if 0 else None
for s in(1,-1): # wings, drawn feather by feather
    for r_,(cnt,ln,z0,th) in enumerate(((9,.62,.10,0),(8,.44,.12,.012),(6,.27,.14,.024))):
        for i in range(cnt):
            t=i/(cnt-1); a=radians(118-105*t); L=ln*(.62+.38*sin(pi*(.25+.6*t))); base=Vector((s*(.05+.34*(1-t)),.05+th+.004*i,z0+.20*(1-t)**1.2)); d=Vector((s*sin(a)*.75,0.02,-abs(cos(a))*.3-.55*t-.25)).normalized(); side=Vector((d.z,0,-d.x)).normalized(); bm=bmesh.new(); W=.034+.012*t; prof=[(0,.35),(.25,.9),(.6,1),(.88,.72),(1,0)]; Lf=[bm.verts.new(base+d*L*u+side*W*w) for u,w in prof]; Rg=[bm.verts.new(base+d*L*u-side*W*w) for u,w in prof[:-1]]; bm.faces.new(Lf+Rg[::-1]); oo=obj(bm,white); only(oo); md=oo.modifiers.new('s','SOLIDIFY'); md.thickness=.005; bpy.ops.object.modifier_apply(modifier='s')
done('back_wings')
for s in(1,-1): pass
for p in made: print(p)
json.dump({m.name:dict(color=list([x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'].default_value),metal=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs['Metallic'].default_value,rough=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0].inputs['Roughness'].default_value,base=None,orm=None,normal=None,emit=None,emit_tex=None,alpha='OPAQUE',two=True) for m in MATS.values()},open(OUT+'mats.json','w'))
