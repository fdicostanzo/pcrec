import gzip,collections,statistics as st,sys
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/loopwhy/tm')
S='/var/tmp/pcrec-pcrec/scratch/loopwhy/'
R={}
for l in open(S+'tm/u2time_pop.tsv',encoding='latin-1'):
    f=l.rstrip('\n').split('\t');R[f[0]]=f
V=collections.defaultdict(list)
for l in gzip.open(S+'u2time_result.tsv.gz','rt'):
    f=l.rstrip('\n').split('\t')
    if f[1]!='gcc-15.2.0-O2':continue
    V[f[3],f[5].replace('.set',''),f[4]].append((float(f[11]),float(f[12]),float(f[13]),float(f[14])))
M={k:tuple(st.median(z) for z in zip(*v)) for k,v in V.items()}
# none text: per walk byte cost
c=collections.Counter()
for (i,t,a),v in sorted(M.items()):
    if t=='none' and a=='OLD':
        n=M[i,t,'NEW']
        c[round(v[2],1),round(n[2],1)]+=1
print('walk byte taken OLD,NEW',c.most_common())
c=collections.Counter()
for (i,t,a),v in sorted(M.items()):
    if t=='near' and a=='OLD':
        n=M[i,t,'NEW']; c[round(v[2],2),round(n[2],2),round(v[0],1),round(n[0],1)]+=1
print('near',c.most_common(40))
# split by OLD walk jumps
import math
g=lambda x: math.exp(sum(map(math.log,x))/len(x)) if x else 0
cl={i:round(M[i,'none','OLD'][2]) for (i,t,a) in M if t=='none' and a=='OLD'}
for k in sorted(set(cl.values())):
    I=[i for i in cl if cl[i]==k]
    print('OLD taken/walk byte',k,'n',len(I),{t:(round(g([M[i,t,'NEW'][0]/M[i,t,'OLD'][0] for i in I if (i,t,'OLD') in M]),3),sum(M[i,t,'NEW'][0]/M[i,t,'OLD'][0]>1.03 for i in I if (i,t,'OLD') in M)) for t in('none','late','dense','near','freq','prose','log','source','records')})
    print('   ',[R[i][-1] for i in I if i in R][:40])
