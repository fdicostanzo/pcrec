"""caprepb: what repair 1 moves over the corpus, on the final text.   sweep.py BASE_DIR NEW_DIR OUT.pkl [STRIDE]   (under scripts/boxlock)
BASE_DIR, NEW_DIR hold `pcrec` and `pcrec-harness`. Per corpus pattern and compile (D default, N --no-captures, L the split lever):
is the C text equal to the base's once the repair's own spellings are undone (so nothing else moved), and what gcc makes of both."""
import collections,os,pickle,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
R=os.path.realpath(__file__).split('/docs/')[0]
sys.path.insert(0,R+'/tests/captures');sys.dont_write_bytecode=True
import split_check as C
F=C.F
J=re.compile(r'\t(?:v?punpcklqdq|v?movhps|v?pinsrq|v?unpcklpd|v?movlhps|v?movhpd|v?punpckhqdq|vpermt2q|vpermi2q|vinserti128|vinsertf128)\t')
U=r'\*\(unsigned __PTRDIFF_TYPE__ \*\)&'
def undo(t):
    """today's text from the repaired one"""
    t=re.sub(r'(?m)^ */\* the end is stored as unsigned so that the compiler keeps the two stores apart \*/\n','',t)
    t=re.sub(U+r'(\w+\[\d+\]\[1\]) = \(unsigned __PTRDIFF_TYPE__\)\((.*?)\);',r'\1 = \2;',t)
    return re.sub(r'\(ptrdiff_t\)'+U+r'(c\[0\]\[1\])',r'\1',t)
def funcs(s):return {m[1]:m[2] for m in re.finditer(r'\n(\w[\w.]*):\n(.*?)\n\t\.size\t\1,',s,re.S)}
def joins(s):
    """two-register joins in the search and iterator functions (the match-here entries of a VM artifact are its own writer's)"""
    return {n:len(J.findall(b)) for n,b in funcs(s).items() if J.search(b) and not n.startswith(('rx_match','rx__match'))}
def reload(s):
    L=s.split('\n');n=0
    for i,l in enumerate(L):
        m=re.match(r'\tmovq\t%\w+, (\S*\(%\w+\))$',l)
        if m and '%rsp' not in m[1] and any(re.match(r'\tmovq\t'+re.escape(m[1])+', %',q) for q in L[i+1:i+4]):n+=1
    return n
def cc(t,*o):
    r=subprocess.run(['gcc',*(o or ['-O2']),'-w','-S','-o','-','-x','c','-'],input=t,capture_output=True,text=True,encoding='latin-1');assert not r.returncode,r.stderr[:400];return r.stdout
def run(exe,k,args):
    a=[exe,'-p','rx','--features','all','-o','-',*args]+(['-e','utf8'] if 'u' in k[0] else [])+(['-i'] if 'i' in k[0] else [])+(['--ucp'] if 'p' in k[0] else [])+['--pattern',k[1]]
    r=subprocess.run(a,capture_output=True,timeout=120);return r.stdout.decode('latin-1') if r.returncode==0 else None
st=lambda x,k:(re.search(r'\n#define RX_%s "?([^"\n]*)'%k,x) or [0,'-'])[1]
N=lambda s:re.sub(r'\.L\w+','.L',s)
FORMS=(('D',[],'pcrec'),('N',['--no-captures'],'pcrec'),('L',['--harness=vm-free-search'],'pcrec-harness'))
def population():
    pop={}
    for rel,row in F.emit_sweep.corpus_rows(R+'/build/pcrec',F.ROOT,60):
        p=F.emit_sweep.decode_escape(row['pattern']);fl=row['flags']
        if b'\0' not in p:pop[('u' if row['encoding'].startswith('utf') else '')+('i' if 'i' in fl else '')+('p' if 'u' in fl else ''),p]=1
    return list(pop)
def one(k):
    out=[]
    for w,args,exe in FORMS:
        b,a=run(B+'/'+exe,k,args),run(A+'/'+exe,k,args)
        if (a is None)!=(b is None):out.append(dict(k=k,w=w,moved=1,odd='refusal differs'));continue
        if b is None or (w=='L' and st(b,'VM_SEARCH')!='dfa'):continue
        r=dict(k=k,w=w,eng=st(b,'ENGINE'),scan=st(b,'DFA_SCAN'),moved=a!=b,odd=undo(a)!=b)
        if a!=b:
            for o in ('-O2',)+(('-O3',) if w=='L' else ()):
                x,y=cc(b,o),cc(a,o);f,g=funcs(x),funcs(y)
                r[o]=dict(j=(joins(x),joins(y)),re=(reload(x),reload(y)),diff=x!=y,lines=len(y.split('\n'))-len(x.split('\n')),
                          fn={n:len(g.get(n,'').split('\n'))-len(f.get(n,'').split('\n')) for n in set(f)|set(g) if N(f.get(n,''))!=N(g.get(n,''))})
        out.append(r)
    return out
if __name__=='__main__':
    B,A=sys.argv[1:3];ks=population()
    if len(sys.argv)>4:ks=ks[::int(sys.argv[4])]
    with ThreadPoolExecutor(8) as P:X=[r for x in P.map(one,ks) for r in x]
    pickle.dump(X,open(sys.argv[3],'wb'));print('patterns',len(ks),'compiles',len(X))
    print('text moved outside the repair:',sum(bool(r['odd']) for r in X),[(r['w'],r['k']) for r in X if r['odd']][:5])
    for w in 'DNL':
        for e in ('dfa','vm'):
            Y=[r for r in X if r['w']==w and r.get('eng')==e];M=[r for r in Y if r['moved']]
            if not Y:continue
            for o in ('-O2','-O3'):
                Q=[r[o] for r in M if o in r]
                if Q:print(w,e,o,'compiles',len(Y),'texts moved',len(M),'bodies differ',sum(q['diff'] for q in Q),'patterns joined before/after',sum(bool(q['j'][0]) for q in Q),sum(bool(q['j'][1]) for q in Q),
                    'reloads before/after',sum(q['re'][0] for q in Q),sum(q['re'][1] for q in Q),'shorter/same/longer',sum(q['lines']<0 for q in Q),sum(q['lines']==0 and q['diff'] for q in Q),sum(q['lines']>0 for q in Q))
    for w in 'DL':
        for r in X:
            if r['w']==w and r['moved'] and '-O2' in r and r['-O2']['lines']>0 and (w=='L' or r['eng']=='dfa'):print('longer',w,'%-3s'%(r['k'][0] or '-'),r['k'][1].decode('latin-1').encode('unicode_escape').decode(),'scan',r['scan'],'+%d'%r['-O2']['lines'],r['-O2']['fn'],sep='\t')
