"""what build/pcrec itself builds today for the 28 patterns: the states of each machine of the --no-captures artifact, `interned/minimized` as the
build trace prints them (PCREC_DFA_BUILD_TRACE=1), beside the model's count by pcrec's own interning rule; and the stamps the design depends on.   today.py"""
import os,re,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');sys.path.insert(0,H);import tagmodel as M,big
def run(p,f,*x):
    q=subprocess.run([W+'/build/pcrec','--features','all','-p','rx','-o','-',*x,'--pattern',(b'(?m)' if 'm' in f else b'')+p],capture_output=True,env=dict(os.environ,PCREC_DFA_BUILD_TRACE='1'))
    s,e=q.stdout.decode('latin-1'),q.stderr.decode('latin-1');return q.returncode,dict(re.findall(r'^#define RX_(\w+) +"?([^"\n]*?)"?$',s,re.M)),re.findall(r'site=(\S+)\tinterned=(\d+)\tcharged=\d+\tminimized=(-?\d+)',e),[x for x in e.splitlines() if not x.startswith('DFABUILD')]
if __name__=='__main__':
    print('pattern','machines of --no-captures (interned/minimized)','match-here is','model: pcrec\'s rule','the same, views split by marks (F3 as ruled)','today: prefilter','can back up','--engine=dfa today',sep='\t')
    for n,f,p,o,t in big.rows():
        r,d,b,_=run(p,f,'--no-captures');r2,d2,_,_=run(p,f);r3,_,_,e=run(p,f,'--engine=dfa');a=M.Mach(p,f).nfa
        print(n,' '.join('%s %s/%s'%x for x in b),d.get('DFA_MATCH'),M.interned(a,False),M.interned(a,True),d2.get('VM_PREFILTER'),{'0':'yes','1':'no'}.get(d2.get('VM_FRAMELESS')),'refused: '+('captures' if 'requires captures' in e[0] else e[0]) if r3 else 'compiles',sep='\t',flush=True)
