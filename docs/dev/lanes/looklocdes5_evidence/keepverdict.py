"""KEEP's verdict table (look_locate.md rev 5), first match, and its drill. A cell: (kind, before, after, counted ratio, equal). kind cure | real | dense | pop; before/after in the same unit.
Row 5's fixed figures are the ones the owner is shown: x1.6 on a real file, x1.3 on dense text, each with its rounding (1.65, 1.35)."""
import math
SHOWN={'real':1.65,'pop':1.65,'dense':1.35}
def verdict(cells,noise=True):
    if not all(c[4] for c in cells): return '1 STOP answer'
    if not noise: return '2 none: noise'
    if not {'cure','real','dense','pop'}<={c[0] for c in cells}: return '3 none: a kind is missing'
    r=lambda c:c[2]/c[1]
    if any(c[0]=='cure' and r(c)>math.sqrt(c[3]) for c in cells): return '4 STOP no cure'          # half of the counted gain, on the log scale
    p=[r(c) for c in cells if c[0]=='pop']
    if math.exp(sum(map(math.log,p))/len(p))>1.03: return '5 STOP the population pays'
    if any(c[0]!='cure' and r(c)>1.05 and (r(c)>1.5*c[3] or r(c)>SHOWN[c[0]]) for c in cells): return '6 OWNER a loss larger than shown'
    return '7 GO'
NAMED=[('cure',15.0,.094,.0063,1),('cure',1,.23,.23,1),('cure',3067,.02,.00001,1),('real',1,1.62,1.62,1),('real',1,1,1,1),('real',1,1,1,1),('real',1,1.05,1.05,1),('real',1,1.04,1.04,1),('dense',1,1.08,1.08,1),('dense',1,1.12,1.12,1),('pop',1,1.005,1.005,1)]
if __name__=='__main__':
    rep=lambda i,c:NAMED[:i]+[c]+NAMED[i+1:]
    X=[('7',NAMED,{}),('1',rep(4,('real',1,1,1,0)),{}),('2',NAMED,{'noise':False}),('3',[c for c in NAMED if c[0]!='pop'],{}),('3',[c for c in NAMED if c[0]!='dense'],{}),('3',NAMED[3:],{}),('3',[c for c in NAMED if c[0]!='real'],{}),
     ('4',rep(0,('cure',15,15,.0063,1)),{}),('4',rep(1,('cure',1,.6,.23,1)),{}),('7',rep(1,('cure',1,.4,.23,1)),{}),('5',rep(10,('pop',1,1.04,1.005,1)),{}),('5',NAMED+[('pop',1,1.2,1.005,1)],{}),
     ('6',rep(3,('real',1,1.7,1.62,1)),{}),('7',rep(3,('real',1,1.64,1.62,1)),{}),('6',rep(8,('dense',1,1.4,1.08,1)),{}),('7',rep(8,('dense',1,1.3,1.08,1)),{}),('6',rep(4,('real',1,1.55,1,1)),{}),('6',NAMED+[('pop',1,1.7,1.26,1)]+[('pop',1,.9,1,1)]*9,{}),('7',rep(6,('real',1,.5,1.05,1)),{})]
    bad=[(w,verdict(c,**a)) for w,c,a in X if verdict(c,**a)[0]!=w]; print('drill: %d outcomes, rows reached %s, wrong %s; the counts give: %s'%(len(X),sorted({w for w,_,_ in X}),bad,verdict(NAMED)))
