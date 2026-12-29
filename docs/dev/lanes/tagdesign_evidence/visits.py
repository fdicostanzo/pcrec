"""r412 F15: what the slot analysis costs: visits of the first-in-first-out worklist against the page's formula (steps x slots), k comma fields."""
import os,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.setrecursionlimit(20000);import tagmodel as M,big
P=lambda k:big.COMMA(k).encode() if isinstance(big.COMMA(k),str) else big.COMMA(k)
print('k','states','registers','visits','steps x slots','ratio',sep='\t')
for k in(8,16,32,64):
    m=M.Mach(P(k),'m',False,retry=False);f=m.facts();v,g=m.visits,m.formula;print(k,f['states'],f['regs'],v,g,'%.2f'%(v/g),sep='\t')
