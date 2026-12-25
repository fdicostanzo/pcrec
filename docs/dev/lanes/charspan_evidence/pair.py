"""counts.tsv -> one choice at a time: each cell's instructions with ONE thing changed from utf8/code/span, median over the cells, by script width; and, by timing file, the same in cycles"""
import sys,collections,statistics as st
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t');R[f[0],f[1]][f[2].replace('_search','').removesuffix('_s')]=float(f[5])
G={'1-byte (english, german)':('english','german'),'2-byte (russian, greek, accent)':('russian','greek','accent'),'3-byte (thai, japanese)':('thai','japanese'),'mixed':('mixed',),'all':None}
X=sys.argv[2] if len(sys.argv)>2 else'abcdfg'
print('%-34s'%'change, from utf8+code+span'+''.join('%-34s'%g for g in G))
b='utf8_code_span'
for nm,f in(('test: code point','cp_code_span'),("test: the trial's",'trial_code_span'),('state: table row','utf8_row_span'),('no span loop','utf8_code_flat'),('row, no span loop','utf8_row_flat'),("trial's test, row, no span loop",'trial_row_flat'),('the trial itself','trial'),('today','today')):
    o='%-34s'%nm
    for g,ts in G.items():
        q=[v[f]/v[b] for (k,t),v in R.items() if k in X and t not in('nolett','onerun') and(ts is None or t in ts) and f in v and v[f]<200 and v['today']<200 and not(k=='f' and f=='trial')]
        o+='%-34s'%('%.2f (%.2f..%.2f) n=%d'%(st.median(q),min(q),max(q),len(q)) if q else'-')
    print(o)
