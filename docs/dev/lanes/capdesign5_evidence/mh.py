# G2: match-here text of split vs today; unroll K; sizes
import sys,os,re,subprocess
S='/var/tmp/pcrec-pcrec/scratch/crit-u4d'; P=S+'/trial/build/pcrec'
sys.path.insert(0,'/home/pcrec/projects/pcrec/docs/dev/lanes/capdesign4_evidence'); os.environ['TRIAL']=P
from edge4 import funcs
def comp(p,split,ex,d):
    e={k:v for k,v in os.environ.items() if k not in('CAPMODE','TIE')}
    if split: e.update(CAPMODE='splitb',TIE='inline',CAPTRACE='1')
    os.makedirs(d,exist_ok=True)
    q=subprocess.run([P,'-p','rx','--features','all']+ex+['-o',d+'/x.c','--pattern',p],capture_output=True,env=e,timeout=100)
    return q.returncode,q.stderr.decode('utf8','replace')[:160],(open(d+'/x.c').read() if not q.returncode else '')
def reach(c):
    f=funcs(c); todo=[x for x in('rx_match','rx_match_in','rx_match_caps','rx_match_caps_in') if x in f]; seen=set(todo)
    while todo:
        a=todo.pop()
        for b in set(re.findall(r'\b(\w+)\b',f[a][1]))&set(f):
            if b not in seen: seen.add(b); todo.append(b)
    return {x:f[x] for x in seen}
def one(p,ex=[]):
    ra,ea,a=comp(p,False,ex,S+'/mh/a'); rb,eb,b=comp(p,True,ex,S+'/mh/b')
    k=lambda c:' '.join(re.findall(r'#define RX_UNROLL_K(?:_WHY)? (\S+)',c))
    sp='return rx_prefilter(subject, subject_length, search_from, capture_spans);' in b
    d='-'
    if a and b:
        x,y=reach(a),reach(b); d=','.join(sorted(n for n in set(x)|set(y) if x.get(n)!=y.get(n))) or 'same'
    print(f'{p[:70]:70} {ex} rc {ra}/{rb} split={sp} K {k(a)} | {k(b)} C {len(a)}/{len(b)} mh={d} {ea} {eb}',flush=True)
if __name__=='__main__':
    for l in open(sys.argv[1]):
        l=l.rstrip('\n')
        if l: 
            ex=[]
            if l.startswith('@'): o,l=l[1:].split(' ',1); ex=o.split(',')
            one(l,ex)
