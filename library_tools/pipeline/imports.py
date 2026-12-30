# settings Godot must use when it reads each file for the first time
import os,glob
W='/home/user/world/'
for g in glob.glob(W+'model_library/**/*.glb',recursive=True):
    f=g+'.import'
    if os.path.exists(f): continue
    v0='/original/' in g
    open(f,'w').write('[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[deps]\n\nsource_file="res://%s"\n\n[params]\n\nmeshes/generate_lods=%s\nmeshes/create_shadow_meshes=%s\nmeshes/ensure_tangents=true\nanimation/import=true\nanimation/fps=30\ngltf/embedded_image_handling=1\n'%(os.path.relpath(g,W),'false' if v0 else 'true','false' if v0 else 'true'))

# the list's small pictures: small files, no graphics-card format
import glob as _g, re as _r
for _f in _g.glob('/home/user/world/ui/thumbs/*.import'):
    _s = open(_f).read()
    _t = _r.sub(r'compress/mode=\d', 'compress/mode=1', _s)
    _t = _r.sub(r'detect_3d/compress_to=\d', 'detect_3d/compress_to=0', _t)
    if _t != _s: open(_f, 'w').write(_t)
