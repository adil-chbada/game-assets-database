# anime people in other clothes, hair, eyes and skin: only the picture inside the file is repainted, the moves and the face shapes stay
import json,struct,io,os,shutil
import numpy as np
from PIL import Image
def hsv(a): mx=a.max(-1); mn=a.min(-1); return mx,mx-mn
def tint(a,rgb,gain=1.,floor=0.,flat=0.): # the folds stay, the colour is new
    l=(a*np.array([.3,.59,.11])).sum(-1,keepdims=True); m=max(1e-3,float(np.percentile(l,90))); return np.clip((np.clip(l/m,0,1.15)**gain*(1-floor)+floor)*np.array(rgb),0,1)
K=dict(
 anime_boy_dark=('anime_boy',dict(hoodie=(.17,.16,.19),hair=(.90,.92,.98),pants=(.32,.33,.38),eye=(1.,.25,.22),band=(.80,.10,.14))),
 anime_boy_green=('anime_boy',dict(hoodie=(.10,.50,.38),hair=(.45,.25,.13),pants=(.80,.72,.56),eye=(.55,.80,.35),skin=(.80,.62,.50),band=(.93,.90,.82))),
 anime_man_dark=('anime_man_vest',dict(vest=(.48,.09,.13),shirt=(.20,.20,.24),tie=(.90,.76,.35),hair=(.10,.10,.13),pants=(.16,.16,.19),eye=(.95,.70,.25))),
 anime_girl_blue=('anime_girl_uniform',None))
def boxes(b):
    f=lambda *q:tuple(int(v*2048/750) for v in q)
    return dict(hoodie=f(0,0,375,375),hair=[f(188,375,375,750)],pants=f(375,375,562,562),skin=[f(375,0,750,375),f(0,375,188,750)],eye=f(565,390,750,468),lines=f(375,562,560,750)) if b=='anime_boy' else dict(top=f(0,0,375,375),tie=f(187,375,375,562),hair=[f(0,375,187,750),f(375,375,750,562)],pants=f(468,562,562,656),skin=[f(375,0,750,375),f(187,562,281,750)],eye=f(290,575,466,655),lines=f(281,656,562,750))
def paint(b,c,im):
    a=np.asarray(im).astype(np.float32)/255; o=a.copy(); B=boxes(b); al=a[...,3]
    def put(k,box,fn): x0,y0,x1,y1=box; o[y0:y1,x0:x1,:3]=fn(a[y0:y1,x0:x1,:3])
    if 'hoodie' in c:
        def g(q): # the cuffs and the foot of the hoodie in the second colour
            r=tint(q,c['hoodie'],.9,.12); return r
        put('hoodie',B['hoodie'],g); s=2048/750
        for bx in((0,147,113,183),(262,147,375,183),(37,340,338,375)): put('band',tuple(int(v*s) for v in bx),lambda q:tint(q,c['band'],.8,.1))
    if 'vest' in c:
        def g(q): mx,ch=hsv(q); l=q.mean(-1); y=np.linspace(0,375,q.shape[0])[:,None]; x=np.linspace(0,375,q.shape[1])[None]; sh=(y<137)|((abs(x-187)<27)&(y<182)); sh=sh[...,None]; return np.where(sh,tint(q,c['shirt'],.9,.12),tint(q,c['vest'],.8,.18))
        put('vest',B['top'],g); put('tie',B['tie'],lambda q:tint(q,c['tie'],1.1,.05))
    for bx in B['hair']: put('hair',bx,lambda q:tint(q,c['hair'],.55 if max(c['hair'])<.5 else .28,.10))
    put('pants',B['pants'],lambda q:tint(q,c['pants'],.7,.10))
    if 'skin' in c:
        k=np.array(c['skin'])/np.array([.96,.85,.75])
        for bx in B['skin']: put('skin',bx,lambda q:np.where((q.max(-1,keepdims=True)>.35),q*k,q))
    def eye(q): mx,ch=hsv(q); w=np.clip((ch-.12)/.2,0,1)[...,None]; return q*(1-w)+w*(mx[...,None]*np.array(c['eye'])*1.15).clip(0,1)
    put('eye',B['eye'],eye); return Image.fromarray((np.clip(o,0,1)*255).round().astype('uint8'))
def swap(src,dst,fn):
    b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); bn=b[20+n+8:]; parts=[]; pos=0; big=max(range(len(J['images'])),key=lambda i:Image.open(io.BytesIO(bn[J['bufferViews'][J['images'][i]['bufferView']].get('byteOffset',0):][:J['bufferViews'][J['images'][i]['bufferView']]['byteLength']])).size[0]); iv=J['images'][big]['bufferView']
    for i,v in enumerate(J['bufferViews']):
        d=bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if i==iv: im=Image.open(io.BytesIO(d)); fmt=im.format; m=im.mode; q=io.BytesIO(); r=fn(im.convert('RGBA')); (r if m=='RGBA' else r.convert('RGB')).save(q,fmt,**({'quality':92} if fmt=='JPEG' else {})); d=q.getvalue()
        v['byteOffset']=pos; v['byteLength']=len(d); d+=b'\0'*(-len(d)%4); parts.append(d); pos+=len(d)
    J['buffers'][0]['byteLength']=pos; j=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode(); j+=b' '*(-len(j)%4); bn=b''.join(parts)
    open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bn); return r
for i,(b,c) in K.items():
    if not c: continue
    O=f'/home/user/out/{i}/'; os.makedirs(O,exist_ok=True); r=swap(f'/home/user/out/{b}/v1.glb',O+'v1.glb',lambda im:paint(b,c,im)); st=json.load(open(f'/home/user/out/{b}/stats.json')); st['v1']['bytes']=os.path.getsize(O+'v1.glb'); json.dump(st,open(O+'stats.json','w'),indent=1); print('DONE',i,r.size)
