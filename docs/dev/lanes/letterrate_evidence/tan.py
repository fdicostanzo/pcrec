import json,collections,statistics as st
S='/var/tmp/pcrec-pcrec/scratch/letterrate'
sel=json.load(open(S+'/tm_sel.json'))
D=collections.defaultdict(list)
for l in open(S+'/times.tsv'):
    n,k,t,m,a,b,w=l.split();D[(int(n),int(t))].append((int(m),float(a),float(b),float(w)))
print('| # | pattern | row detail | rate ratio today/walk | text | matches | today ns | walk ns | walk/today | null |')
print('|---|---|---|---|---|---|---|---|---|---|')
allr=[]
for (n,t),v in sorted(D.items()):
    p,fl,why,ratio,cf=sel[n]
    a=st.mean(x[1] for x in v);b=st.mean(x[2] for x in v);w=st.mean(x[3] for x in v)
    allr.append((n,t,w/a,b/a))
    ps=p if len(p)<40 else p[:37]+'...'
    print('| %d | `%s` | %s | %.1f | %s | %d | %.0f | %.0f | %.2f | %.2f |'%(n+1,ps.replace('|','\\|'),why.split('/')[1],ratio,['prose','log'][t],v[0][0],a,w,w/a,b/a))
import sys
for t in (0,1):
    for name,rng in (('top20',range(20)),('low6',range(20,26))):
        x=[r[2] for r in allr if r[1]==t and r[0] in rng]
        print('SUM',['prose','log'][t],name,'faster(<0.9)',sum(v<0.9 for v in x),'same',sum(0.9<=v<=1.1 for v in x),'slower',sum(v>1.1 for v in x),'median %.2f'%st.median(x),file=sys.stderr)
print('null range',min(r[3] for r in allr),max(r[3] for r in allr),file=sys.stderr)
