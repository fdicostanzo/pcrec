"""rmall.py: the WHOLE corpus (not only patterns with '(?'), S4 with its switch against N (byte, utf8) and S4's verdict against N's."""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
from corp import *; from concurrent.futures import ThreadPoolExecutor
B=S+(sys.argv[1] if len(sys.argv)>1 else 'S4')+'/build/pcrec'; E=dict(os.environ,PROTO_DENY='1'); C=corpus()
for c in('byte','utf8'):
    def one(p):
        n=comp(S+'N/build/pcrec',CFG[c],p,['-o','-']); d=comp(B,CFG[c],p,['-o','-'],E); s=comp(B,CFG[c],p,['-o','-']); return p,n[0]!=d[0] or (n[0]==0 and n[1]!=d[1]),n[0]!=s[0],n[0]==0 and s[0]==0 and n[1]!=s[1],b'internal' in (s[2] or b'')
    with ThreadPoolExecutor(5) as ex: r=list(ex.map(one,C))
    print(c,'patterns',len(r),'| switch set: differ',sum(x[1] for x in r),'| default: verdict moves',sum(x[2] for x in r),'C moves',sum(x[3] for x in r),'internal errors',sum(x[4] for x in r)); print('   verdict:',[x[0] for x in r if x[2]][:20]); print('   movers without a lookaround:',[x[0] for x in r if x[3] and b'(?' not in (x[0] if isinstance(x[0],bytes) else x[0].encode())][:20],flush=True)
