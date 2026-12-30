# the blossom was a dark pink: lighter, as in a drawing. Painted inside the file.
import json,struct,io; from PIL import Image; import numpy as np, shutil, os
for i in('sakura','sakura_small'):
    P=f'/home/user/out/{i}/'; K=P+'v1_dark.glb'
    if not os.path.exists(K): shutil.copyfile(P+'v1.glb',K)
    b=open(K,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); bn=b[28+n:]; parts=[];pos=0; iv={x['bufferView'] for x in J['images']}
    for q,v in enumerate(J['bufferViews']):
        d=bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if q in iv:
            im=Image.open(io.BytesIO(d))
            if im.mode=='RGBA' or (im.mode=='P' and 'transparency' in im.info):
                a=np.asarray(im.convert('RGBA')).astype(np.float32)/255; l=a[...,:3].mean(-1,keepdims=True); m=np.percentile(l[a[...,3]>.5],90); t=np.clip(l/m,0,1.1); c=np.clip(np.array([.93,.56,.72])*(1-t)+np.array([1.,.80,.88])*t,0,1); o=io.BytesIO(); Image.fromarray((np.concatenate([c,a[...,3:]],-1)*255).round().astype('uint8')).save(o,'PNG'); d=o.getvalue(); print(i,im.size)
        v['byteOffset']=pos; v['byteLength']=len(d); d+=b'\0'*(-len(d)%4); parts.append(d); pos+=len(d)
    J['buffers'][0]['byteLength']=pos; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); bn=b''.join(parts)
    open(P+'v1.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bn)
