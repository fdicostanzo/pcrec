"""verdict3.py: the timing verdict table of look_locate.md rev 3, first match, and its drill. A cell: (kind, O, N, mO, mN, same, ratio, counted, equal).
kind real | random | crafted | pop. O, N: percent of the file in the set searched before / after; mO, mN: that set's bytes (1 or 2). counted: the ratio by instruction counts."""
BAND=1.05
def klass(O,N,mO,mN,same):
    if same: return 'same'
    if mN>mO: return 'pair'
    if N>O: return 'new-dense' if N>=5 else 'commoner'
    return 'old-dense' if O>=5 and N<=O/10 else 'rarer'
def verdict(cells,noise=True):
    k=[(c,klass(*c[1:6])) for c in cells]; lose=lambda c:c[6]>BAND
    if not all(c[8] for c in cells): return '1 STOP answer'
    if not noise: return '2 none: noise'
    if not {'old-dense','new-dense'}<={q for _,q in k} or not {'real','random','pop'}<={c[0] for c in cells}: return '3 none: a class is missing'
    if any(lose(c) and (q in('rarer','old-dense') or q=='same' and c[0]!='crafted') for c,q in k): return '4 STOP unexplained loss'
    od=[c for c,q in k if q=='old-dense']
    if 2*sum(c[6]<=.2 for c in od)<len(od): return '5 STOP no large gain'
    p=1.; pop=[c for c in cells if c[0]=='pop']
    for c in pop: p*=c[6]**(1/len(pop))
    if p>.95: return '6 STOP no gain over the population'
    if any(lose(c) and c[6]>1.5*c[7] for c in cells): return '7 OWNER a loss larger than counted'
    return '8 GO'
if __name__=='__main__':
    ok=[('real',6,.1,1,1,0,.1,.1,1),('pop',1,.5,1,1,0,.6,.6,1),('random',.4,.4,1,1,0,1,1,1),('crafted',0,50,1,1,0,200,197,1)]
    D=[('8',ok,{}),('1',ok[:3]+[('crafted',0,50,1,1,0,200,197,0)],{}),('2',ok,{'noise':False}),('3',ok[1:],{}),('3',ok[:2]+ok[3:],{}),('3',ok[:1]+ok[2:],{}),('3',ok[:3],{}),
     ('4',ok+[('real',2,1,1,1,0,1.2,1.2,1)],{}),('4',ok+[('real',2,2,1,1,1,1.1,1,1)],{}),('4',ok+[('pop',2,1,1,1,0,1.06,1,1)],{}),
     ('8',ok+[('crafted',6,6,1,1,1,1.14,1.14,1)],{}),('7',ok+[('crafted',6,6,1,1,1,1.8,1.14,1)],{}),
     ('8',ok+[('real',2.5,2.4,1,2,0,1.65,1.65,1)],{}),('7',ok+[('real',2.5,2.4,1,2,0,2.6,1.65,1)],{}),('8',ok+[('pop',1,.5,1,1,0,.3,.3,1)]*4+[('pop',.5,4.5,1,2,0,8.1,8.1,1)],{}),
     ('4',ok+[('real',4.8,1.2,2,1,0,1.2,1.2,1)],{}),('7',ok+[('real',.75,.76,1,1,0,500,1.1,1)],{}),('8',ok+[('real',.7,8.75,1,1,0,5,3.41,1)],{}),('7',ok+[('real',.7,8.75,1,1,0,5.2,3.41,1)],{}),
     ('7',ok+[('real',.4,.5,1,1,0,1.06,.6,1)],{}),('5',[('real',6,.1,1,1,0,.5,.1,1)]+ok[1:],{}),('6',ok+[('pop',1,2,1,1,0,90,90,1)],{})]
    bad=[(w,verdict(c,**a)) for w,c,a in D if verdict(c,**a)[0]!=w]; print('drill: %d outcomes, rows reached %s, wrong %s'%(len(D),sorted({w for w,_,_ in D}),bad))
