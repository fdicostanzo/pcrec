import sys,glob,collections,difflib,re;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/caprep');import sweep as W
src=open(W.S+'/rd3.py').read();exec(src[:src.index('def one(r)')])
B=glob.glob(W.S+'/borrow.*')[0]
def one(r):
    s=W.cc(W.run(W.R+'/build/pcrec',r['k'],[])[0]);q=W.cc(step(W.run(B+'/build/pcrec',r['k'],[])[0]))
    if s==q:return 'same',r['k'],[]
    d=[l for l in difflib.unified_diff(s.split('\n'),q.split('\n'),lineterm='',n=0) if l[:1] in '+-' and l[:3] not in('+++','---')]
    ok=all(re.match(r'[+-]\t(cmp|j|set|cmov)',l) for l in d)
    return ('compare/branch only' if ok else 'other'),r['k'],d
X=[r for r in A if r['r1'] and r['w']=='D' and r['eng']=='dfa'][::9]
with ThreadPoolExecutor(6) as P:R=list(P.map(one,X))
print(len(R),collections.Counter(q[0] for q in R))
for t in('compare/branch only','other'):
    Y=[q for q in R if q[0]==t];print(t,'diff lines',sorted(collections.Counter(len(q[2]) for q in Y).items())[:12])
    for q in Y[:3]:print(q[1],q[2][:10])
