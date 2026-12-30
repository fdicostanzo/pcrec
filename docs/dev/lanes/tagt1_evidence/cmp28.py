import sys; E,F=sys.argv[1:]; sys.path.insert(0,E)
import multiprocessing; multiprocessing.set_start_method("fork")
import tagmodel as M, big
from multiprocessing import Pool
got={l.split('\t')[0]:dict(x.split('=') for x in l.strip().split('\t')[-1].split()) for l in open(F)}
def one(r):
    n,f,p,o,t=r; m=M.Mach(p,f); return n,m.raw,m.n,m.nregs,m.visits,m.formula
with Pool(8) as P:
    print('pattern  states a walk enters, merged, registers: pcrec | model')
    for n,a,b,c,v,fo in P.imap(one,big.rows()):
        g=got[n[:70]]; x=(int(g['raw']),int(g['states']),int(g['regs'])); print(n, *x,'|',a,b,c, '' if x==(a,b,c) else 'DIFFERS')
