"""caprep: what each repair moves over the corpus.   sweep.py OUT.tsv   (under scripts/boxlock)
Per corpus pattern and compile (D default, N --no-captures, L the split lever): is the C text of the base build equal to the prototype's, and the gcc -O2 assembly."""
import os,re,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
R='/home/pcrec/projects/pcrec/worktrees/caprep';S='/var/tmp/pcrec-pcrec/scratch/caprep'
B1=S+'/borrow.ee6e45d4';B2=S+'/borrow.5ac2fdba';sys.path.insert(0,R+'/tests/captures');sys.dont_write_bytecode=True
import split_check as C
F=C.F
J=re.compile(r'\t(?:v?punpcklqdq|v?movhps|v?pinsrq|v?unpcklpd|v?movlhps|v?movhpd|v?punpckhqdq|vpermt2q|vpermi2q|vinserti128|vinsertf128)\t')
def funcs(s):return {m[1]:m[2] for m in re.finditer(r'\n(\w[\w.]*):\n(.*?)\n\t\.size\t\1,',s,re.S)}
def joins(s):
    return {n:len(J.findall(b)) for n,b in funcs(s).items() if J.search(b)}
def cc(t,*o):
    r=subprocess.run(['gcc',*(o or ['-O2']),'-w','-S','-o','-','-x','c','-'],input=t,capture_output=True,text=True,encoding='latin-1');assert not r.returncode,r.stderr[:400];return r.stdout
def run(exe,k,args,env={}):
    a=[exe,'-p','rx','--features','all','-o','-',*args]+(['-e','utf8'] if 'u' in k[0] else [])+(['-i'] if 'i' in k[0] else [])+(['--ucp'] if 'p' in k[0] else [])+['--pattern',k[1]]
    r=subprocess.run(a,capture_output=True,timeout=60,env={**os.environ,**env});return (r.stdout.decode('latin-1') if r.returncode==0 else None),r.stderr.decode('latin-1')
st=lambda x,k:(re.search(r'\n#define RX_%s "?([^"\n]*)'%k,x) or [0,'-'])[1]
def one(k):
    out=[]
    for w,args,exe in (('D',[],'pcrec'),('N',['--no-captures'],'pcrec'),('L',['--harness=vm-free-search'],'pcrec-harness')):
        b,_=run(R+'/build/'+exe,k,args)
        if b is None:continue
        if w=='L' and st(b,'VM_SEARCH')!='dfa':continue
        a1,_=run(B1+'/build/'+exe,k,args);g,_=run(B1+'/build/'+exe,k,args,{'PROTO_R1':'g0'});a2,e=run(B2+'/build/'+exe,k,args,{'PROTO_LOG':'1'})
        r=dict(k=k,w=w,eng=st(b,'ENGINE'),r1=a1!=b,r2=a2!=b,two='[1][1] = ' in re.sub(r'\*\(unsigned __PTRDIFF_TYPE__ \*\)&','',a1) and a1!=b and bool(re.search(r'\)&\w+\[1\]\[1\]',a1)),log=sorted(set(l[6:] for l in e.split('\n') if l.startswith('PROTO'))))
        r['c1']=r['c2']=False;r['j']={}
        if a1!=b or a2!=b:
            s=cc(b);r['j']['base']=joins(s)
            if a1!=b:x=cc(a1);r['c1']=x!=s;r['j']['all']=joins(x)
            if a2!=b:r['c2']=cc(a2)!=s
        if w=='L':
            for n,t,o in (('O2g0',g,['-O2']),('O2slp',b,['-O2','-fno-tree-slp-vectorize']),('O3base',b,['-O3']),('O3all',a1,['-O3']),('O3g0',g,['-O3']),('O3slp',b,['-O3','-fno-tree-slp-vectorize'])):
                x=cc(t,*o);r['j'][n]=joins(x)
                if n=='O2slp':r['same2']=re.sub(r'\s+',' ',funcs(cc(a1)).get('rx_prefilter',''))==re.sub(r'\s+',' ',funcs(x).get('rx_prefilter',''))
        out.append(r)
    return out
if __name__=='__main__':
    pop={}
    for rel,row in F.emit_sweep.corpus_rows(R+'/build/pcrec',F.ROOT,60):
        p=F.emit_sweep.decode_escape(row['pattern']);fl=row['flags']
        if b'\0' not in p:pop[('u' if row['encoding'].startswith('utf') else '')+('i' if 'i' in fl else '')+('p' if 'u' in fl else ''),p]=1
    ks=list(pop)
    if len(sys.argv)>2:ks=ks[::int(sys.argv[2])]
    import pickle
    with ThreadPoolExecutor(6) as P:A=[r for x in P.map(one,ks) for r in x]
    pickle.dump(A,open(sys.argv[1],'wb'));print('patterns',len(ks),'compiles',len(A))
