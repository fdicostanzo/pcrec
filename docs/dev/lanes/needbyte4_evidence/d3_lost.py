#!/usr/bin/env python3
"""d3_lost.py TREE OLD_PCREC NEW_PCREC OLD_SWEEPS NEW_SWEEPS -- the d3 floor's two default cells, first form of this branch
(ccae0a1c4, where the pins were taken) against the tree now: every pattern whose record count or census membership
differs, with what each compiler's artifact says and does. A member is EXPLAINED iff both are landmark walks, the old
one tested the run and the new one tests one byte (`lmwalk_pays`)."""
import sys, json, subprocess, collections, re
W,OB,NB,OD,ND=sys.argv[1:6]
sys.path.insert(0,W+'/tests/memfn'); import d3_floor as D
c0=D.load_census0(W)
def load(d,c): return [json.loads(l) for l in open(f'{d}/{c.replace("/","_")}.jsonl')]
def per(rows):
    o={}
    for r in rows:
        h,_,n=D.census([r],c0); o[r['pat_hex']]=(bool(h),n)
    return o
def art(b,e,h):
    r=subprocess.run([b,'-p','rx','--features','all','-e',e,'-o','-','--pattern',bytes.fromhex(h).decode()],capture_output=True,text=True)
    s=dict(re.findall(r'#define RX_(DFA_SCAN|REQ_WHY|REQ_BYTE|REQ_RUN) "([^"]*)"',r.stdout))
    return s,'lmwalk_pays' in r.stdout
for cell in ('byte/c-default','utf8/c-default'):
    o,n=per(load(OD,cell)),per(load(ND,cell)); assert o.keys()==n.keys()
    mv=[h for h in o if o[h]!=n[h]]; C=collections.Counter(); print('##',cell,'patterns that differ:',len(mv))
    for h in sorted(mv,key=lambda h:(-o[h][0]+n[h][0],h)):
        a,la=art(OB,cell[:4],h); b,lb=art(NB,cell[:4],h)
        ok=a['DFA_SCAN']==b['DFA_SCAN']=='landmark-walk' and a['REQ_WHY']=='emitted' and not la and (lb or b['REQ_WHY']=='untestable')
        kind=('CENSUS LOST' if o[h][0] and not n[h][0] else 'census gained' if n[h][0] and not o[h][0] else 'records only')
        C[kind,'explained' if ok else 'NOT EXPLAINED']+=1; C['records']+=n[h][1]-o[h][1]
        print(kind,'ok' if ok else 'NOT-EXPLAINED',bytes.fromhex(h).decode(),b['DFA_SCAN'],'run',a.get('REQ_RUN'),'->',b['REQ_WHY'],'byte',b.get('REQ_BYTE') if lb else '-',f'records {o[h][1]}->{n[h][1]}',sep='\t')
    print('#',dict(C))
