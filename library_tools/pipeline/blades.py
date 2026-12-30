# grass made here, from nothing: blades as real shapes, no transparency, so thousands stay cheap
import sys; sys.path.insert(0,'/home/user/tools')
from mlib import *
import json
def make(ID,n,h,w,spread,cols,seg,lean,seed):
    OUT=f'/home/user/out/{ID}/'; TMP=OUT+'tex/'; os.makedirs(TMP,exist_ok=True); rng=np.random.default_rng(seed); reset()
    G=np.zeros((64,32,3),'f')
    for i,(lo,mid,hi) in enumerate(cols):
        t=np.linspace(1,0,64)[:,None]; c=np.where(t<.5,np.array(lo)+(np.array(mid)-lo)*(t/.5),np.array(mid)+(np.array(hi)-mid)*((t-.5)/.5)); G[:,i*32//len(cols):(i+1)*32//len(cols)]=c[:,None]
    Image.fromarray(np.clip(G,0,255).astype('uint8')).save(TMP+'blade_c.png')
    V=[];F=[];U=[];N=[];W=[]
    for b in range(n):
        a=b*2.399+rng.normal(0,.3); r=spread*math.sqrt((b+.3)/n); p=np.array([math.cos(a)*r,math.sin(a)*r,0]); f=a+rng.normal(0,.9); d=np.array([math.cos(f),math.sin(f),0]); s=np.array([-d[1],d[0],0]); H=h*rng.uniform(.55,1)*(1.05-.35*r/spread); L=H*lean*rng.uniform(.4,1.2); ww=w*rng.uniform(.75,1.15); u=(rng.integers(len(cols))+.5)/len(cols); base=len(V)
        for k in range(seg+1):
            t=k/seg; c=p+d*L*t*t+np.array([0,0,H*(t-.12*t*t)]); wd=ww*(1-t)**.65*.5 if k<seg else 0
            nn=np.array([0,0,1.0])+d*.25
            for sg in ((-1,1) if k<seg else (0,)):
                V.append(c+s*wd*sg); U.append((u,.02+.96*t)); N.append(nn/np.linalg.norm(nn)); W.append((t**1.6*.8,.35+.65*t))
        for k in range(seg-1): i=base+2*k; F+= [(i,i+1,i+3),(i,i+3,i+2)]
        i=base+2*(seg-1); F.append((i,i+1,i+2))
    me=bpy.data.meshes.new(ID); me.from_pydata([list(map(float,v)) for v in V],[],F); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array([U[i] for f in F for i in f],'f').ravel()); me.uv_layers.new(name='Wind').data.foreach_set('uv',np.array([W[i] for f in F for i in f],'f').ravel()); me.normals_split_custom_set([list(map(float,N[i])) for f in F for i in f])
    o=bpy.data.objects.new(ID,me); bpy.context.scene.collection.objects.link(o); me.materials.append(material(ID+'_leaves0',TMP+'blade_c.png',rough=.9,double=True))
    st={'v1':{'tris':tris(o),'verts':len(V),'bones':0,'surfaces':1,'bytes':export(OUT+'v1.glb',[o],anim=False)},'clips':{},'height':h}; json.dump(st,open(OUT+'stats.json','w'),indent=1,default=float); print(ID,st)
make('grass_blades',14,.34,.016,.26,[([96,108,52],[138,156,76],[190,200,118]),([84,104,48],[122,150,68],[170,192,104]),([110,108,60],[164,156,92],[214,202,140])],2,.55,4)
make('toon_blades',9,.34,.052,.2,[([84,160,50],[112,186,62],[168,222,88]),([78,152,48],[104,178,58],[150,212,80])],2,.45,9)
make('anime_blades',10,.32,.034,.2,[([70,158,110],[116,196,124],[196,232,150]),([64,148,110],[104,186,122],[172,222,142])],2,.5,21)
make('old_blades',11,.36,.03,.22,[([120,104,48],[176,152,74],[224,204,124]),([134,108,46],[196,160,78],[236,212,138])],2,.6,33)
make('glow_blades',7,.4,.03,.2,[([20,34,70],[34,96,130],[120,240,220]),([26,28,74],[60,70,160],[160,170,255])],2,.4,44)
