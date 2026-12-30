#!/usr/bin/env python3
"""squeeze.py <in.apk> <out.apk> : the same package with its pictures squeezed too. Align and sign it again afterwards."""
import sys,zipfile
a=zipfile.ZipFile(sys.argv[1]); b=zipfile.ZipFile(sys.argv[2],'w')
for i in a.infolist():
    if i.filename.startswith('META-INF/') and i.filename.rsplit('.',1)[-1] in('SF','RSA','MF'): continue
    n=zipfile.ZipInfo(i.filename,i.date_time); n.external_attr=i.external_attr
    n.compress_type=zipfile.ZIP_DEFLATED if i.filename.endswith(('.ctex','.res')) and i.file_size>2000 else i.compress_type
    b.writestr(n,a.read(i),compresslevel=9)
b.close()
