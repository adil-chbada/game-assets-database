#!/usr/bin/env python3
"""project.py <world> <new folder> : the world without its model files, ready for the phone export."""
import os,sys,shutil,re
src,dst=sys.argv[1:3]
top={'.git','build','docs','tools','library_tools','man_hoodie','t_bald','.godot','.agents','.vercel','play','addons'}
bad={'glb','gltf','bin','obj','tscn','scn','res','meshlib','tres','jpg','png','webp','hdr','exr'}
for d,ds,fs in os.walk(src):
    r=os.path.relpath(d,src)
    if r=='.': ds[:]=[x for x in ds if x not in top]
    ds[:]=[x for x in ds if x not in ('original','history')]
    big=r.startswith(('model_library','planets'))
    for f in fs:
        e=f[:-7] if f.endswith('.import') else f
        if f=='web_shell.html' or f=='export_presets.cfg' or big and e.rsplit('.',1)[-1] in bad: continue
        os.makedirs(os.path.join(dst,r),exist_ok=True); shutil.copy2(os.path.join(d,f),os.path.join(dst,r,f))
me=os.path.dirname(os.path.abspath(__file__)); a=dst+'/addons/phone'; os.makedirs(a,exist_ok=True)
for f in('plugin.cfg','plugin.gd'): shutil.copy(me+'/'+f,a)
open(dst+'/export_presets.cfg','w').write(open(me+'/export_presets.cfg').read().replace('@TEMPLATE@',os.environ.get('KW_ANDROID_TEMPLATE','')))
for f in os.listdir(me):
    if f.startswith('icon'): shutil.copy(me+'/'+f,dst)
p=dst+'/project.godot'; s=open(p).read()
s=s.replace('textures/vram_compression/import_etc2_astc=false','textures/vram_compression/import_etc2_astc=true')
s+='\n[editor_plugins]\n\nenabled=PackedStringArray("res://addons/phone/plugin.cfg")\n'
open(p,'w').write(s)
