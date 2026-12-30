import zipfile,os
O='/home/user/src/'; L='/home/user/srcl/'; R='kawakib-1.2.2/'; out=O+'kawakib-1.2.2-source.zip'
n=0
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.write('START1.md',R+'START_HERE.md')
    for k in('code','models-1','models-2'):
        a=zipfile.ZipFile(O+f'kawakib-1.2.2-{k}.zip')
        for i in a.infolist():
            if i.filename==R+'START_HERE.md': continue
            p=L+i.filename[len(R)+14:] if i.filename.startswith(R+'model_library/') else ''
            j=zipfile.ZipInfo(i.filename,i.date_time); j.external_attr=i.external_attr
            j.compress_type=zipfile.ZIP_STORED if i.filename.endswith(('.jpg','.webp','.woff2')) else zipfile.ZIP_DEFLATED
            z.writestr(j,open(p,'rb').read() if p and os.path.isfile(p) else a.read(i),compresslevel=9); n+=1
print(n,os.path.getsize(out)/1048576)
