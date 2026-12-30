"""python3 verdict.py TIMES.out FRESH2.tsv FRESH.tsv | --selftest: loopwhy_rule.md part 2, second rule. Last line: VERDICT HOLDS|FAILS|VOID."""
import sys,collections,math
NAT=('prose','log','source','records');MADE=('none','late','dense','near','freq')
g=lambda x:math.exp(sum(map(math.log,x))/len(x)) if x else float('nan')
def judge(lines,names,rounds=None):
    V=collections.defaultdict(lambda:collections.defaultdict(list));H=collections.defaultdict(set);X={};flag=0;p=[]
    for l in lines:
        i,a,k,t,n,m,h,rep,fl,cy,ins,j,ms,ns=l.rstrip('\n').split('\t')[:14];t=t.replace('.set','');H[i,t].add((m,h));flag|=int(fl)
        V[i,t,a][int(k)//4%4].append(float(cy));X[i,t,a]=(float(ins),float(j),float(ms))
    M={k:sum(min(r) for r in v.values())/len(v) for k,v in V.items()}
    if any(len(v)!=4 for v in V.values()) or flag&1:return ['VERDICT VOID a placement is missing or a counter was shared']
    if any(len(h)>1 for h in H.values()):return ['VERDICT FAILS the arms give different matches']
    r=lambda i,t,a:M[i,t,a]/M[i,t,'O']
    for s in('fresh2','fresh','named'):
        I=sorted({k[0] for k in M if k[0].startswith(s+':')})
        c=[(i,t) for i in I for t in NAT+MADE if (i,t,'O') in M]
        nl=sorted(abs(math.log(r(i,t,'N'))) for i,t in c)
        if not c:continue
        null=math.exp(nl[min(len(nl)-1,int(.95*len(nl)))])-1;p.append('== %s: %d patterns, %d cells, null 95th percentile %.1f %%'%(s,len(I),len(c),100*null))
        for a in('Q','F'):
            m={t:g([r(i,t,a) for i,u in c if u==t]) for t in NAT+MADE if any(u==t for _,u in c)}
            na=[r(i,t,a) for i,t in c if t in NAT];ma=[r(i,t,a) for i,t in c if t in MADE]
            wn,wm=sum(x>1.1 for x in na)/max(1,len(na)),sum(x>1.1 for x in ma)/max(1,len(ma))
            ok=(max(m.values())<=1,g(na)<=.92 and m.get('none',9)<=.90,wn<=.02 and wm<=.05)
            p.append('  %s/today %s | natural %.3f | over 1.10: natural %.1f %%, made %.1f %% | marks %s'%(a,' '.join('%s %.3f'%x for x in m.items()),g(na),100*wn,100*wm,' '.join('yes' if x else 'NO' for x in ok)))
            sh=sorted(M[i,'short',a]-M[i,'short','O'] for i in I if (i,'short',a) in M);p.append('     short calls: median %+.1f cycles a call'%sh[len(sh)//2] if sh else '     no short calls')
            for x,i,t in sorted(((r(i,t,a),i,t) for i,t in c),reverse=True):
                if x>1.1 or s=='named':p.append('     %.2f %-8s %s  cycles %.2f to %.2f (null %.2f)  instructions/jumps/misses %.1f/%.2f/%.4f to %.1f/%.2f/%.4f'%(x,t,names.get(i.split(':')[1],i),M[i,t,'O'],M[i,t,a],M[i,t,'N'],*X[i,t,'O'],*X[i,t,a]))
            if s=='fresh2' and a=='Q':verdict='VOID the null is over 3 %%: %.1f'%(100*null) if null>.03 else 'HOLDS' if all(ok) else 'FAILS marks '+' '.join('123'[z] for z in range(3) if not ok[z])
    return p+['VERDICT '+verdict]
def selftest():
    def mk(q,n=1.0,slow=0,h='h'):
        L=[]
        for i in range(40):
            for t in NAT+MADE:
                for a,f in(('O',1),('N',n),('Q',1.3 if i<slow else q),('F',1)):
                    for k in range(16):L.append('\t'.join(map(str,('fresh2:%d'%i,a,k,t,1,1,h if a!='Q' else 'h',1,0,2*f+.001*(k%4),8,1,0,1))))
        return L
    T=[(mk(.8),'HOLDS'),(mk(.95),'FAILS marks 2'),(mk(.8,slow=4),'FAILS marks 3'),(mk(1.05),'FAILS marks 1 2'),(mk(.8,n=1.05),'VOID'),(mk(.8,h='x'),'FAILS the arms')]
    ok=[judge(l,{})[-1].startswith('VERDICT '+w) for l,w in T];print('verdict selftest',sum(ok),'of',len(ok));return not all(ok)
if __name__=='__main__':
    if sys.argv[1]=='--selftest':sys.exit(selftest())
    P={'d4':r'\b(\d{4})\b'}
    for f in sys.argv[2:]:P.update((l.split('\t')[0],l.rstrip('\n').split('\t')[3]) for l in open(f,encoding='latin-1'))
    print('\n'.join(judge(open(sys.argv[1]),P)))
