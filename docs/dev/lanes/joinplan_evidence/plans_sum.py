#!/usr/bin/env python3
"""python3 -B plans_sum.py PLANS.jsonl: the summary of plans.py's file."""
import json,sys,collections as C,statistics as st
R=[json.loads(l) for l in open(sys.argv[1]) if l.endswith('\n')]
print('rows',len(R),'errors',sum('x' in r for r in R));R=[r for r in R if 'x' not in r]
print('probe with nothing struck writes main\'s bytes and result:',sum(r['same'] for r in R),'of',len(R),[r['p'] for r in R if not r['same']][:4])
A=[r for r in R if r['h']['default']]
n=C.Counter(len({h for h in r['h'].values() if h}) for r in A);print('compile',len(A),'different artifacts per pattern over 5 machine plans',sorted(n.items()))
for k in A[0]['h']:print('   ',k,'compiles',sum(bool(r['h'][k]) for r in A),'is the default',sum(r['h'][k]==r['h']['default'] for r in A))
c=[r['cpu']*1e3 for r in A];b=[r['b']*1e3 for r in A]
q=lambda v,p:sorted(v)[int(p*(len(v)-1))]
print('compile CPU ms: median %.2f, 95 %% %.2f, sum %.0f'%(q(c,.5),q(c,.95),sum(c)));print('in machine builds ms: median %.3f, 95 %% %.3f, sum %.0f = %.0f %%'%(q(b,.5),q(b,.95),sum(b),100*sum(b)/sum(c)))
