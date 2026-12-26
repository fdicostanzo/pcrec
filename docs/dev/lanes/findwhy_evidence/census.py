#!/usr/bin/env python3
"""findwhy: which corpus and bench patterns run the window search (RX_DFA_SCAN "cover") today, and how their stop is found and tested.
One line per DISTINCT (pattern, flags, encoding) whose --no-captures build is a cover. Writes the K and D artifacts under $OUT/<n>.{k,d}.c
  BASE=build/pcrec TRIAL=build/pcrec TESTS=tests BENCH=.../bench OUT=dir J=3 python3 census.py > census.tsv"""
import os,re,subprocess,sys
from multiprocessing import Pool
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../capdesign_evidence'))
import recount as RC
B=os.environ['BASE'];OUT=os.environ['OUT']
def comp(k,extra,out):
    pat,fl,enc,bo=k
    a=[B,'--features','all,bool-ops' if bo else 'all','-p','rx','-o',out]
    if 'i' in fl:a.append('-i')
    if 'u' in fl:a.append('--ucp')
    if enc in('utf8','utf-8'):a+=['-e','utf8']
    try:r=subprocess.run(a+extra+[b'--pattern',pat],capture_output=True,timeout=120)
    except subprocess.TimeoutExpired:return None
    return open(out).read() if r.returncode==0 else None
def st(t,n):
    m=re.search(r'#define RX_%s "([^"]*)"'%n,t or '');return m[1] if m else '-'
def stop(t):
    """the find of the first candidate: memchr / pair / horspool / walk, the walk's compare count, its table or not"""
    m=re.search(r'\n    scan_position = \(\{(.*?)\}\);\n',t,re.S);b=m[1] if m else t[t.find('int rx__search'):]
    w=re.search(r'while \(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n && !\((.*?)\)\) rx_mf\d+_c\+\+;',b)
    if '_sh[' in b:return 'horspool',0
    if '_wa' in b:return 'pair',0
    if 'memchr' in b:return 'memchr',0
    if w:return 'walk',len(re.findall(r'<=|>=|==',w[1]))
    return 'other',0
def one(it):
    i,(k,(src,name))=it
    p=f'{OUT}/{i}'
    t=comp(k,['--no-captures'],p+'.k.c')
    if t is None or st(t,'DFA_SCAN')!='cover':return None
    d=comp(k,['--no-captures','--memfn=no-window-search'],p+'.d.c')
    c=comp(k,[],p+'.c.c')
    s,n=stop(t);w=re.search(r'capture_spans\[0\]\[1\] = \(ptrdiff_t\)scan_position(?: \+ (\d+))?;',t)
    v=[i,src,name.replace('\t',' '),k[1],k[2] or 'byte',st(c,'ENGINE'),st(c,'DFA_SCAN'),st(c,'VM_PREFILTER'),w[1] if w and w[1] else '?',s,n,st(d,'DFA_SCAN'),st(d,'DFA_PREFILTER'),
       k[0].decode('latin-1').encode('unicode_escape').decode()]
    return '\t'.join(map(str,v))
if __name__=='__main__':
    pop=list(RC.population().items())
    print('id src name flags enc engine_today scan_today vmpf_today width stop cmps d_scan d_prefilter pattern_esc'.replace(' ','\t'))
    with Pool(int(os.environ.get('J','3'))) as p:
        for l in p.imap(one,list(enumerate(pop)),chunksize=16):
            if l:print(l)
    print('population',len(pop),file=sys.stderr)
