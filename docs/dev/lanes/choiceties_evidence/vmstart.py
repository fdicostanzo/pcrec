#!/usr/bin/env python3
"""choiceties: the patterns with no scan in front of the backtracking program that seek a start by table: how many start bytes,
and is a needed run or byte known? Reads census.py's output; compiler --emit-facts.  BASE=.. vmstart.py BASE.jsonl"""
import json,os,subprocess,sys,collections as C
B=os.environ['BASE'];c=C.defaultdict(C.Counter);ex={}
for l in open(sys.argv[1]):
    r=json.loads(l);d=r['a']['d']
    if d['rc'] or d['s'].get('VM_START_SCAN')!='first-class':continue
    a=[B,'--features','all','--emit-facts','-p','rx']
    if 'i' in r['fl']:a.append('-i')
    if 'u' in r['fl']:a.append('--ucp')
    if r['enc'].startswith('utf'):a+=['-e','utf8']
    o=subprocess.run(a+['--pattern',r['p'].encode('latin-1')],capture_output=True).stdout.decode('latin-1')
    f={x.split('\t')[1]:x.split('\t')[6] for x in o.split('\n') if x.count('\t')>6}
    n=int(f.get('start_set','0:').split(':')[0] or 0)
    k='1' if n==1 else '2' if n==2 else '3-16' if n<17 else '17-255'
    k=(k,'handoff' if d['s']['REQ_HANDOFF']!='none' else 'no handoff')
    c[k]['bench' if r['src'].startswith('bench') else 'corpus']+=1;ex.setdefault(k,[]).append(r['p'][:40])
for k,v in sorted(c.items()):print(k,v['corpus'],v['bench'],ex[k][-1],ex[k][:3])
