import csv,statistics as st
R='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/'
src=open(R+'evidence/drill.py').read().split('\nD=[')[0].replace('os.path.dirname(os.path.abspath(__file__))',repr(R+'evidence'))
exec(src);EV='/var/tmp/pcrec-pcrec/scratch/crit-tagdesign2/'
def show(w,*a):v,n=rule(*a);print('%-10s'%v,w,'|','; '.join(n)[:170])
setnull=lambda xs:lambda c:c.__setitem__('null',dict(zip(c['null'],xs)))
print('-- thresholds')
RG=('dense','record','sparse','none','long4K','long64K','separators')
flat=lambda x,n:{r:cell({'p%d'%i:((1.0 if r=='none' else x),True) for i in range(n)},n=n) for r in RG}
for x_ in(.80,.801):show('20 large, all at %s'%x_,flat(x_,20),True,())
show('one at 1.044',G(dense=put('p3',1.044)),True,());show('one at 1.045',G(dense=put('p3',1.045)),True,())
show('10 patterns, all at 1.04, large',flat(1.04,10),True,());show('9 patterns all at 1.04',flat(1.04,9),True,())
print('-- no gain at all, fewer than 10 left after size')
show('12 patterns, 3 past the size limit, the other 9 at 1.04 everywhere',flat(1.04,12),True,('p0','p1','p2'))
g=flat(1.04,12)
for r in RG:
    for p in('p0','p1','p2'):g[r]['tag'][p]=(None,False)
show('12 patterns, today gives up on 3, the other 9 at 1.04',g,True,())
g=G()
for r in('long4K','long64K','separators'):g[r]={'null':{'p%d'%i:1.0 for i in range(9)},'tag':{'p%d'%i:(1.04,True) for i in range(9)}}
show('long and separator regimes hold 9 patterns, all at 1.04',g,True,())
print('-- control clause: floor 1.058, TODAY2 middle 0.996: 0.996*1.06=1.0558 is not over the floor, so by the text it does not read slower -> UNDECIDED')
xs=[.996]*18+[1.058,1.058];show('text says UNDECIDED',G(dense=setnull(xs)),True,())
print('-- a regime of one pattern whose own second TODAY arm is 1.2 % off')
g=G();g['separators']={'null':{'p0':1.012},'tag':{'p0':(.5,False)}};show('separators holds one pattern',g,True,())
print('-- undecided beside a loss')
show('a noisy regime and one pattern 1.3 elsewhere',G(none=noisy,dense=put('p3',1.3)),True,())
show('noisy only where nothing matches',G(none=noisy),True,())
show('5 of 20 too large',G(),True,tuple('p%d'%i for i in range(5)));show('6 of 20',G(),True,tuple('p%d'%i for i in range(6)))
# the design's own expected outcome
FEW={'kv','comma-2','nested-ab','kv-loop','loops-3','py-trace','userpass'}
def big(b,sparse=None,drop=()):
    s=src;rows=lambda f:[r for r in csv.reader(open(EV+'evidence/instr_%s.txt'%f),delimiter='\t',quoting=csv.QUOTE_NONE)][1:]
    x=lambda r:(lambda v:(v+(1-v)*b if v<1 else v))(float(r[6]));few=lambda n:any(n==k or n.startswith(k+',') for k in FEW) or n.startswith('words \\s')
    g={}
    for reg,f in(('dense','findall'),('record','record'),('none','none')):g[reg]={r[0]:x(r) for r in rows(f) if not few(r[0]) and(reg!='none' or r[1]=='0')}
    for r in rows('long'):
        if few(r[0]):continue
        g.setdefault('separators' if 'only commas' in r[0] else 'long4K' if r[0].endswith(' 4K') else 'long64K',{})[r[0]]=None if 'gives up' in r[-1] else x(r)
    for d in drop:g={k:{p:y for p,y in v.items() if d not in p} for k,v in g.items()}
    if sparse:g['sparse']={'p%d'%i:sparse for i in range(18)}
    return {k:{'null':{p:1.0 for p in v},'tag':{p:(y,True) for p,y in v.items()}} for k,v in g.items() if v}
print('-- the large patterns, this study\'s counts')
for b in(0,1/3,.47):
    g=big(b);show('give back %.2f'%b,g,True,());print('   ',{k:(len([1 for x in v['tag'].values() if x[0]]),round(st.median(x[0] for x in v['tag'].values() if x[0]),2)) for k,v in g.items()})
show('+ one match in 4 KB of prose at 0.75',big(0,.75),True,());show('+ the same at 0.85',big(0,.85),True,())
show('the comma-only and words-12 texts taken away',big(1/3,None,('only commas','words \\W 12')),True,())
print('-- with the counted regime: one match in 4 KB of prose (sparse_run.txt)')
S={l.split('\t')[0]:float(l.split('\t')[4])/float(l.split('\t')[2]) for l in open(EV+'page/sparse_run.txt') if l.count('\t')>5}
for only1 in(1,0):
    K={k:v for k,v in S.items() if not only1 or k not in('comma-8-class','csv-quoted','words-16')}
    for b in(0,1/3):
        g=big(b);g['sparse']={'null':{k:1.0 for k in K},'tag':{k:(v+(1-v)*b,True) for k,v in K.items()}};show('%d patterns, middle %.3f, give back %.2f'%(len(K),st.median(x for x,_ in g['sparse']['tag'].values()),b),g,True,())
