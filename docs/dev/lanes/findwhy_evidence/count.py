# the wide count for the report: instructions, walk patterns, per regime, by pattern (natural = geomean of 4)
import collections,math,statistics as st,re
D='/var/tmp/pcrec-pcrec/scratch/findwhy/'
man={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open(D+'o/man.tsv')};R={};pop={l.split('\t')[0]:l.rstrip('\n').split('\t') for l in open('/home/pcrec/projects/pcrec/worktrees/findwhy/docs/dev/lanes/findwhy_evidence/pop.tsv')}
for l in open(D+'count.tsv'):
    f=l.rstrip('\n').split('\t');R[f[1],f[3],f[2]]=float(f[10])
N=('prose','log','csrc','csv');gm=lambda x:math.exp(sum(map(math.log,x))/len(x))
def rat(i,g,a,b):
    x=[R[i,t,a]/R[i,t,b] for t in(N if g=='natural' else(g,)) if (i,t,a) in R and (i,t,b) in R];return gm(x) if x else None
S={i:sum(map(int,pop[i][14:16])) or 1 for i in man if i in pop}
for s in('walk','pair','horspool','memchr','other'):
    I=[i for i in man if man[i][1]==s];print('==',s,'searches',len(I),'patterns',sum(int(pop[i][14])+int(pop[i][15]) for i in I),'with groups today on the walk',sum(pop[i][6]=='unanchored' for i in I))
    for g in('none','late','dense','near')+N+('natural',):
        for a,b in((('K','D'),('M','D')) if s=='walk' else (('K','D'),)):
            x=[r for i in I if (r:=rat(i,g,a,b))]
            print('  %-8s %s/%s n %d mean %.2f median %.2f slower(>1.05) %d faster(<.95) %d worst %.2f'%(g,a,b,len(x),gm(x),st.median(x),sum(v>1.05 for v in x),sum(v<.95 for v in x),max(x)))
print('by compares in the stop test, K/D none and natural, S/K, M/K none')
W=[i for i in man if man[i][1]=='walk'];b=collections.defaultdict(list)
for i in W:n=int(man[i][2]);b[n if n<5 else '5-8' if n<9 else '9+'].append(i)
for k in sorted(b,key=str):print(k,len(b[k]),*['%s %.2f'%(n,gm([rat(i,g,x,y) for i in b[k]])) for n,g,x,y in(('K/D none','none','K','D'),('S/D','none','S','D'),('M/D','none','M','D'),('K/D nat','natural','K','D'),('M/D nat','natural','M','D'))])
e=lambda i:pop[i][11]
