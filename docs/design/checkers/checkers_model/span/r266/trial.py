"""trial.py -- the census RULE's trial. Population W = every worked line WITH ANSWERS (rows2.json); a program = distinct (text, definitions). Label rows are machine-tagged
(every & operand is a test on a label / group question / count / capture); all others adjudicated BY HAND below, by the refusal list of span_row.md.
R resolves; LAB label or capture; W the `&` result must be widened by case under an explicit (?i) (core/holes/resolve): in NO list of span_row.md; U no host node (`$0` prefix test in a loop)."""
import json,random,sys
from collections import Counter
rows=[r for r in json.load(open(sys.argv[1])) if r['kind']=='answers']
H={('core',l):v for v,ls in {'R':[233,2050,2052,2120,2154,2173,2258,2339,2810,2811,2812,2965,2967,2975,2983],'W':[2567,2568,2570,2808,2809,2813,2814],'U':[2069],
 'LAB':[713,772,1227,1296,1297,1313,1478,1500,1501,1703,1842,1874,1882,1958,1959,2070,2100,2310,3249,3250,3255,3256,3257,3258,3259,3277,3281,3284,3286,3287,3289]}.items() for l in ls}
H.update({('library',427):'W',('library',428):'W',('library',605):'LAB',('library',687):'R',('library',688):'R',('library',1135):'LAB'})
seen={}
for r in rows:
    v='LAB' if r['tag']=='C' else H[(r['file'],r['line'])]
    k=(r['file'],r['prog'],tuple(map(tuple,r['defs'])))
    seen.setdefault(k,(v,r['line'],r['tag']))
for f in ('core','library'):
    c=Counter(v[0] for k,v in seen.items() if k[0]==f); print(f,'lines',sum(r['file']==f for r in rows),'distinct',sum(c.values()),dict(c))
allk=sorted(seen,key=lambda k:(k[0],seen[k][1]))
random.seed(266); s=sorted(random.sample(allk,40),key=lambda k:(k[0],seen[k][1]))
print('seed-266 sample of 40:',dict(Counter(seen[k][0] for k in s)))
for k in s: print('  ',k[0],seen[k][1],seen[k][0],k[1])
print('ALL label-free:')
for k in allk:
    if seen[k][0]!='LAB': print('  ',k[0],seen[k][1],seen[k][0],k[1],' ;; '.join('%s := %s'%d for d in k[2]))
