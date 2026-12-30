import sys
from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
ims=[]
for f in fs:
    try: im=Image.open(f); im.seek(0); im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(120,120,125,255)); bg.alpha_composite(im); im=bg.convert('RGB'); im.thumbnail((w,w)); ims.append((f.split('/')[-1][:26],im))
    except Exception as e: print(f,e)
h=max(i.size[1] for _,i in ims)+14
S=Image.new('RGB',(cols*w,((len(ims)+cols-1)//cols)*h),(30,30,30)); d=ImageDraw.Draw(S)
for k,(n,i) in enumerate(ims):
    x,y=(k%cols)*w,(k//cols)*h; S.paste(i,(x,y)); d.text((x+2,y+h-13),n,fill=(255,255,255))
S.save(out,quality=85); print(S.size)
