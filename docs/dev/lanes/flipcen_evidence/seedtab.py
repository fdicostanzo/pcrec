# copied from the flipdes2 lane scratch (estate/seedgraph.py): parses an emitted machine's tables; evidence record, not a tool
import re,sys,glob,collections
MACH=['forward','anchored','reverse','retry','landmark','lmverify']
def arr(src,name):
    m=re.search(r'\b%s\[(\d+)\]\s*=\s*\{([^}]*)\}'%re.escape(name),src)
    return [int(x) for x in re.findall(r'-?\d+',m.group(2))] if m else None
def machine(src,M):
    cls=arr(src,'rx_%s_byte_class'%M); nxt=arr(src,'rx_%s_next_state'%M); acc=arr(src,'rx_%s_is_accepting'%M)
    if not(cls and nxt and acc): return None
    ncl=max(cls)+1
    premul = len(acc)==len(nxt)
    if not premul and len(acc)*ncl!=len(nxt):
        return ('bad',ncl,len(nxt),len(acc))
    n = len(nxt)//ncl
    def tgt(s,c):
        v=nxt[s*ncl+c]
        if premul:
            if v==65535: return None
            assert v%ncl==0,(M,v,ncl); return v//ncl
        return None if v<0 else v
    T=[[tgt(s,c) for c in range(ncl)] for s in range(n)]
    mi=re.search(r'rx_%s_state %s_state = (?:[^;]*: *)?(-?\d+);'%(M,M),src)
    s0raw=int(mi.group(1)) if mi else None
    s0=None if s0raw is None or s0raw<0 or s0raw==65535 else (s0raw//ncl if premul else s0raw)
    ms=re.search(r'rx_%s_is_stop\(rx_%s_state s\) \{ return \(unsigned\)s >= (\d+)u'%(M,M),src)
    stopfrom=None
    if ms:
        v=int(ms.group(1)); stopfrom = v//ncl if premul else v
    seedcol=arr(src,'rx_%s_primed_seed_state'%M); kind='primed'
    if seedcol is None: seedcol=arr(src,'rx_%s_seed_state'%M); kind='seeded'
    seeds=set()
    if seedcol:
        for v in seedcol:
            if premul: 
                if v!=65535: seeds.add(v//ncl)
            elif v>=0: seeds.add(v)
    cs=collections.Counter(cls)
    stay=[sum(cs[c] for c in range(ncl) if T[s][c]==s) for s in range(n)]
    indeg=collections.Counter(); 
    for p in range(n):
        for c in range(ncl):
            q=T[p][c]
            if q is not None and q!=p: indeg[q]+=1
    # reachability from s0 via NEXT only
    r0 = 0 if s0 is None else s0
    seen={r0}; st=[r0]
    while st:
        p=st.pop()
        for q in T[p]:
            if q is not None and q not in seen: seen.add(q); st.append(q)
    stays=[int(k) for k in re.findall(r'rx_%s_stay(\d+)\[256\]'%M,src)]
    accbc=arr(src,'rx_%s_is_accepting_by_class'%M)
    return dict(s0=s0,s0raw=s0raw,stopfrom=stopfrom,ncl=ncl,n=n,premul=premul,T=T,seeds=seeds,kind=kind if seedcol else None,stay=stay,indeg=indeg,reach=seen,stays=stays,accbc=accbc,acc=acc)
