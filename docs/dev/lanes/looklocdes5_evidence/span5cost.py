"""SPAN rev 5 (row 8 asks the kit) against today with KEEP and PAIR on both sides: generated lookbehinds, [=:] ones, corpus movers and everyday ones on files, by line, crafted; answers; growth"""
import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes5'); sys.dont_write_bytecode=True
from lab5 import *
F={'english':'a_english','csource':'a_csource','weblog':'a_apache','synthlog':'d_synthlog','json':'json','keyvalue':'s_byte_keyvalue','randprint':'s_byte_randprint'}
def cells(A,B,c,P,F_,drv='fa.c'):
    with ThreadPool(4) as t: return t.map(lambda x:(x[0],x[1],cost(A,c,x[0],T+F[x[1]],drv),cost(B,c,x[0],T+F[x[1]],drv)),[(p,f) for p in P for f in F_],2)
def show(l,Q,F_):
    print(l,'patterns',len({b(q[0]) for q in Q}),'answers differ',sum(q[2][1]!=q[3][1] for q in Q))
    for f in list(F_)+['ALL']:
        r=sorted(((rat(q[3][0],q[2][0]),q[0],q[2][0],q[3][0]) for q in Q if f in(q[1],'ALL')),key=lambda x:x[0]); print('   %-10s cells %d faster %d slower %d mean x%.3f worst x%.2f %r'%(f,len(r),sum(x[0]<.95 for x in r),sum(x[0]>1.05 for x in r),gm([x[0] for x in r]),r[-1][0],r[-1][1]),flush=True)
L=['(?<=key=)','(?<=id=)','(?<=item=)','(?<=ref=)','(?<=qz)','(?<=te=)','(?<=e_)','(?<=[ab]c)','(?<=é)','(?<=(?i:k)=)','(?<=user: )','(?<=")','(?<==)']
HH=['','on','[;#]up','(?i:q)e','[0-9]','(?i:t)e']; MM=['[a-z ]*','.*','[^\\n]*','[^,]*','(\\w)\\1']; TT=[',','d','k','"',' *;','']
P=[a+b_+m+t for a in L for b_ in HH for m in MM for t in TT]
G=[l+h+m for l in('(?<=[=:] )','(?<=[ab]c)','(?<=[;#])','(?<=[<>]=)','(?<=[xq])','(?<=(?i:k)=)','(?<=[-+]q)','(?<=key[=:])') for h in('host','on','[0-9]','(?i:q)e','x','the ') for m in('','[a-z ]*,','\\d+')]
EV=['(?<=status=)failed','(?<=key=)[a-z]+','(?<=item )done','(?<=Content-Length: )\\d','(?<=user=)root','(?<=price: )\\d+','(?<=@)\\w+','(?<=foo)bar','(?<=")error','(?<=\\$)\\d+','(?<=id=)[0-9]+','(?<=: )true','(?<=, )and','(?<=<b>)[^<]+','(?<=level=)warn']
M=pickle.load(open(D+'mv.pkl','rb')); six=[f for f in F if f!='randprint']
for c in('byte','ub'):
    m1=movers('PK','SK',c,P); print('##',c,'generated',len(P),'SPAN moves',len(m1),'over P (no KEEP)',len(movers('P','SK',c,P)),'SK differs from OLD',len(movers('OLD','SK',c,P)),'S4 differs from SK',len(movers('SK','S4',c,P)))
    print('   today-with-PAIR tests a byte that SPAN+KEEP does not: ',[p for p in m1 if set(st(comp('PK',c,p))['mc'])-set(st(comp('SK',c,p))['mc']) and st(comp('PK',c,p))['why']=='emitted' and st(comp('SK',c,p))['why']!='emitted'][:5])
    s0=random.Random(3).sample(movers('P','SN',c,P),60); s1=random.Random(5).sample(m1,60)
    show('generated, rev 4 sample, SK over P (today has no KEEP)',cells('P','SK',c,s0,six),six); show('generated, fresh sample, SK over PK',cells('PK','SK',c,s1,six),six)
    g1=movers('PK','SK',c,G); g4=movers('SK','S4',c,G); print('##',c,'144: SPAN moves',len(g1),'; the condition gives back',len(g4),g4,'of them now today\'s C',sum(comp('PK',c,p)[1]==comp('SK',c,p)[1] for p in g4))
    show('rev 4 text over rev 5 on those',cells('SK','S4',c,g4,six),six)
    e=M[c,'PK','SK']+EV; show('corpus movers + 15 everyday, SK over PK',cells('PK','SK',c,e,F),F); show('  the same, line by line',cells('PK','SK',c,e,F,'fl.c'),F)
    A=(M[c,'PK','SK']+random.Random(7).sample(m1,120)+[p for p in g1][:60]+EV)
    with ThreadPool(4) as t: Q=t.map(lambda p:(p,ans('SK',c,p,200)),A,2)
    ok=[q for q in Q if q[1].startswith('rc=0')]; print('##',c,'answers',len(Q),'ok',len(ok),'cells',sum(int(q[1].split()[1]) for q in ok),'hits',sum(int(q[1].split()[2]) for q in ok),[ (p,a[:60]) for p,a in Q if not a.startswith('rc=0')][:6],flush=True)
