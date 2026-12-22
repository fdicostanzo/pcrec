"""realsum.py: SPAN on real files, rev 2's movers (spanreg_*.tsv less the two patterns row 8's second half gives back)."""
import statistics as st,sys,ast; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; sys.path.insert(0,X); sys.dont_write_bytecode=True
import spanreg as S; G=("b'(?:(?<=xw)a|(?<=yw)b)cd'","b'(?<=ab|xyz)c'"); memo={}
def moves(c,p):
    if (c,p) not in memo:
        q=ast.literal_eval(p) if p[:2] in("b'",'b"') else p; memo[c,p]=S.exe(X+'N/build/pcrec',q,c)[1][:1]!=S.exe(X+'S4/build/pcrec',q,c)[1][:1]
    return memo[c,p]
for c in('byte','uflat','u30'):
    R=[l.rstrip('\n').split('\t') for l in open(X+'spanreg_%s.tsv'%c)]; R=[r for r in R if float(r[5])>.001 and r[1] not in G]; tot={}
    for mv in(True,False):
        for k in('mover','everyday'):
            for t in dict.fromkeys(r[2] for r in R):
                q=[(float(r[6])/float(r[5]),r[1],float(r[6])-float(r[5])) for r in R if r[0]==k and r[2]==t and moves(c,r[1])==mv]; v=[x[0] for x in q]
                if not v: continue
                w=max(q); print('%-5s %-9s %-10s %-9s n %2d gain %2d even %2d lose %2d (small %2d) mean x%.2f worst x%.2f %s'%(c,k,'byte moves' if mv else 'same byte',t,len(v),sum(x<.95 for x in v),sum(.95<=x<=1.05 for x in v),sum(x>1.05 for x in v),sum(x[0]>1.05 and x[2]<.1 for x in q),st.geometric_mean(v),w[0],w[1]))
