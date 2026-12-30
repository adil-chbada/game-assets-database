# Turns a person into a zombie: everything is painted by place on the body (in metres), then written into the texture.
from mlib import *
from scipy.ndimage import map_coordinates, gaussian_filter
def noise(P,scale,seed):
    g=np.random.default_rng(seed).random((32,32,32)); q=(P*scale)%32; return map_coordinates(g,q.reshape(-1,3).T,order=1,mode='grid-wrap').reshape(P.shape[:-1])
def fbm(P,scale,seed,o=4): return sum(noise(P,scale*2**i,seed+i)/2**i for i in range(o))/sum(1/2**i for i in range(o))
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def places(m, w, h, mats=(0,)):
    """for every pixel of the texture, where it is on the body at rest"""
    P=np.zeros((h,w,3),'f4'); N=np.zeros((h,w,3),'f4'); ok=np.zeros((h,w),bool); me=m.data; me.calc_loop_triangles(); uv=me.uv_layers[0].data
    for t in me.loop_triangles:
        if t.material_index not in mats: continue
        U=np.array([[uv[l].uv[0]*w-.5,(1-uv[l].uv[1])*h-.5] for l in t.loops]); V=np.array([me.vertices[v].co for v in t.vertices]); X=np.array([me.vertices[v].normal for v in t.vertices])
        x0,y0=np.floor(U.min(0)-1).astype(int); x1,y1=np.ceil(U.max(0)+1).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,w-1),min(y1,h-1)
        if x1<x0 or y1<y0: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(U[1,1]-U[2,1])*(U[0,0]-U[2,0])+(U[2,0]-U[1,0])*(U[0,1]-U[2,1])
        if abs(d)<1e-9: continue
        a=((U[1,1]-U[2,1])*(gx-U[2,0])+(U[2,0]-U[1,0])*(gy-U[2,1]))/d; b=((U[2,1]-U[0,1])*(gx-U[2,0])+(U[0,0]-U[2,0])*(gy-U[2,1]))/d; c=1-a-b; e=1.2/max(1,np.sqrt(abs(d)))
        i=(a>-e)&(b>-e)&(c>-e); B=np.stack([a,b,c],-1)[i]; P[gy[i],gx[i]]=B@V; N[gy[i],gx[i]]=B@X; ok[gy[i],gx[i]]=True
    return P,N,ok
def paint(m, a, colour, orm, seed, gore=1.0, tone=(.70,.72,.63), mats=(0,), back=0.0, scalp=0.0, wear=None, low=0.0):
    """colour: PIL sheet; returns the painted sheet and a matching roughness"""
    im=np.asarray(colour.convert('RGB')).astype('f4')/255; h,w=im.shape[:2]; P,N,ok=places(m,w,h,mats); rng=np.random.default_rng(seed)
    B={b.name:a.matrix_world@b.head_local for b in a.data.bones}; at=lambda n:np.array(B[n])
    mx,mn=im.max(-1),im.min(-1); c=np.maximum(mx-mn,1e-6); r_,g_,b_=im[...,0],im[...,1],im[...,2]; hh=np.where(mx==r_,((g_-b_)/c)%6,np.where(mx==g_,(b_-r_)/c+2,(r_-g_)/c+4))/6; hsv=np.stack([hh,(mx-mn)/np.maximum(mx,1e-6),mx],-1); H=hsv[...,0]; S=hsv[...,1]; V=hsv[...,2]
    skin=st(.14,.24,S)*(1-st(.62,.78,S))*((H<.125)|(H>.96))*st(.22,.40,V); skin=gaussian_filter(skin.astype('f4'),1.2)
    neck=at('Neck'); hands=[at('LeftHand'),at('RightHand')]; bare=np.zeros((h,w),bool)
    bare|=P[...,2]>neck[2]-.02
    for q,s in zip(hands,(1,-1)): bare|=(P[...,0]*s>q[0]*s-.02)
    lum=(im@np.array([.3,.59,.11],'f4'))[...,None]
    # clothes: worn, dusty, dirty from the ground up
    n1=fbm(P,9,seed); n2=fbm(P,30,seed+9); up=P[...,2]/max(.1,P[...,2].max())
    cl=im*(.62)+lum*.26
    if wear: # another colour for what is worn above the belt (or down to `low` metres), folds and seams stay
        zone=ok&(P[...,2]<neck[2]+.05)&(P[...,2]>(low or at('Hips')[2]-.02)); arm=np.abs(P[...,0])>abs(at('LeftUpperArm')[0])+.02; zone&=~((gaussian_filter(skin,3)>.22)&(bare|arm)); a_=gaussian_filter(zone.astype('f4'),1.0)[...,None]; md=max(.04,float(np.median(lum[zone]))); sh=np.clip(lum/md,.35,1.55); cl=cl*(1-a_)+np.array(wear,'f4')*sh*a_
    dirt=st(.52,.70,n1*.6+n2*.4+.20*(1-st(0,.45,up)))[...,None]; cl=cl*(1-dirt*.62)+np.array([.20,.165,.12],'f4')*dirt*.62
    # skin: the blood has left it; dark patches and thin veins
    pale=lum**1.12*np.array(tone,'f4')*1.02; pat=st(.50,.68,fbm(P,14,seed+20))[...,None]; pale=pale*(1-pat*.42*np.array([.62,.86,.72],'f4'))
    vein=1-st(.0,.045,np.abs(fbm(P,22,seed+31,2)-.5)); pale=pale*(1-(vein*.30)[...,None]*np.array([1,.72,.62],'f4'))
    k=(skin if gore>=0 else skin)[...,None]; hold=np.where(bare,1.0,.0)[...,None]; k=np.clip(k*np.maximum(hold,.75),0,1)
    out=cl*(1-k)+pale*k
    # eyes: sunken, dark around, milky inside
    if 'LeftEye' in B:
        for e in('LeftEye','RightEye'):
            q=at(e); d=np.linalg.norm((P-q)*np.array([.85,.8,1.15]),axis=-1); r=(1-st(.016,.040,d))[...,None]*.80; out=out*(1-r)+out*np.array([.30,.22,.24],'f4')*r
        gn={g.name:g.index for g in m.vertex_groups}; ids={gn[x] for x in('LeftEye','RightEye') if x in gn}; ev={v.index for v in m.data.vertices if any(g.group in ids and g.weight>.6 for g in v.groups)}
        mask=Image.new('L',(w,h)); from PIL import ImageDraw; dr=ImageDraw.Draw(mask); uv=m.data.uv_layers[0].data
        for p in m.data.polygons:
            if all(v in ev for v in p.vertices): dr.polygon([(uv[l].uv[0]*w,(1-uv[l].uv[1])*h) for l in p.loop_indices],fill=255)
        em=(np.asarray(mask).astype('f4')/255)[...,None]; milk=np.array([.80,.79,.62],'f4')*(.78+.22*lum); keep=st(.55,.15,lum); out=out*(1-em)+(milk*(1-keep*.55)+np.array([.16,.13,.10],'f4')*keep*.55)*em
    # blood: mouth, chin, chest, hands and a few wounds
    J=at('Jaw') if 'Jaw' in B else at('Head'); face=at('LeftEye')*.5+at('RightEye')*.5 if 'LeftEye' in B else at('Head')+np.array([0,-.09,.09]); mouth=np.array([face[0],face[1]-.012,face[2]-.068])
    d=np.linalg.norm((P-mouth)*np.array([.80,.7,1.0]),axis=-1); bl=1-st(.018,.052,d+.030*(n2-.5))
    run=(1-st(.014,.050,np.abs(P[...,0]-mouth[0]+.02*(n1-.5))))*st(mouth[2]-.42,mouth[2]-.02,P[...,2])*(P[...,2]<mouth[2])*(N[...,1]<-.1)*st(.42,.56,noise(P*np.array([3.2,1,.25]),18,seed+3)); bl=np.maximum(bl,run)
    chest=np.array([rng.uniform(-.10,.10),0,neck[2]-rng.uniform(.18,.34)]); d=np.linalg.norm((P-chest)[...,[0,2]]*np.array([1,.72]),axis=-1); bl=np.maximum(bl,(1-st(.05,.17,d+.16*(n1-.5)+.05*(n2-.5)))*(N[...,1]<.1)*.95)
    for q,s in zip(hands,(1,-1)):
        d=(q[0]*s-P[...,0]*s); bl=np.maximum(bl,(1-st(-.10,.09,d+.22*(n1-.5)))*st(.40,.58,n2*.5+n1*.5)*gore)
    for i in range(4):
        v=m.data.vertices[int(rng.integers(len(m.data.vertices)))].co; d=np.linalg.norm(P-np.array(v),axis=-1); r=rng.uniform(.035,.09); bl=np.maximum(bl,(1-st(r*.25,r,d+.07*(n2-.5)))*.95)
    if back>0: # a bite where the neck meets the shoulder, and what ran down the back: this is what a camera from above sees
        sd=1 if rng.random()<.5 else -1; q=np.array([.085*sd,.03,neck[2]-.02]); d=np.linalg.norm((P-q)*np.array([1,1,.9]),axis=-1); bl=np.maximum(bl,(1-st(.045,.135,d+.10*(n1-.5)+.06*(n2-.5)))*back)
        rn=(1-st(.03,.13,np.abs(P[...,0]-q[0]*.6+.10*(n1-.5))))*st(neck[2]-.52,neck[2]-.05,P[...,2])*(P[...,2]<neck[2]+.02)*(N[...,1]>.05)*st(.40,.56,noise(P*np.array([2.6,1,.3]),16,seed+5)); bl=np.maximum(bl,rn*back)
    if scalp>0: # a wound on the crown
        top=np.array([.02,.02,P[...,2][ok].max()-.012]); d=np.linalg.norm(P-top,axis=-1); bl=np.maximum(bl,(1-st(.03,.085,d+.06*(n2-.5)))*scalp)
    bl=np.clip(bl*gore,0,1)*np.where(ok,1,0)
    if 'LeftEye' in B: bl=bl*(1-em[...,0])
    old=st(.35,.75,fbm(P,40,seed+50,2))[...,None]; red=np.array([.30,.018,.014],'f4')*(1-old)+np.array([.13,.022,.014],'f4')*old; b=bl[...,None]*.93; out=out*(1-b)+red*(.55+.75*lum)*b
    # paint runs a little past the edges of each island
    from scipy.ndimage import distance_transform_edt as edt
    dd,ix=edt(~ok,return_indices=True); near=(dd<6)&~ok; out[near]=out[ix[0][near],ix[1][near]]
    o=np.asarray(orm).astype('f4')/255; oh,ow=o.shape[:2]; f=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype('uint8')).resize((ow,oh))).astype('f4')/255
    wet=f(bl)*(1-f(old[...,0])*.6); dry=f(dirt[...,0]); o=o.copy(); o[...,1]=np.clip(o[...,1]*(1-wet*.55)+dry*.15,.24,1)
    return Image.fromarray((np.clip(out,0,1)*255).astype('uint8')),(o*255).astype('uint8')
