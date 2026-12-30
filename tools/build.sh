#!/bin/bash
# Builds everything into build/: tools/build.sh <version>
set -e
cd "$(dirname "$0")/.."; V=${1:-0.1.0}; IN=""
sed -i "s/^config\/version=.*/config\/version=\"$V\"/" project.godot
EX=$(for p in model_library/*/*/original; do id=$(basename $(dirname $p)); [[ " $IN " == *" $id "* ]] || printf ', %s/*' "$p"; done)
python3 - "$EX" <<'P'
import sys,re
s=open('export_presets.cfg').read().split('[preset.1]')
s[0]=re.sub(r'exclude_filter=".*"','exclude_filter="tools/*, docs/*, build/*%s"'%sys.argv[1],s[0]); open('export_presets.cfg','w').write('[preset.1]'.join(s))
P
rm -rf build/linux build/deb; mkdir -p build/linux build/web build/out; touch build/.gdignore
[ -n "$NODEB" ] || godot --headless --path . --export-release Linux 2>&1 | grep -iE "^error" || true
[ -n "$NODEB" ] || mkdir -p build/linux/model_library; [ -n "$NODEB" ] || (cd model_library; tar cf - --exclude=original .) | tar xf - -C build/linux/model_library
# every untouched original, in a file of its own that the program finds beside itself
[ -n "$NODEB" ] || godot --headless --path . -s tools/pack_originals.gd -- "$PWD/build/linux/originals.pck" | grep packed
if [ -z "$NOWEB" ]; then rm -rf build/web; mkdir -p build/web
godot --headless --path . --export-release Web 2>&1 | grep -iE "^error" || true
godot --headless --path . -s tools/pack_planets.gd -- "$PWD/build/web" 24 | grep "\[" ; ls -la build/web; fi
[ -n "$NODEB" ] && exit 0
# Windows runs the same data file, so its build is the other program beside it
T=~/.local/share/godot/export_templates/4.8.stable/windows_release_x86_64.exe
if [ -f $T ]; then rm -rf build/win; mkdir -p build/win/Kawakib; cp $T build/win/Kawakib/Kawakib.exe; cp build/linux/kawakib.pck build/win/Kawakib/Kawakib.pck; cp build/linux/originals.pck build/win/Kawakib/; cp -r build/linux/model_library build/win/Kawakib/
python3 -c "import shutil;shutil.make_archive('build/out/kawakib_${V}_windows','zip','build/win')"; rm -rf build/win; fi
D=build/deb; mkdir -p $D/DEBIAN $D/opt/kawakib $D/usr/bin $D/usr/share/applications $D/usr/share/icons/hicolor/scalable/apps
cp -r build/linux/* $D/opt/kawakib/; ln -s /opt/kawakib/kawakib.x86_64 $D/usr/bin/kawakib; cp ui/icon.svg $D/usr/share/icons/hicolor/scalable/apps/kawakib.svg
cat > $D/usr/share/applications/kawakib.desktop <<'K'
[Desktop Entry]
Type=Application
Name=Kawakib
Comment=A world of tested 3D models
Exec=/opt/kawakib/kawakib.x86_64
Icon=kawakib
Categories=Game;Development;
K
cat > $D/DEBIAN/control <<K
Package: kawakib
Version: $V
Section: games
Priority: optional
Architecture: amd64
Depends: libc6, libx11-6, libgl1
Maintainer: Kawakib <noreply@example.com>
Installed-Size: $(du -sk $D/opt | cut -f1)
Description: A world of tested 3D models, one planet per style
K
fakeroot dpkg-deb -Zxz -z9 --threads-max=4 -b $D build/out/kawakib_${V}_amd64.deb >/dev/null 2>&1 || fakeroot dpkg-deb -Zxz -z9 -b $D build/out/kawakib_${V}_amd64.deb
rm -rf build/deb; ls -la build/out
