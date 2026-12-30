# how light the hair of an anime person is, so that another colour comes out as chosen
import sys,json,io,struct,os; from PIL import Image; import numpy as np
for i in sys.argv[1:]:
    O=f'/home/user/out/{i}/'; m=np.asarray(Image.open(O+'hairmask.png').convert('L'))
    if os.path.exists(O+'tex/color.png'): c=Image.open(O+'tex/color.png')
    else:
        b=open(O+'v1.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); bn=b[28+n:]; c=max((Image.open(io.BytesIO(bn[J['bufferViews'][q['bufferView']]['byteOffset']:][:J['bufferViews'][q['bufferView']]['byteLength']])) for q in J['images']),key=lambda q:q.size[0])
    c=np.asarray(c.convert('RGB').resize(m.shape[::-1]))/255.; l=((c[m>128]**2.2)@[.3,.59,.11]).mean(); json.dump({'hair':1,'level':round(float(l),4),'strips':False},open(O+'hair.json','w')); print(i,round(float(l),3))
