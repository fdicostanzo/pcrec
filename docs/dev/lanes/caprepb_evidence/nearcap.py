"""caprepb (R-2): how many corpus patterns have an attempt in the last 1 % under an emitted-size cap: those whose text changes when both caps are 1 % lower.
nearcap.py NEW_DIR LOW_DIR  (LOW_DIR: the same sources with -DPCREC_MAX_VM_EMIT_CODE_BYTES=495000 -DPCREC_MAX_EMIT_BYTES=990000)"""
import sys,re,os
from concurrent.futures import ThreadPoolExecutor
A,L=sys.argv[1:];sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)));import sweep as W
lim=lambda t:t and re.sub(r'limit \d+','limit N',re.sub(r'(MAX_EMIT_BYTES|max_emit_bytes = |MAX_VM_EMIT_CODE_BYTES) ?\d+',r'\1',t))
def one(k):return [(w,k,(a is None,b is None)) for w,o,e in W.FORMS for a,b in [(lim(W.run(A+'/'+e,k,o)),lim(W.run(L+'/'+e,k,o)))] if a!=b]
P=W.population()
with ThreadPoolExecutor(8) as X:R=[x for r in X.map(one,P) for x in r]
print('patterns',len(P),'compiles that change',len(R),'patterns that change',len({r[1] for r in R}))
for r in R:print(r[0],r[1][0] or '-',r[1][1][:90],'refused new/low',r[2])
