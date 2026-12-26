"""counts.py: the counted ratios of build.py by kind and group, and the medians of ordinary text (counts.txt is its output)."""
import csv,collections,statistics as st
S='/var/tmp/pcrec-pcrec/scratch/carettime/b.cells.tsv'
C=[l.rstrip('\n').split('\t') for l in open(S)]
print(len(C),collections.Counter((c[1],c[13]) for c in C));print(collections.Counter(c[6] for c in C))
for c in C:
    if c[13] in('WRONG','lost','still-moved'):print(c)
G=collections.defaultdict(list)
for c in C:
    if c[13] in('ok','long'):
        G[(c[7] or c[6]) if c[1]!='made' or c[6]!='x' else '',c[2],c[5],c[1]].append((int(c[12])/max(1,int(c[11])),c[3],c[8],c[11],c[12],c[14][:60]))
for k,v in sorted(G.items()):
    v.sort(reverse=True);print(k,len(v),'med %.2f'%st.median(x[0] for x in v),' | '.join('%.2f %s m%s %s->%s %s'%x for x in v[:2]))
tot=sum((min(int(c[11]),1e9)*2+min(int(c[12]),1e9)) for c in C if c[13]=='ok');print('one pass of all arms, G instr',tot/1e9)
for e in('byte','utf8'):
    for t in('spec','source','log'):
        for n in(4096,65536):
            v=[int(c[12])/int(c[11]) for c in C if c[1]=='listed' and c[2]==e and c[3]=='ord-%s.%d'%(t,n) and c[5]=='A' and c[13]!='WRONG' and c[11]];print(e,t,n,len(v),'%.3f'%st.median(v),'%.2f'%max(v))
