import statistics as S
from collections import defaultdict as D
B='/var/tmp/pcrec-pcrec/scratch/r70time/'
src={}
for l in open('/home/pcrec/projects/pcrec/worktrees/r70/docs/dev/lanes/r70_evidence/time/pop.tsv'):
    c=l.rstrip('\n').split('\t'); src[c[0]]=(c[1],c[-1])
for leg in ('gcc','clang'):
    v=D(list)
    for l in open(B+leg+'/times.tsv'):
        c=l.rstrip('\n').split('\t')
        v[(c[0],c[2],c[4])].append(float(c[5]))
    cls={}
    for l in open(B+'reading.txt'):
        c=l.split()
        if len(c)>9 and c[0] in('LOSS','UNDECIDED') and c[1]==leg: cls[(c[2],c[3])]=(c[0],float(c[5]),float(c[9]))
    by=D(list)
    for (r,t,a),x in v.items():
        if a=='ta': by[t].append(S.median(v[(r,t,'tn')])/S.median(x))
    print('==',leg,'ratio new/old: text cells p10 median p90 | losses, worst cyc/byte, ratio, row')
    for t,q in sorted(by.items()):
        q.sort(); L=[(b[2]-b[1],b[2]/b[1],k[0]) for k,b in cls.items() if b[0]=='LOSS' and k[1]==t]
        print(f'{t:8s} {len(q):4d} {q[len(q)//10]:.3f} {S.median(q):.3f} {q[9*len(q)//10]:.3f} | {len(L)}', '%.2f x%.3f %s'%max(L) if L else '')
    if leg=='gcc':
        rows=D(list)
        for k,b in cls.items():
            if b[0]=='LOSS': rows[k[0]].append(k[1])
        for r,t in sorted(rows.items()): print('  ',r,src[r][0],src[r][1][:70],','.join(t))
