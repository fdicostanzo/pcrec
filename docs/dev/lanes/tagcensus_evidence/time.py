"""the timing run. 3 rounds; a round = every pattern's program once over all its texts, pinned to core 6 (cell = one program, one round).
usage: time.py --dry | time.py [OUT] [ROUNDS REPS NS]        OUT default scratch/tagcensus/time.tsv
columns: key, round, text, arm, bytes, matches, flags (1 answers moved, 2 counter shared, 4 differs from today), cycles, instructions, branch misses, ns: medians, of ONE pass"""
import subprocess,os,sys,csv,time
S='/var/tmp/pcrec-pcrec/scratch/tagcensus';csv.field_size_limit(1<<24)
def pats():
    """the programs and their texts; a text is left out where libpcre2 gave up at its own work limit (no answer to check against) and `(a?)(?>(b){0,4})a` is out: libpcre2 is wrong there (U9)"""
    skip={};e=set();wrong=set()
    for l in open(S+'/b.answers.txt'):
        k,x,*f=l.rstrip('\n').split('\t')
        if x.startswith('pcre2 error'):e.add(k)
        elif f:
            if k in e:skip.setdefault(k,set()).add(x)
            elif any('=' in y and int(y.split('=')[1]) for y in f):wrong.add(k)
            e.discard(k)
    o=[]
    for r in csv.DictReader(open(S+'/b.build.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
        r['texts']=' '.join(t for t in r['texts'].split() if t not in skip.get(r['key'],()))
        if r['arms'] and r['texts'] and not r['why'].startswith('answers') and r['pat']!='(a?)(?>(b){0,4})a':
            if r['key'] in wrong:sys.exit('WRONG ANSWER, no timing: '+r['key']+' '+r['pat'])
            o.append(r)
    return o
if __name__=='__main__':
    R=pats();a=sys.argv[1:]
    if '--dry' in a:
        bad=[r['key'] for r in R if not os.path.exists(f"{S}/b/{r['key']}/x")]
        if bad or not R:sys.exit('missing '+' '.join(bad))
        print(3*len(R),'cells');sys.exit(0)
    out=a[0] if a else S+'/time.tsv';rounds,reps,ns=map(int,a[1:4]) if len(a)>3 else (3,9,1000000);n=0;t0=time.time()
    with open(out,'w') as o:
        print('load',os.getloadavg(),flush=True)
        for q in range(rounds):
            for r in (R if q%2==0 else R[::-1]):
                d=f"{S}/b/{r['key']}";z=subprocess.run(['timeout','120','taskset','-c','6',d+'/x','time',str(q),str(reps),str(ns),*[f'{d}/t/{k}' for k in r['texts'].split()]],capture_output=True,text=True)
                o.write(''.join(f"{r['key']}\t{l}\n" for l in z.stdout.splitlines()));o.flush();n+=1
                print('cell',q,r['key'],'rc',z.returncode,'load %.1f'%os.getloadavg()[0],'t %.0f'%(time.time()-t0),flush=True)
        print('load',os.getloadavg())
    print('time.py COMPLETE cells %d'%n)
