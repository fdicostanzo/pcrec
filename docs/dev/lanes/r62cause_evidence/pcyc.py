"""r62cause: cycles a unit by placement mod 64, launches split by misses (few: under 0.002 a unit). pcyc.py RESULT.tsv TEXT..
Prints per arm and placement: n launches, median cycles [q10 q90], median misses."""
import sys,collections,statistics as st
d=collections.defaultdict(list)
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t')
    if f[3] in sys.argv[2:]:d[f[3],f[2],int(f[0])%64,float(f[12])>=0.002].append((float(f[9]),float(f[12])))
for k in sorted(d):
    c=sorted(x[0] for x in d[k]);n=len(c)
    print(f'{k[0]:9}{k[1]:3} at {k[2]:2} mod 64  {"MISSING" if k[3] else "few    "} n {n:3}  cycles {st.median(c):.2f} [{c[n//10]:.2f} {c[-1-n//10]:.2f}]  misses {st.median(x[1] for x in d[k]):.4f}')
