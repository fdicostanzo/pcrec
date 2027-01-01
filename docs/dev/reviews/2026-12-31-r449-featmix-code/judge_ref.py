import sys,os
S='/var/tmp/pcrec-pcrec/scratch/crit-featmix-code/borrow.658c33ab'
sys.dont_write_bytecode=True
sys.path[:0]=[S+'/tests/mixed',os.path.dirname(os.path.abspath(__file__))]
import mixed_set as M, ref
p2,v=M.load_oracle(); assert p2,v
n=bad=0
for sec,name,pat,opts,texts in M.rows():
    if sec=='refused': continue
    o=M.Oracle(p2,pat,opts); o.code.utf='utf8' in opts
    P=ref.P(pat,ci='i' in opts,utf='utf8' in opts,ucp='u' in opts)
    for t in texts:
        b=t if isinstance(t,bytes) else t.encode()
        u=b.decode('utf-8' if 'utf8' in opts else 'latin-1')
        off=[0]
        for ch in u: off.append(off[-1]+len(ch.encode('utf-8' if 'utf8' in opts else 'latin-1')))
        r=ref.search(P,u); r=r and [g and (off[g[0]],off[g[1]]) for g in r]
        w=o(b); w=w and [None if g is None or g[0] is None else tuple(g) for g in w]
        n+=1
        if r!=w or ref.count(P,u)!=o.count(b): bad+=1; print('DIFF',name,pat,repr(b),'ref',r,ref.count(P,u),'oracle',w,o.count(b))
print(n,'texts',bad,'differ')
