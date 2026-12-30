# writes docs/GAMES.md: what every kind of game needs, and whether the library has it. A need is met when its test finds enough models.
import json,glob,re
W='/home/user/world/'; L={}
for f in glob.glob(W+'model_library/*/*/model.json'):
    d=json.load(open(f)); L[d['id']]=d
kits={i:json.load(open(W+f'model_library/kits/{i}/kit.json')) for i in L if L[i]['kind']=='kits'}
def kit(*k): return [i for i in k if i in L]
def piece(k,pat): return [k+'/'+p for p in (x if isinstance(x,str) else x.get('name') or x.get('id') for x in (kits[k]['pieces'] if k in kits else [])) if p and re.search(pat,p)]
def m(kind=None,style=None,group=None,pat=None,clip=None): return [i for i,d in L.items() if (not kind or d['kind']==kind) and (not style or d['style']==style) and (not group or d.get('group')==group) and (not pat or re.search(pat,i)) and (not clip or clip in d.get('clips',{}))]
N=None
G=[l for l in open('/home/user/tools/games.txt').read().split('\n')]
rows=[];cur=None
for l in G:
    if not l.strip() or l[0]=='%': continue
    if l[0]=='#': cur=(l[1:].strip(),[]); rows.append(cur); continue
    name,least,test=[x.strip() for x in l.split('|',2)]; got=eval(test) if test!='-' else []; cur[1].append((name,int(least),len(got),got))
out=['# شنو كاين فالمكتبة لكل نوع ديال الألعاب','','هاد اللائحة كتتحسب من المكتبة براسها، ماشي مكتوبة بليد: ✓ كاين، ◐ كاين شوية، ✗ ناقص.','']
al=sum(len(r) for _,r in rows); ok=sum(g>=n for _,r in rows for _,n,g,_ in r); part=sum(0<g<n for _,r in rows for _,n,g,_ in r)
out+=[f'**{len(rows)} نوع ديال الألعاب، {al} حاجة محتاجينها: {ok} كاينين، {part} كاين منهم شوية، {al-ok-part} ناقصين.**','','| نوع اللعبة | كاين | ناقص ولا قليل |','|---|---|---|']
for n,r in rows: out.append(f"| {n} | {'، '.join(a for a,b,c,_ in r if c>=b) or '-'} | {'، '.join(('◐ ' if c else '✗ ')+a for a,b,c,_ in r if c<b) or 'والو'} |")
out+=['','## بالتفصيل','']
for n,r in rows:
    out+=[f'### {n}','']
    for a,b,c,g in r: out.append(f"- {'✓' if c>=b else '◐' if c else '✗'} **{a}:** "+(f"{c}، بحال "+'، '.join(f'`{x}`' for x in g[:4]) if c else 'ما كاينش باقي'))
    out.append('')
open(W+'docs/GAMES.md','w').write('\n'.join(out)); print(ok,part,al-ok-part,'of',al); print('MISSING',[(n,a,c) for n,r in rows for a,b,c,_ in r if c<b])
