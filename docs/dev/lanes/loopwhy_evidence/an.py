import sys,collections,statistics as st,math
f=sys.argv[1];base=sys.argv[2] if len(sys.argv)>2 else 'O'
V=collections.defaultdict(list);H=collections.defaultdict(set)
for l in open(f):
    x=l.rstrip('\n').split('\t')
    if len(x)<14:continue
    i,a,k,t=x[:4];t=t.replace('.set','');H[i,t].add((x[5],x[6]));V[i,t,a].append((tuple(map(float,x[9:13])),int(k)))
print('answers differ',sum(len(h)>1 for h in H.values()),'cells',len(H))
M={k:(st.mean(min(z[0] for z,k in v if k%4==q) for q in {k%4 for z,k in v}),)+tuple(st.median(z[j] for z,_ in v) for j in(1,2,3)) for k,v in V.items()}
arms=[];[arms.append(k[2]) for k in M if k[2] not in arms]
T=['none','late','dense','near','freq','prose','log','source','records']
g=lambda x:math.exp(sum(map(math.log,x))/len(x)) if x else 0
I=sorted({k[0] for k in M})
for nm,ix in(('cycles',0),('instr',1),('jumps',2)):
    print('--',nm,'geomean over',base,'(n>1.05 / n<0.95)')
    for a in arms:
        if a==base:continue
        o=[]
        for t in T:
            r=[(M[i,t,a][ix]+1e-3)/(M[i,t,base][ix]+1e-3) for i in I if (i,t,a) in M and (i,t,base) in M]
            o.append('%s %.2f(%d/%d)'%(t,g(r),sum(x>1.05 for x in r),sum(x<.95 for x in r)))
        s=[M[i,'short',a][0]-M[i,'short',base][0] for i in I if (i,'short',a) in M]
        print('%-3s'%a,' '.join(o),'short %+.2f'%(st.median(s) if s else 0) if ix==0 else '')
print('-- jumps per byte on none (walk) and near, by arm')
for t in('none','near'):
    for a in arms:
        c=collections.Counter(round(M[i,t,a][2],1) for i in I if (i,t,a) in M);print(t,a,sorted(c.items())[:14])
