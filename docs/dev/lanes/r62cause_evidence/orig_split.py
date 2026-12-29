"""r62cause: the quiet 35-round loopmend run (loopmend/timing2/result.tsv), clang, `near`: launches split by misses at 0.002 a byte.
python3 -I orig_split.py RESULT.tsv PROGRAM-ID.."""
import sys,collections,statistics as st
d=collections.defaultdict(list)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t')
    if 'clang' in f[1] and f[5]=='near' and f[3] in sys.argv[2:]:d[f[3],f[4],float(f[14])>=.002].append((float(f[11]),float(f[14]),float(f[15])))
for k in sorted(d):print(k[0],f'{k[1]:2}','MISSING' if k[2] else 'few    ',f'launches {len(d[k]):2}  cycles {st.median(x[0] for x in d[k]):.2f}  misses {st.median(x[1] for x in d[k]):.4f}  ns {st.median(x[2] for x in d[k]):.4f}')
