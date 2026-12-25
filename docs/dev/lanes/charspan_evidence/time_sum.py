"""time.tsv -> cycles: each form over today, per text; and one choice at a time from utf8+code+span"""
import sys,collections,statistics as st
R=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t');R[f[0],f[1],f[2]][f[3].replace('_search','').removesuffix('_s')]=float(f[6])
F=['utf8_code_span','utf8_code_flat','utf8_row_span','utf8_row_flat','cp_code_span','trial_code_span','trial_row_flat','trial','vm','today']
for base in('today','utf8_code_span'):
    print('cycles over',base)
    for s in sorted({(k[0],k[2]) for k in R})+[None]:
        o='%-22s'%(' '.join(s) if s else'ALL')
        for f in F:
            q=[v[f]/v[base] for k,v in R.items() if (s is None or(k[0],k[2])==s) and k[1]!='e' and k[2]!='onerun' and f in v]
            o+=' %s %-5s'%(f[:15],'%.2f'%st.median(q) if q else'-')
        print(o)
