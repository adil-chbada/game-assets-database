import os,sys,json,struct,zlib,io,shutil
from multiprocessing import Pool
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S='/home/user/world/model_library'; D='/home/user/srcl'
def rnd(a,bits):
    u=a.view(np.uint32); drop=23-bits; h=np.uint32(1<<(drop-1)); m=np.uint32(0xffffffff^((1<<drop)-1))
    e=(u>>23)&255; r=((u+h)&m); u[:]=np.where((e<254)&(e>0),r,u)
def NM(r): return any(x in r.lower() for x in('_n.','normal','_nor','_orm','rough','metal'))
def pic(b,e,nm):
    if len(b)<60000: return b
    im=Image.open(io.BytesIO(b)); k=TOP/max(im.size)
    t=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS) if k<1 else im
    f=io.BytesIO()
    if e=='.jpg': t.convert('RGB' if im.mode!='L' else 'L').save(f,'JPEG',quality=85 if nm else 80,optimize=True,subsampling=0 if nm else 2)
    else:
        if not nm and t.mode in('RGB','RGBA'): t=t.quantize(256,method=Image.Quantize.FASTOCTREE if t.mode=='RGBA' else Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG)
        t.save(f,'PNG',optimize=True)
    return f.getvalue() if f.tell()<len(b)*0.92 else b
def glb(b):
    n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); o=20+n
    if o+8>len(b): return b
    bl=struct.unpack_from('<I',b,o)[0]; buf=bytearray(b[o+8:o+8+bl]); keep=set(); bits={}
    for s in j.get('skins',[]): keep.add(s.get('inverseBindMatrices'))
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            for k,a in list(p['attributes'].items())+[(k,a) for t in p.get('targets',[]) for k,a in t.items()]:
                bits[a]=max(bits.get(a,0),16 if k=='POSITION' else 14 if k.startswith('TEXCOORD') else 11)
    for an in j.get('animations',[]):
        path={c['sampler']:c['target'].get('path') for c in an['channels']}
        for i,s in enumerate(an['samplers']):
            keep.add(s['input']); bits[s['output']]=max(bits.get(s['output'],0),13)
    C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    arr=np.frombuffer(buf,dtype=np.uint8)
    done=set()
    for a,bt in bits.items():
        if a in keep or a in done: continue
        x=j['accessors'][a]
        if x['componentType']!=5126 or 'bufferView' not in x or 'sparse' in x: continue
        v=j['bufferViews'][x['bufferView']]; c=C[x['type']]; st=v.get('byteStride',c*4)
        at=v.get('byteOffset',0)+x.get('byteOffset',0)
        w=np.ndarray((x['count'],c),dtype='<f4',buffer=buf,offset=at,strides=(st,4)); t=np.ascontiguousarray(w).copy().reshape(-1); rnd(t,bt); w[:]=t.reshape(w.shape); done.add(a)
    ims={m['bufferView']:m for m in j.get('images',[]) if 'bufferView' in m}
    if ims:
        out=bytearray()
        for i,v in enumerate(j['bufferViews']):
            d=bytes(buf[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
            if i in ims: d=pic(d,'.png' if ims[i].get('mimeType')=='image/png' else '.jpg',NM(ims[i].get('name','')) or i in nmviews(j))
            while len(out)%16: out.append(0)
            v['byteOffset']=len(out); v['byteLength']=len(d); out+=d
        while len(out)%4: out.append(0)
        j['buffers'][0]['byteLength']=len(out); t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode(); t+=b' '*(-len(t)%4)
        return b'glTF'+struct.pack('<II',2,28+len(t)+len(out))+struct.pack('<I',len(t))+b'JSON'+t+struct.pack('<I',len(out))+b'BIN\0'+bytes(out)
    return b[:o+8]+bytes(buf)+b[o+8+bl:]
def nmviews(j):
    s=set()
    for m in j.get('materials',[]):
        for t in(m.get('normalTexture'),m.get('occlusionTexture'),m.get('pbrMetallicRoughness',{}).get('metallicRoughnessTexture')):
            if t: s.add(j['images'][j['textures'][t['index']]['source']].get('bufferView'))
    return s
def one(r):
    p=S+'/'+r; q=D+'/'+r; os.makedirs(os.path.dirname(q),exist_ok=True); e=os.path.splitext(r)[1]; b=open(p,'rb').read(); s=len(b); o=b
    try:
        if e=='.glb': o=glb(b)
        elif e in('.jpg','.png') and s>60000:
            o=pic(b,e,NM(r))
    except Exception as x: print('BAD',r,x)
    open(q,'wb').write(o)
    return e,s,len(o),len(zlib.compress(o,6)) if e=='.glb' else len(o)
TOP=int(sys.argv[1])
if __name__=='__main__':
    l=[]
    for d,ds,fs in os.walk(S):
        ds[:]=[x for x in ds if x!='original']
        l+=[os.path.relpath(os.path.join(d,f),S) for f in fs if f.endswith(('.glb','.jpg','.png'))]
    c={}
    with Pool(4) as P:
        for e,a,b,z in P.imap_unordered(one,l,16):
            x=c.setdefault(e,[0,0,0]); x[0]+=a;x[1]+=b;x[2]+=z
    print({k:[y>>20 for y in v] for k,v in c.items()})
