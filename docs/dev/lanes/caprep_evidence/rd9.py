import sys
src=open('/var/tmp/pcrec-pcrec/scratch/caprep/rd8.py').read();exec(src[:src.index('\ndef one(r)')])
N=lambda s:re.sub(r'\.L\w+','.L',s)
def one(r):
    a=W.run(W.R+'/build/pcrec',r['k'],[])[0];s=W.cc(a);b=W.run(B+'/build/pcrec',r['k'],[])[0]
    o=[]
    for t in (b,step(b)):
        q=W.cc(t);f,g=W.funcs(s),W.funcs(q)
        o.append(tuple(sorted(k for k in set(f)|set(g) if N(f.get(k,''))!=N(g.get(k,'')))))
    f,g=W.funcs(s),W.funcs(W.cc(step(b)))
    d={k:[l for l in difflib.unified_diff(N(f.get(k,'')).split('\n'),N(g.get(k,'')).split('\n'),lineterm='',n=0) if l[:1] in '+-' and l[:3] not in('+++','---')] for k in o[1]}
    return r['k'],o,d
X=[r for r in A if r['r1'] and r['w']=='D' and r['eng']=='dfa'][::9]
with ThreadPoolExecutor(6) as P:R=list(P.map(one,X))
for n,t in enumerate(('writer only','writer and step')):
    print(t,len(R),'changed after label names are ignored',sum(bool(q[1][n]) for q in R))
    print('  by function',collections.Counter(k for q in R for k in q[1][n]).most_common(8))
print('  sets',collections.Counter(q[1][1] for q in R).most_common(6))
for q in R:
    if q[0][1]==b'b|c':
        for k,v in q[2].items():print(q[0],k);print('\n'.join(v[:40]))
