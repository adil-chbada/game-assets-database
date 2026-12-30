cd /home/user/tools; mkdir -p /tmp/lg
p(){ V0LITE=1 /home/user/bv/bin/python rb_people.py $2 $1 $3 > /tmp/lg/$1.txt 2>&1; }; export -f p
cat ${1:-batch3_people.txt} | xargs -d '\n' -P 4 -I{} bash -c 'p {}'
