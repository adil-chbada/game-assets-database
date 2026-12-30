# usage: building.py <id> : puts wall pieces of a Poly Haven kit together into one building; the pictures stay in model_library/materials, shared by all
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json,random
ID=sys.argv[1]; B=json.load(open('/home/user/tools/buildings.json'))[ID]; KIT=B['kit']; OUT=f'/home/user/out/{ID}/'; os.makedirs(OUT,exist_ok=True); rnd=random.Random(B.get('seed',1))
SRC={'apart':'modular_urban_apartments_facade','factory':'modular_factory_facade','fort':'modular_fort_01'}[KIT]
reset(); bpy.ops.import_scene.gltf(filepath=f'/home/user/dl/ph/{SRC}/1k/{SRC}_1k.gltf')
K={o.name:o for o in bpy.data.objects if o.type=='MESH' and 'Icosphere' not in o.name}
for o in K.values(): o.parent=None
bpy.context.view_layer.update()
def lo(o): c=[o.matrix_world@Vector(x) for x in o.bound_box]; return Vector([min(q[i] for q in c) for i in range(3)])
parts=[]; slim=set()
CAP=B.get('cap',{'wall':220,'window':420,'door':460,'crown':170,'cornice':40,'dado':60})
def light(n):
    '''each piece is made light once, then copied: a whole building made light at once falls apart'''
    slim.add(n); o=K[n]; c=CAP.get(n.split('_')[0].rstrip('0123456789'),120); had=tris(o)
    if KIT=='fort' or had<=c: return had
    ref=o.copy(); ref.data=o.data.copy(); bpy.context.scene.collection.objects.link(ref); only(o)
    d=o.modifiers.new('p','DECIMATE'); d.decimate_type='DISSOLVE'; d.angle_limit=math.radians(3); d.delimit={'MATERIAL','UV'}; bpy.ops.object.modifier_apply(modifier='p')
    if tris(o)>c: d=o.modifiers.new('d','DECIMATE'); d.ratio=c/tris(o); bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.shade_smooth(); q=o.modifiers.new('n','DATA_TRANSFER'); q.object=ref; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='POLYINTERP_LNORPROJ'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(ref); me=o.data
    ln=[Vector(c.vector) for c in me.corner_normals]
    for f in me.polygons:
        for l in f.loop_indices:
            if ln[l].dot(f.normal)<.75: ln[l]=f.normal.copy()
    me.normals_split_custom_set(ln); return had
hadall=[0]; weight={}
def put(n,origin,at,turn=0):
    """the piece n, whose own block starts at origin, moved to at and turned round the corner point"""
    if n not in K: return False
    if n not in slim: weight[n]=light(n)
    hadall[0]+=weight[n]
    o=K[n].copy(); o.data=K[n].data.copy(); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation(at)@Matrix.Rotation(math.radians(turn),4,'Z')@Matrix.Translation(-Vector(origin))@K[n].matrix_world; parts.append(o); return True
def cell(kind,at,turn,ground):
    """one square of wall, 3 x 3 m, with what belongs in it"""
    w='wall_'+kind if kind!='plain' else 'wall_standard_standard_01'; b=lo(K[w]); b=Vector((round(b.x),round(b.y/2)*2,round(b.z))); put(w,b,at,turn)
    if kind!='plain': put(kind,b,at,turn)
    if ground:
        d='dado_'+kind if 'dado_'+kind in K else 'dado_standard_standard_01'; c=lo(K[d]); c=Vector((round(c.x),round(c.y/2)*2,-1.0)); put(d,c,at,turn)
if KIT!='fort':
    W,D,F=B['wide'],B['deep'],B['floors']; cw=3.0; X,Y=W*cw,D*cw
    sides=[((0,0),0,W,'front'),((X,0),90,D,'right'),((X,Y),180,W,'back'),((0,Y),270,D,'left')]
    for (x0,y0),turn,n,side in sides:
        dx,dy=math.cos(math.radians(turn)),math.sin(math.radians(turn)); i=0
        while i<n:
            step=1
            for f in range(F):
                row=B[side][min(f,len(B[side])-1)] if side in B else ['plain']; k=row[i%len(row)]; big=2 if 'garage_centered' in k or 'garage_door' in k else 3 if 'garage_double' in k else 1
                if f==0: step=max(step,big)
                elif i%1: pass
                cell(k,Vector((x0+dx*cw*i,y0+dy*cw*i,f*cw)),turn,f==0)
                if big>1:
                    for j in range(1,big):
                        for g in range(1,F): row2=B[side][min(g,len(B[side])-1)]; cell(row2[(i+j)%len(row2)],Vector((x0+dx*cw*(i+j),y0+dy*cw*(i+j),g*cw)),turn,False)
                if f==F-1 or (f+1) in B.get('lines',[]):
                    for t in range(big if f==0 else 1): 
                        cn='cornice_standard_standard_01' if KIT=='apart' else 'cornice02_standard_standard_01'; c=lo(K[cn]); put(cn,Vector((round(c.x),0,c.z)),Vector((x0+dx*cw*(i+t),y0+dy*cw*(i+t),(f+1)*cw-.2)),turn)
            i+=step
        for j in range(n):
            c=lo(K['crown_standard_standard_01']); put('crown_standard_standard_01',Vector((round(c.x),0,c.z)),Vector((x0+dx*cw*j,y0+dy*cw*j,F*cw)),turn)
        # the corner on the left of this side
        px=-20 if KIT=='apart' else -29
        for q,z,zz in [('wall_pier_corner_01',0,[f*cw for f in range(F)]),('dado_pier_corner_01',-1,[0]),('cornice_pier_corner_01' if KIT=='apart' else 'cornice02_pier_corner_01',None,[F*cw-.2]),('crown_pier_corner_01',None,[F*cw])]:
            if q in K:
                for h in zz: put(q,Vector((px,0,lo(K[q]).z if z is None else z)),Vector((x0,y0,h)),turn)
    me=bpy.data.meshes.new('roof'); t=F*cw+.12; me.from_pydata([(0,0,t),(X,0,t),(X,Y,t),(0,Y,t)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[0,0,X,0,X,Y,0,Y]); me.materials.append(bpy.data.materials.new('mat:concrete')); r=bpy.data.objects.new('roof',me); bpy.context.scene.collection.objects.link(r); parts.append(r)
    for p in parts: p.matrix_world=Matrix.Translation((-X/2,-Y/2,0))@p.matrix_world
else:
    o=K[SRC+'_'+B['piece']]; c=[o.matrix_world@Vector(x) for x in o.bound_box]; put(o.name,((min(q.x for q in c)+max(q.x for q in c))/2,(min(q.y for q in c)+max(q.y for q in c))/2,0),Vector((0,0,0)),B.get('turn',0))
for o in list(K.values()): bpy.data.objects.remove(o)
for p in parts:
    for u in list(p.data.uv_layers)[1:]: p.data.uv_layers.remove(u)
    if p.data.uv_layers: p.data.uv_layers[0].name='UVMap'
only(*parts); bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=ID; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
RE={'apart':{'plaster':B.get('paint','kit_apart_plaster'),'trim_01':'kit_apart_trim1','trim_02':'kit_apart_trim2','objects':'kit_apart_objects','glass':'glass_dark'},'factory':{'brick':'kit_factory_brick','brick_doors':'kit_factory_doors','doors':'kit_factory_doors','garage':'kit_factory_garage','trim_01':'kit_factory_trim','windows':'kit_factory_windows','windows_glass':'glass_dark'},'fort':{'wall_1':'kit_fort_wall','trim_1':'kit_fort_trim','plaster_1':'kit_fort_plaster'}}[KIT]
new=[]; ix=[]; me=o.data; old=list(me.materials)
for m in me.materials:
    n=m.name.split('.')[0] if not m.name.startswith('mat:') else m.name; n=n[4:] if n.startswith('mat:') else RE[n.replace(SRC+'_','')]
    if n not in new: new.append(n)
    ix.append(new.index(n))
pi=[ix[p.material_index] for p in me.polygons]; me.materials.clear()
for q in old:
    if q.name in bpy.data.materials: bpy.data.materials.remove(q)
for n in new: q=bpy.data.materials.new('mat:'+n); q.use_nodes=True; q.use_backface_culling=True; me.materials.append(q)
for p,i in zip(me.polygons,pi): p.material_index=i
had=hadall[0]
for x in list(me.color_attributes): me.color_attributes.remove(x)
z=[v.co for v in me.vertices]; size=[round(max(c[i] for c in z)-min(c[i] for c in z),2) for i in range(3)]
st={'v1':{'tris':tris(o),'verts':len(me.vertices),'bones':0,'surfaces':len(new),'bytes':export(OUT+'v1.glb',[o],anim=False)},'had':had,'size':size,'height':size[2],'clips':{},'materials':new}
json.dump(st,open(OUT+'stats.json','w'),indent=1); print('DONE',ID,st)
