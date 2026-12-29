"""r62build: over emit_sweep's own corpus (8858 argv rows), BASE vs TIP at `-p rx --features all -o -` (+EXTRA):
every row whose BASE text holds a window byte walk (loopmend arms.find) of FLOOR+ compares and no offered table
must move, to exactly BASE with arms.loop() in place and arms.table() at file scope; every other row must not move.
Usage: python3 -I corpus_census.py TREE LMDIR BASE TIP FLOOR OUT.tsv [EXTRA...]"""
import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
TREE,LM,BP,TP,FLOOR,OUT=sys.argv[1:7];EXTRA=sys.argv[7:];FLOOR=int(FLOOR)
sys.path.insert(0,os.path.join(TREE,'scripts'));sys.path.insert(0,LM)
import emit_sweep as es, arms
rows=es.enumerate_corpus(BP,TREE,120)
def comp(b,p):
    r=subprocess.run([b,'-p','rx','--features','all',*EXTRA,'-o','-','--pattern',p.decode('utf-8','surrogateescape') if isinstance(p,bytes) else p],capture_output=True,timeout=300)
    return r.stdout.decode('latin-1') if r.returncode==0 else None
def one(i):
    rel,kind,p=rows[i];b=comp(BP,p);t=comp(TP,p)
    if b is None or t is None: return (i,'refused' if b is None and t is None else 'ASYM',-1)
    r=arms.find(b);k=r['n'] if r else -1
    if r and r['h'] and k>=FLOOR:
        a,e=r['m'].span();exp=b[:a]+arms.loop(r)+b[e:];tl=arms.table(r)
        if tl not in t: return (i,'BAD-notable',k)
        return (i,'moved-ok' if t.replace(tl,'',1)==exp else 'BAD-text',k)
    return (i,'same' if t==b else 'BAD-moved',k)
with ThreadPoolExecutor(4) as ex: res=list(ex.map(one,range(len(rows))))
from collections import Counter
c=Counter(v for _,v,_ in res);ck=Counter((v,k) for _,v,k in res if v.startswith('moved') or k>=2)
with open(OUT,'w') as f:
    f.write('#row\tverdict\tcmps\tfile\tpattern\n')
    for i,v,k in res:
        if v!='same' or k>=2: f.write(f'{i}\t{v}\t{k}\t{rows[i][0]}\t{rows[i][2]!r}\n')
print('rows',len(rows),dict(c));print('walk sites by verdict,cmps',sorted(ck.items(),key=lambda x:(x[0][0],x[0][1])))
