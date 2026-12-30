cd /home/user/tools
z(){ DEAD="$4" /home/user/bv/bin/python rb_people.py $2 $1 $3 > /tmp/lg/$1.txt 2>&1; }; export -f z
printf '%s\0' "z zombie_qamis Adults/Male_Adult_15 m '{\"seed\":11,\"back\":1,\"scalp\":0.8,\"wear\":[0.40,0.32,0.21],\"low\":0.12}'" "z zombie_seller Professions/Wood_Male_01 m '{\"seed\":12,\"back\":1,\"wear\":[0.23,0.27,0.16]}'" "z zombie_runner Adults/Male_Adult_09 m '{\"seed\":17,\"back\":0.8,\"wear\":[0.46,0.055,0.045]}'" "z zombie_woman Adults/Female_Adult_08 f '{\"seed\":6,\"back\":0.9,\"wear\":[0.28,0.21,0.38]}'" | xargs -0 -P 4 -I{} bash -c '{}'
