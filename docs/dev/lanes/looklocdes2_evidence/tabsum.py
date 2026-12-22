"""tabsum.py: tables_rule.txt's report from tab_*.tsv; step 0 against the bench's records (six/cmp.py's loader)."""
import sys,os,statistics as st; X=os.environ.get('LL2','/var/tmp/pcrec-pcrec/scratch/looklocdes2/')
rd=lambda g:[l.rstrip('\n').split('\t') for l in open(X+'tab_%s.tsv'%g)]
def cls(n,v): r=v/n; k='L' if r>1.05 else 'G' if r<.95 else 'e'; return k.lower() if k!='e' and abs(v-n)<.10 else k
def gm(v): return st.geometric_mean(v)
def show(name,rows,worst=4):
    out=[]
    for i,a in ((7,'a'),(8,'b'),(9,'c')):
        c=[(float(r[i])/float(r[6]),cls(float(r[6]),float(r[i])),r) for r in rows]
        n=lambda k:sum(x[1]==k for x in c); v=[x[0] for x in c]
        moved=sum(r[i-4+0]!=r[2] for r in rows)
        out.append((n('L'),gm(v)))
        w=sorted(c,key=lambda x:-x[0])[:worst]
        print('%-9s %s cells %3d byte moves %3d | loses %2d (+%d small) even %2d gains %2d (+%d small) | median %.2f geomean %.2f worst x%.2f best x%.2f'%(name,a,len(c),moved,n('L'),n('l'),n('e'),n('G'),n('g'),st.median(v),gm(v),max(v),min(v)),'HARMS' if len(rows)==20 and n('L')*4>20 else '')
        if worst: print('            worst:','; '.join('%s [%s] x%.2f %s->%s'%(x[2][0][:40],x[2][1],x[0],x[2][2],x[2][i-4]) for x in w if x[0]>1.05))
    (la,ga),(lb,gb),_=out; print('            between a and b:', 'a' if la<lb and ga<gb*.98 else 'b' if lb<la and gb<ga*.98 else 'mixed' if (la,round(ga,2))!=(lb,round(gb,2)) else 'same')
if __name__=='__main__':
    sys.dont_write_bytecode=True; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/mgr/six'); from cmp import load,A
    b=load('utf8@0.1/'+A); s=load('utf8@0.1/'+A+'-an-u8g2s30'); rows=rd('bench'); ag=0; tot=0
    inv={}; [inv.setdefault(v,k) for k,v in b[3].items()]
    d=lambda q:1 if q>1.05 else -1 if q<.95 else 0
    keep=[]
    for p in dict.fromkeys(r[0] for r in rows):
        k=inv.get(p); 
        if k is None: continue
        k=(k,'plain')
        if b[4][k][0]==s[4][k][0]: continue
        ks=[x for x in b[5] if x[:2]==k and x[3][:5]=='large']; T=gm([s[5][x]/b[5][x] for x in ks]); R=[r for r in rows if r[0]==p]; keep+=R
        C=gm([float(r[7])/float(r[6]) for r in R]); B=gm([float(r[8])/float(r[6]) for r in R]); ok=d(T)==d(C); ag+=ok; tot+=1
        per=sum(d(s[5][x]/b[5][x])==d(float(next(r for r in R if 't-'+r[1]==x[2])[7])/float(next(r for r in R if 't-'+r[1]==x[2])[6])) for x in ks)
        print('%-22s bench a/none %.2f  counts a/none %.2f %s (texts agreeing %d/7)  b/none %.2f'%(p[:22],T,C,'' if ok else 'DISAGREES',per,B))
    print('step 0:',ag,'of',tot,'distinct patterns agree'); show('bench',keep,8)
    for g in ['v15']+'th he ru el ar hi ja ko emoji ruci elci'.split(): show(g,rd(g))
    a=rd('asc'); w=a[:60]; c=[r for r in a[60:] if float(r[6])>=.01]; print('corpus cells under 0.01 instructions a byte in every arm, left out:',sum(float(r[6])<.01 for r in a[60:]),'one arm above:',sum(float(r[6])<.01<=max(float(r[7]),float(r[8])) for r in a[60:]))
    show('asc words',w); show('asc corpus',c)
    for t in ('english','apache','csource'): show(t,[r for r in w+c if r[1]==t],3)
    show('nine scripts',[r for g in 'th he ru el ar hi ja ko emoji'.split() for r in rd(g)],0)
