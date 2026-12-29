"""the model's machines interpreted in C (mdrv.c) against libpcre2, every group of every match and of every retry, and what of the design each match reached.
usage: lab.py POPULATION [SEED N]      env J (processes), PLANT, V=1 (a line a pattern), WANT (REACH below; red if one is never reached)"""
import os,sys,ctypes as C,subprocess,itertools
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tagmodel as M,gen,pops
from gen import tdfa
SO=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/mdrv.so'
class Op(C.Structure):_fields_=[('d',C.c_int),('k',C.c_int),('s',C.c_int),('v',C.c_long)]
I=C.POINTER(C.c_int);L=C.POINTER(C.c_long);B=C.c_char_p
class CM(C.Structure):_fields_=[(x,C.c_int) for x in('n','K','nreg','ng')]+[('cls',B),('tr',I),('trop',I),('nlt',I),('nlop',I),('ooff',I),('ops',C.POINTER(Op)),('shift',B),('copy',B),('lc',I),('lop',I),('fin',I),('view',B),('vec',L),('inst',I),('inop',I),('before',C.c_int),('loopend',C.c_int)]
RES=('matches','bad','bad-loop','errors','groups','retries','bad-retry','loop','shift','copy','view','lastnl')
def lib():
    global _l
    try:return _l
    except NameError:_l=C.CDLL(SO);return _l
def cm(m):
    K=m.K;nr=m.nregs;ix={};oo=[0];ol=[];sh=[];cp=[]
    def op(o):
        if o not in ix:
            ix[o]=len(ix);sh.append(M.is_shift(o));cp.append(any(x[1]=='reg' for x in o))
            for r,b,k in M.seq(o):
                r=nr if r=='t' else r;ol.append(Op(r,0,nr if k[0]=='t' else k[0],k[1]) if b=='reg' else Op(r,{'unset':1,'pos':2,'start':3}[b],0,-k if b=='pos' else k))
            oo.append(len(ol))
        return ix[o]
    op(());tr=[];to=[];lc=[0]*(m.n*K);lop=[-1]*m.n;nlt=[];nlo=[]
    for i in range(m.n):
        for t in m.tr[i]:tr.append(-1 if t is None else t[0]);to.append(0 if t is None else op(t[1]))
        t=m.nlt[i];nlt.append(-2 if t is None else -1 if t is False else t[0]);nlo.append(op(t[1]) if t else 0);l=M.loop_of(m,i)
        if l:
            lop[i]=op(l[1])
            for c in l[0]:lc[i*K+c]=1
    V={};vl=[];fi=[]
    def vec(v):
        if v is None:return -1
        if v not in V:
            V[v]=len(V)
            for ab in v:
                for x in ab:vl.extend((0,0,0) if x=='U' else (1,x[1],0) if x[0]=='p' else (2,x[1],0) if x[0]=='s' else (3,x[1],x[2]))
        return V[v]
    for f in m.fin:fi+=[vec(f.get(c)) for c in range(K)]+[vec(f.get('eof')),vec(f.get('nl'))]
    ins=[-1]*514;ino=[0]*514
    for w,ini in enumerate((m.init,m.init2)):
        for x,bs in enumerate(m.sigs):
            if x in ini:
                for b in bs:b=257*w+(256 if b is None else b);ins[b]=ini[x][0];ino[b]=op(ini[x][1])
    A=lambda l,t=C.c_int:(t*max(1,len(l)))(*l)
    return CM(m.n,K,nr,m.nc+1,bytes(m.cmap),A(tr),A(to),A(nlt),A(nlo),A(oo),A(ol,Op),bytes(sh),bytes(cp),A(lc),A(lop),A(fi),bytes(len(set(f.values()))>1 for f in m.fin),A(vl,C.c_long),A(ins),A(ino),M.PLANT=='before',M.PLANT=='loopend')
def opts(f,u):return(8 if 'i' in f else 0)|(0x20 if 's' in f else 0)|(0x80 if 'x' in f else 0)|(0x400 if 'm' in f else 0)|(0x80000 if u else 0)|(0x20000 if 'u' in f else 0)
def one(a):
    """-> name, pattern, {counts, machine facts, first wrong match} or why it was left out"""
    name,f,p,u,subs=a
    try:m=M.Mach(p,f,u)
    except(M.No,tdfa.Unsupported,tdfa.TooBig,RecursionError) as e:return name,p,f,'SKIP %s %s'%(type(e).__name__,str(e)[:60])
    res=(C.c_long*12)();w=(C.c_long*8)();wg=(C.c_long*400)();ln=(C.c_uint32*len(subs))(*map(len,subs))
    rc=lib().check(p,C.c_size_t(len(p)),opts(f,u),C.byref(cm(m)),b''.join(subs),ln,len(subs),res,w,wg)
    if rc:return name,p,f,'SKIP libpcre2 refuses it (%d)'%rc
    d=dict(zip(RES,res));d['facts']=m.facts()
    if w[0]>=0:g=lambda o:' '.join('%d..%d'%(wg[o+2*i],wg[o+2*i+1]) if wg[o+2*i]>=0 else '-' for i in range(m.nc+1));d['w']='%r S=%d E=%d %s rc=%d: libpcre2 %s, model %s'%(subs[w[0]][:60],w[1],w[2],('plain','loop','retry')[w[3]],w[4],g(0),g(200))
    return name,p,f,d
def build():
    os.makedirs(os.path.dirname(SO),exist_ok=True);subprocess.run(['gcc','-O2','-shared','-fPIC','-Wall','-Wno-misleading-indentation','-o',SO+'.%d'%os.getpid(),H+'/mdrv.c','-lpcre2-8'],check=True);os.replace(SO+'.%d'%os.getpid(),SO)
def main():
    k=sys.argv[1];sd,n=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else(1,1500);build();tot=dict.fromkeys(RES,0);have=dict.fromkeys(('loop','shift','copy','view','start2'),0);sk={};bad=[];np=0;big_=(0,)
    with Pool(int(os.environ.get('J','8'))) as P:
        for name,p,f,d in P.imap(one,pops.get(k,sd,n),4):
            np+=1
            if isinstance(d,str):sk[d]=sk.get(d,0)+1
            else:
                for r in RES:tot[r]+=d[r]
                for r in have:have[r]+=d['facts'][r]>0
                big_=max(big_,(d['facts']['regs'],d['facts']['raw'],name[:40]))
                if 'w' in d:bad.append((name,p.decode('utf8','replace'),f,d['w']))
            if os.environ.get('V'):print(name[:60],f or '-',d if isinstance(d,str) else ' '.join('%s=%d'%(r,d[r]) for r in RES)+(' WRONG '+d['w'] if 'w' in d else ''),sep='\t')
    for b in bad[:int(os.environ.get('SHOW','6'))]:print('WRONG',*b,sep='\t')
    miss=[r for r in os.environ.get('WANT','' if M.PLANT else REACH.get(sys.argv[1],'')).split(',') if r and not tot['retries' if r=='retry' else r]]
    print('%s%s: patterns %d (left out %d), with a wrong answer %d; matches %d, wrong %d; retries %d, wrong %d; groups set %d; libpcre2 gave up %d'%(k,'' if len(sys.argv)<4 else ' seed %d'%sd,np,sum(sk.values()),len(bad),tot['matches'],tot['bad']+tot['bad-loop'],tot['retries'],tot['bad-retry'],tot['groups'],tot['errors']))
    print('  reached in matches: collapsed loop %(loop)d, shift %(shift)d, copy %(copy)d, reading that depends on the view %(view)d, step on a last newline %(lastnl)d'%tot,'| patterns that have it: loop %(loop)d, shift %(shift)d, copy %(copy)d, view %(view)d, retry start %(start2)d'%have,'| most registers, states:',*big_[:2])
    for s,c in sorted(sk.items(),key=lambda x:-x[1])[:8]:print('  left out',c,s)
    if miss:print('RED: never reached',*miss)
    if bad or miss:sys.exit(1)
REACH={'named':'loop,shift,copy,view,retry','page':'loop,shift,copy,retry','anchored':'loop,shift,copy,view,retry','utf8':'loop,copy,view,retry','family':'loop,shift,copy,retry'}      # what a population must reach; page has no assertion, so no view
if __name__=='__main__':main()
