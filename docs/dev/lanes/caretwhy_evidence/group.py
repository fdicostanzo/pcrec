"""the cells the frozen run called OVER or OPEN, by program, with cycles a byte of each arm"""
import sys,collections,statistics as st
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../carettime_evidence');import ana
C=ana.cells();D,F,X=ana.load(ana.S+'/time.tsv')
G=collections.defaultdict(list)
for i,c in C.items():
    if ana.judged(c) and i in D:
        r=ana.ratios(D[i]);s=ana.state(c,r)
        if s!='held':G[c.pat,c.enc,c.key].append((s,c,r,{a:[st.median(z) for z in zip(*v)] for a,v in X[i].items()}))
print(len(G),collections.Counter(x[0] for g in G.values() for x in g))
for (p,e,k),g in G.items():
    print('\n'+k,e,g[0][1].grp,p)
    for s,c,r,m in g:
        cpb=lambda a:m[a][0]/max(1,c.size)
        print('   %-4s %-14s %s %-18s lim %6.2f  %.2f/%.2f twin %.2f cnt %.2f  cyc/B %.2f %.2f %.2f ipc.inv %.2f %.2f %.2f miss %.0f %.0f %.0f'%(s,c.named or c.kind,c.call,c.text,ana.limit(c),r[0],r[1],r[2],c.ins[1]/max(1,c.ins[0]),cpb('today'),cpb('twin'),cpb('new'),*[m[a][0]/m[a][1] for a in('today','twin','new')],*[m[a][2] for a in('today','twin','new')]))
