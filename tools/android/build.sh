#!/bin/bash
# build.sh <content folder from pack_android.gd> <out.apk> <test folder> : the phone package, and a desktop copy that behaves like it.
# Needs: android_release.apk of the same Godot version (its path in KW_ANDROID_TEMPLATE, or the templates installed in Godot), apksigner and zipalign from the system,
# and the GODOT_ANDROID_KEYSTORE_RELEASE_* settings for the signing key.
set -e; unset JAVA_TOOL_OPTIONS; me=$(dirname $(readlink -f $0)); w=$(mktemp -d /tmp/kwphone.XXXX)
python3 -I $me/project.py $me/../.. $w/p; cd $w/p; export KW_CONTENT=$1
godot --headless --import > $w/i.txt 2>&1
[ -n "$ONLY_TEST" ] || godot --headless --export-release Android $2 > $w/a.txt 2>&1 & godot --headless --export-release PhoneTest $3/k.x86_64 > $w/t.txt 2>&1 & wait
grep -hiE "error|unable" $w/*.txt | sort | uniq -c | head || true
