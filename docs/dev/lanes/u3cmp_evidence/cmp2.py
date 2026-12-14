import collections,sys
D='/home/pcrec/projects/pcrec/worktrees/u3cmp/docs/dev/lanes/'
S='/var/tmp/pcrec-pcrec/scratch/u3cmp/'
def load(f,skip=True):
    d={}
    for l in open(f,encoding='latin1'):
        p=l.rstrip('\n').split('\t')
        if p[0]=='pattern_esc':continue
        d[tuple(p[:3])]=p[3:]
    return d
pred=load(D+'u3s0a_out/predictions.tsv'); tup=load(D+'u3s0a_inputs/tuples.tsv')
obs=load(S+'obs4a.tsv'); base=load(S+'obsbase.tsv')
# base vs bundle
bd=sum(1 for k in tup if (tup[k][0],tup[k][1])!=(base[k][0],base[k][1]) or (tup[k][0]=='refused' and tup[k][2].strip().rstrip('|').strip()[:380]!=base[k][2].strip().rstrip('|').strip()[:380]))
print('base-binary vs bundle today differ:',bd)
def n(x): return x.strip().rstrip('|').strip()
rows=[]
for k in pred:
    pc=pred[k][0]; t=base[k]; o=obs[k]
    b=(t[0],t[1]); a=(o[0],o[1]); 
    if t[0]=='refused': 
        txt_changed = n(t[2])!=n(o[2]) if o[0]=='refused' else None
    else: txt_changed=None
    if o[0]=='refused': kind='refused'
    else: kind=a
    moved = (b!=a) or bool(txt_changed)
    rows.append((k,pc,b,a,txt_changed,t,o))
cnt=collections.Counter()
for k,pc,b,a,tc,t,o in rows:
    if a[0]!='refused' and t[0]!='refused': tr=('%s/%s'%b,'%s/%s'%a)
    elif t[0]=='refused' and o[0]=='refused': tr=('refused','refused-text-%s'%('changed' if tc else 'same'))
    else: tr=(t[0],o[0])
    cnt[(k[2],k[1],pc,tr)]+=1
with open(S+'trans.txt','w') as f:
    for key in sorted(cnt): f.write('%s\t%s\t%s\t%d\t%s -> %s\n'%(key[0] or '(default)',key[1],key[2],cnt[key],key[3][0],key[3][1]))
