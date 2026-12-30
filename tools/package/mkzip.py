import os,zipfile,sys
W='/home/user/world'; O='/home/user/src'; R='kawakib-1.2.2/'
os.makedirs(O,exist_ok=True)
CODE=('.json','.gd','.uid','.gdshader','.txt','.md')
P1={'people','creatures','animals'}
stored={'.jpg','.png','.webp','.ogg','.mp3','.woff2'}
z={k:zipfile.ZipFile(f'{O}/kawakib-1.2.2-{k}.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) for k in (sys.argv[1:] or ['code','models-1','models-2'])}
n={k:0 for k in z}
def add(k,p,name):
    if k not in z: return
    e=os.path.splitext(p)[1]
    z[k].write(p,R+name,zipfile.ZIP_STORED if e in stored else zipfile.ZIP_DEFLATED); n[k]+=1
for d,ds,fs in os.walk(W):
    r=os.path.relpath(d,W); ds.sort()
    if r=='.': ds[:]=[x for x in ds if x not in('.git','.godot','build')]
    ds[:]=[x for x in ds if x not in('original','__pycache__')]
    for f in sorted(fs):
        p=os.path.join(d,f); q=f if r=='.' else r+'/'+f
        if os.path.islink(p): continue
        k='code'
        if r.startswith('model_library/') and not f.endswith(CODE) and not r.startswith('model_library/shared'): k='models-1' if r.split('/')[1] in P1 else 'models-2'
        add(k,p,q)
T='/home/user/tools'
for f in sorted(os.listdir(T)):
    if os.path.isfile(T+'/'+f): add('code',T+'/'+f,'library_tools/pipeline/'+f)
if 'code' in z: z['code'].writestr(R+'library_tools/pipeline/.gdignore','')
for k in z: z[k].close(); print(k,n[k],round(os.path.getsize(f'{O}/kawakib-1.2.2-{k}.zip')/1048576,1),'MB')
