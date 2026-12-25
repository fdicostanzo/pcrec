#!/usr/bin/env python3
"""joinplan2: for each reader of "what does the scan prove", give it a wrong answer (readers.diff, JQ=id:mode, on lane/k262 4debcc6e8) and
count the artifacts that move: over the corpus and pcrec-bench, over K262's own test, and over made-up patterns (hunt()).
  BASE=<probe pcrec> TESTS=.. BENCH=.. K262=<k262_needed_proof.rxt> TIED=<pcrec built by realtable.py> J=2 python3 -B readers.py
TIED also: that compiler against BASE, whole C text, over the population. Its last line is DONE."""
import os,sys,subprocess,itertools,collections as C
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import paths as P
B=os.environ['BASE'];TIED=os.environ.get('TIED')
WHAT={1:'one-attempt drops the test (B)',2:'dominated drops the test (B)',3:'where the test stands (B)',11:"the VM's window end (A)",12:'cand_project (A)',
 13:'first jump, the \\G line (A)',14:"cover's condition C4 (A)",21:'end marks (count loosened)',22:'size retry, collapse (count loosened)',23:'first jump (count loosened)',
 24:'where the test stands, 2nd line (count loosened)',31:'whose search stands for the test (K249)'}
M=['1:A','1:T','1:F','2:A','2:T','2:F','3:A','3:T','3:F','11:B','11:T','11:F','12:B','12:T','12:F','13:B','13:T','13:F','14:T','14:F',
   '21:E','21:T','21:F','22:E','22:T','23:E','23:T','23:F','24:E','24:T','24:F','31:T']
def sh(k,opts,jq=None,exe=B):
    e=dict(os.environ);e.pop('JQ',None);e['JQF']='1'
    if jq:e['JQ']=jq
    try:r=subprocess.run([exe]+P.base(k)[1:]+list(opts)+['-o','-','--pattern',k[0]],capture_output=True,env=e,timeout=60)
    except subprocess.TimeoutExpired:return ('timeout','',None)
    f=[l.split('\t')[1:] for l in r.stderr.decode('latin-1').split('\n') if l.startswith('JQF')]
    return r.returncode,r.stdout.decode('latin-1'),f[-1] if f else None
def one(it):
    src,k,opts=it;rc,t,f=sh(k,opts)
    if rc or not f:return src,k[0].decode('latin-1'),opts,None,[],None
    c=P.code(t);hy=f[0]=='vm' and f[1]=='1'
    # a DFA's language is exact, so there only cover's condition and the K249 question can move
    mv=[m for m in M if hy or m.split(':')[0] in('14','31')]
    # without one bit of loosening A, B and "count loosened" have their plain values: planting them again changes nothing
    if hy and f[2]=='0':mv=[m for m in mv if m[-1] not in 'ABE']
    moved=[m for m in mv if (lambda r:(r[0],P.code(r[1])))(sh(k,opts,m))!=(0,c)]
    tied=None
    if TIED and src=='corpus':tied=sh(k,opts,None,TIED)[:2]==(rc,t)
    return src,k[0].decode('latin-1'),opts,f,moved,tied
def hunt():
    core=['(?>(a)|b\n?)','(?>([a-z]+)+)@','([a-z]+)+@','(?>(ab)|a)c','(?=([a-z]+)+@)a','(?!([a-z]+)+#)a@','(?>(a)|ab)','([a-z]+)+@{3}','(a|ab){17}c','(?>([ab]+)+)\n?','(a)(?=(\n))\n?',
      '(?>a(b)?|c)\n?','(?:(a)|b\n)(?<=(a|\n))','((?:ab|c){20})@','(\\w+)\\s(?=(x))','(?>\\Ga|(b))c','(?>(\\Ga)|b)@','(a{1,40}b){9}@','(?>(x)y|x)(a|b\n)','(?<=(a))[b\n]','(?=(a))[ab]\n?','(?:([a-z])+){2}@\n?']
    seen=set()
    for h,c,t,o in itertools.product(('','^','\\A','\\G','(?:\\Gx|y)'),core,('','$','\\Z','\\z','(?m:$)','(?=(@))','$(?=(\n))'),((),('-fprefilter-collapse',))):
        if (h+c+t,o) not in seen:seen.add((h+c+t,o));yield 'hunt',((h+c+t).encode('latin-1'),'','',False),o
if __name__=='__main__':
    import recount as RC
    X=[('corpus',k,()) for k in RC.population()]
    K=[l.rstrip('\n')[8:] for l in open(os.environ['K262'],encoding='utf8') if l.startswith('pattern ')]
    X+=[('k262',(p.encode(),'','utf8' if 'é' in p else '',False),()) for p in dict.fromkeys(K)]+list(hunt())
    with Pool(int(os.environ.get('J','2'))) as p:R=list(p.imap(one,X,chunksize=8))
    ok=[r for r in R if r[3]]
    for s in('corpus','k262','hunt'):
        q=[r for r in ok if r[0]==s];print(s,'patterns',sum(r[0]==s for r in R),'compile',len(q),'a scan in front of the VM',sum(r[3][0]=='vm' and r[3][1]=='1' for r in q))
    print('DFA artifacts whose search machine records a loosening:',sum(r[3][0]=='dfa' and r[3][2]!='0' for r in ok),'of',sum(r[3][0]=='dfa' for r in ok))
    t=[r[5] for r in ok if r[5] is not None];print('the tied table writes the same C:',sum(t),'of',len(t))
    print('reader\tplanted\tcorpus\tk262\thunt\tshortest witnesses')
    for m in M:
        i,w=m.split(':');q={s:[r for r in ok if r[0]==s and m in r[4]] for s in('corpus','k262','hunt')}
        a=sorted((r for s in q for r in q[s]),key=lambda r:(bool(r[2]),len(r[1])))[:3]
        print(WHAT[int(i)],w,*(len(q[s]) for s in q),[r[1]+(' '+r[2][0] if r[2] else '') for r in a],sep='\t')
    print('DONE')
