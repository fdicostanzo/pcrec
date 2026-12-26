"""findwhy: the distinct searches behind census.tsv: patterns whose K and D search functions are the same C text are one entry.
 python3 pop.py census.tsv CENDIR > pop.tsv     columns: the census line of the first pattern, then how many patterns share it, corpus / bench"""
import re,sys,hashlib
def body(t):
    t=re.sub(r'/\*.*?\*/','',t,flags=re.S);i=t.index('#include <string.h>');j=t.index('int rx_search(',i)
    b=t[i:j];return re.sub(r'#define RX_\S+ .*','',b)
L=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])];h=L[0];g={}
for r in L[1:]:
    k=hashlib.sha1((body(open(f'{sys.argv[2]}/{r[0]}.k.c').read())+body(open(f'{sys.argv[2]}/{r[0]}.d.c').read())).encode()).hexdigest()[:12]
    g.setdefault(k,[r,0,0]);g[k][1 if r[1]=='corpus' else 2]+=1
print('\t'.join(h+['n_corpus','n_bench']))
for r,a,b in g.values():print('\t'.join(r+[str(a),str(b)]))
