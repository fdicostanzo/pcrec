"""r62fix: BASE vs TIP+--memfn=no-byte-table over emit_sweep's corpus; every row must be byte-identical.
Usage: python3 -I deny_census.py TREE BASE TIP OUT [EXTRA...]"""
import sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
TREE,BP,TP,OUT=sys.argv[1:5];EXTRA=sys.argv[5:]
sys.path.insert(0,os.path.join(TREE,'scripts'))
import emit_sweep as es
rows=es.enumerate_corpus(BP,TREE,120)
def comp(b,p,x):
    r=subprocess.run([b,'-p','rx','--features','all',*EXTRA,*x,'-o','-','--pattern',p.decode('utf-8','surrogateescape') if isinstance(p,bytes) else p],capture_output=True,timeout=300)
    return r.stdout if r.returncode==0 else None
def one(i):
    p=rows[i][2];b=comp(BP,p,[]);t=comp(TP,p,['--memfn=no-byte-table'])
    if b is None or t is None: return 'refused' if b is None and t is None else 'ASYM'
    return 'same' if b==t else 'MOVED'
with ThreadPoolExecutor(4) as ex: res=list(ex.map(one,range(len(rows))))
from collections import Counter
open(OUT,'w').write(''.join(f'{i}\t{v}\t{rows[i][0]}\n' for i,v in enumerate(res) if v not in('same','refused')))
print('rows',len(rows),dict(Counter(res)))
