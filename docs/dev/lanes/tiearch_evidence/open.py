from h import *
import h
import time
A=[b'a',b'b',b'c',b'1',b' ',b'-']
print('=== 1. window search in front of the VM, exact scan')
for p in ['(cat)','(a)b','(a|b)c',r'\b(a1)\b','(a)(?=b)','(a)\\Kb']:
    run(p,[b'c',b'a',b't',b'b',b'1',b' '],['c1','c1,ma','c1,ma,span'],n=4)
print('=== 3. scan in front of a pattern that can match nothing')
for p in ['(b)?','(a{0,4})$','(?:(?>(a)|a[^c]*)c)?']:
    run(p,[b'a',b'b',b'c'],['nullex'],n=5)
print('=== 4. backward search, today')
for p in ['(ab)$','(a)\\z']: run(p,[b'a',b'b',b'\n'],[],n=5)
print('=== 5. landmark walk in front of the VM')
for p in [r'(\d+)-(\d+)','(a+)b']: run(p,[b'1',b'-',b'a',b'b'],['lm','lm,ma'],n=4)
print('=== 6. a callout with a scan in front (function: pass; then: fail at odd positions)')
for v in (0,1):
    h.VETO=v; print('veto',v)
    run('(a+)(?C"pass")ab',[b'a',b'b',b'c'],['callout'],n=5,pc=not v,pcp=b'(a+)ab')
    run('(a|b)(?C"pass")c',[b'a',b'b',b'c'],['callout'],n=5,pc=not v,pcp=b'(a|b)c')
h.VETO=0
def g(p,mk,lifts,opts=(),ns=(10,14,18,22,26,30)):
    for l in lifts:
        x=Rx(p.encode(),l,opts)
        if not x.ok: print(p,l,x.err); continue
        o=[]
        for n in ns:
            t=mk(n); a=time.perf_counter(); r=x.find(t,0); d=time.perf_counter()-a
            o.append('%d:%s:%.2gms'%(n,'none' if r is None else r if r[0]=='ERR' else 'hit',d*1e3))
        print('  ',p,opts,l or 'today',st(x),'\n     ',' '.join(o)); sys.stdout.flush()
a=lambda n:b'a'*n
print('=== 2. widened scan, window search')
g('(?=([a-z]+)+@)a(?=(@))',a,['','c1,ma,span','c1,ma,span,c4'])
print('=== 7. K262 today'); g('^(?=([a-z]+)+@)a(?=(@))',a,['']); g('(?=([a-z]+)+@)a(?=(@))',a,[''])
print('=== 8. tie 12: a VM start table and the test, no scan in front')
g('(a)([a-z]+)+@\\1',a,['']); g('(a)([a-z]+)+@\\1',a,[''],('-fno-req-byte','-fno-req-run'))
print('=== 9. the start-search rows of the DFA in the loop of the VM')
for p in [r'(a)([b-z]+)\1',r'(["\x27])(?:(?!\1)[^\\]|\\.)*\1',r'(ab+)c\1',r'(foo|fob)\1']: run(p,[b'a',b'b',b'c',b'"',b'f'],['masks'],n=4)
print('=== 10. a split with a part the VM runs')
for p in ['^a|b$','^(a)|b$','^a|(b)$']: run(p,[b'a',b'b',b'\n'],['a4','a1,a4'],n=5)
