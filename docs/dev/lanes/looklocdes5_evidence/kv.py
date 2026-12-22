import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
f=T+'s_byte_keyvalue'
for p in('(?<=te=)(?i:t)e(\\w)\\1"','(?<=te=)on(\\w)\\1,','(?<=key=)[;#]up','(?<=item=)[;#]up(\\w)\\1"'): print(p,{a:(round(cost(a,'byte',p,f)[0],3),st(comp(a,'byte',p))['mc'],st(comp(a,'byte',p))['row'],st(comp(a,'byte',p))['eng']) for a in('P','PK','SK','OLD')})
s=open(D+'span5cost.py').read(); i=s.index("L=['(?<=key"); exec(s[i:s.index('G=[')])
S0=random.Random(3).sample(movers('P','SN','byte',P),60)
for c in('byte','ub'):
    S0=random.Random(3).sample(movers('P','SN',c,P),60)
    for n in('a_english','a_csource','a_apache','d_synthlog','json','s_byte_keyvalue'):
        q=[(p,cost('OLD',c,p,T+n)[0],cost('SK',c,p,T+n)[0],cost('P',c,p,T+n)[0],comp('SK',c,p)) for p in S0]
        print(c,n,'rev4 proto over P x%.3f'%gm([rat(x[1],x[3]) for x in q]),'rev5 x%.3f'%gm([rat(x[2],x[3]) for x in q]),'patterns where C differs',sum(comp('OLD',c,x[0])[1]!=x[4][1] for x in q),'VM without scan among them',sum(st(x[4])['eng']=='vm' and st(x[4])['scan']=='' for x in q if comp('OLD',c,x[0])[1]!=x[4][1]))
