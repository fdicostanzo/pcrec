import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
k=pickle.load(open(D+'q5_K.pkl','rb')); O=dict((p,f) for n in('MAIN','PHRASE') for p,f,_ in pickle.load(open('/var/tmp/pcrec-pcrec/scratch/looklocdes3/pair2_%s.pkl'%n,'rb')))
src=open('/home/pcrec/projects/pcrec/worktrees/looklocdes5/docs/dev/lanes/looklocdes3_evidence/pair.py').read(); g_={'re':re}; exec(src[src.index('def scanset'):src.index('def exe')],g_); scanset=g_['scanset']
n=collections.Counter()
for v in k.values():
    for r,p,l,o,w in v:
        a,z=scanset(comp('N','utf8',p)[1]),scanset(comp('SK','ub',p)[1]); e='same' if a==z else 'commoner' if w>o else 'priced' if w*len(z)>o*len(a) else 'NONE'; n[e]+=1
        if e!='NONE': continue
        print('=====',r,p,l,o,w,sorted(a),sorted(z),'cost',[round(cost(x,c,p,O[p])[0],3) for x,c in(('N','utf8'),('N','ub'),('SK','ub'))])
        for x,c in(('N','utf8'),('SK','ub')):
            t=comp(x,c,p)[1].decode('utf8','replace')
            if 'rx_reqrun__body' not in t: print(st(comp(x,c,p))); continue
            i=t.index('rx_reqrun__body'); j=t.index('\n}',i); print(t[i:j][-1100:] if x=='N' else t[i:j]); print(st(comp(x,c,p)))
print(n)
