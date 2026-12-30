# lists of what to fetch for every kit; run with -I
import re,collections
K=open('/tmp/l_kenney.txt').read().split('\n'); Q=open('/tmp/l_quat.txt').read().split('\n')
out={'k':set(),'q':set()}
for l in open('/home/user/tools/kits.txt'):
    if l[0]=='#' or not l.strip(): continue
    id,r,d,pat,*_=l.split('|'); L=[p for p in (K if r=='k' else Q) if p.startswith(d)]
    m=[p for p in L if re.search(pat+'$',p,re.I)]
    dirs={p.rsplit('/',1)[0] for p in m}
    extra=[p for p in L if re.search('licen',p,re.I) or p.lower().endswith('preview.png')]
    tex=[p for p in L if p.lower().endswith(('.png','.jpg','.jpeg','.bin')) and any(p.startswith(x+'/') for x in dirs)]
    if r=='q': tex+=[p for p in L if re.search('/textures?/',p,re.I) and p.lower().endswith(('.png','.jpg'))]
    print(id,len(m),'files',len(tex),'pictures',[e.rsplit('/',1)[1] for e in extra][:4])
    out[r]|=set(m)|set(tex)|set(extra)
for r in out: open(f'/tmp/get_{r}.txt','w').write('\n'.join(sorted(out[r]))+'\n'); print(r,len(out[r]))
