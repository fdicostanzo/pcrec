import csv,sys,statistics as st,collections as C
O,pop,rd=sys.argv[1:4]; P={r['id']:r for r in csv.DictReader(open(pop),delimiter='\t',quoting=csv.QUOTE_NONE)}
fresh=lambda r:P[r]['src'].startswith('fresh71'); M={}
for cc in('gcc','clang'):
    d=C.defaultdict(list)
    for l in open(f'{O}/{cc}/times.tsv'):
        v=l.rstrip('\n').split('\t'); d[v[0],v[2],v[4]].append(float(v[5]))
    m=M[cc]={k:st.median(x) for k,x in d.items()}; R=C.defaultdict(list)
    for (r,t,a) in m:
        if a=='tn': R[t].append(m[r,t,'tn']/m[r,t,'ta'])
    print(cc,' '.join(f'{t}:{len(x)}/{st.median(x):.2f}/max{max(x):.2f}' for t,x in sorted(R.items())))
L=[l.split() for l in open(rd) if l.startswith('LOSS')]
for cc in('gcc','clang'):
    for nm,X in(('all',[l for l in L if l[1]==cc]),('valid text',[l for l in L if l[1]==cc and 'VOID' not in l])):
        if X: s=sorted(float(l[9])/float(l[5]) for l in X); print(cc,nm,'losses',len(X),dict(C.Counter(l[3] for l in X)),'rows',len({l[2] for l in X}),'patterns',len({P[l[2]]['pattern_esc'] for l in X}),f'ratio median {st.median(s):.2f} max {s[-1]:.2f}')
for l in sorted((l for l in L if l[1]=='gcc'),key=lambda l:-float(l[9])/float(l[5])):
    a,n=float(l[5]),float(l[9]); m=M['gcc']; nat=[m[l[2],t,'tn']/m[l[2],t,'ta'] for t in('prose','log','source')]
    print(l[2],'NEW' if fresh(l[2]) else '',l[3],f'{a:.2f}->{n:.2f} +{n-a:.2f} {100*(n/a-1):.0f}% nat',' '.join(f'{x:.2f}' for x in nat),'place' if 'suspected' in l else '',P[l[2]]['pattern_esc'][:60])
