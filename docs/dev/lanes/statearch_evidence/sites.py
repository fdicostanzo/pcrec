"""statearch census: which distinct corpus and pcrec-bench patterns write DFA states as code, or special states beside a table.
  BASE=build/pcrec TESTS=tests BENCH=.../pcrec-bench/bench J=2 python3 -B sites.py   (population: capdesign_evidence/recount.py)
Read from the emitted C, one compile a pattern and way of asking. A pattern counts once a column; columns overlap."""
import os,re,resource,subprocess,sys,collections
from multiprocessing import Pool
R=os.environ['ROOT'];os.environ.setdefault('TRIAL',os.environ['BASE'])
sys.path.insert(0,os.path.join(R,'docs/dev/lanes/capdesign_evidence'))
import recount as RC
WAYS={'default':[],'no captures':['--no-captures'],'engine=dfa':['--engine=dfa']}
def lim():resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30))
def one(k):
    pat,fl,enc,bo=k;out={}
    for w,o in WAYS.items():
        a=[os.environ['BASE'],'--features','all,bool-ops' if bo else 'all','-p','rx','-fcomments']+o
        if 'i' in fl:a.append('-i')
        if 'u' in fl:a.append('--ucp')
        if enc in('utf8','utf-8'):a+=['-e','utf8']
        try:r=subprocess.run(a+['-o','-','--pattern',pat],capture_output=True,timeout=90,preexec_fn=lim)
        except subprocess.TimeoutExpired:out[w]=['TIMEOUT'];continue
        if r.returncode:out[w]=['refused'];continue
        t=r.stdout.decode('latin-1');s=lambda n:(re.search(r'#define RX_'+n+r' "?([^"\n]*)',t) or [0,''])[1]
        h=['compiled','engine '+s('ENGINE')]
        if re.search(r'rx_targets_0\[\d+\] =',t):h.append('attempt scan, states as code'+(' (in a VM artifact)' if s('ENGINE')=='vm' else ''))
        g=len(re.findall(r'^static .*\brx__(?:[a-z]+__)?groups\(const',t,re.M))
        if g:h.append('group step')
        if g>1:h.append('group step, more than one in the artifact')
        if s('DFA_SCAN_EDGE') not in('','none'):h.append('scan edge')
        st,ct='IS this state, so count them here' in t,'// [OPT-5] SCAN EDGE: the states between here' in t
        if st or ct:h.append('scan edge, '+('stays and counts' if st and ct else 'stays only' if st else 'counts only'))
        if s('DFA_SCAN')=='char-step':h.append('character-stepped table walk')
        if re.search(r'_stay\d+\[',re.sub(r'#define.*','',t)):h.append('stay text')
        n=s('VM_ALT_ISLANDS')
        if n and n!='0':h.append('VM word tree')
        out[w]=h
    return out
if __name__=='__main__':
    P=list(RC.population());C={w:collections.Counter() for w in WAYS}
    with Pool(int(os.environ.get('J','2'))) as p:
        for o in p.imap_unordered(one,P,chunksize=16):
            for w,h in o.items():C[w].update(h)
    print('patterns',len(P))
    for w in WAYS:
        for n,c in sorted(C[w].items()):print(w,'|',n,'|',c)
    print('DONE')
