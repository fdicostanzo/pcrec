"""regsum.py: the five synthetic text classes of reg.py, rev 2's movers (reg3 lists less the two patterns row 9's set clause gives back)."""
import pickle,statistics as st; X='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'; F=8.51e6; G=(b'(?:(?<=xw)a|(?<=yw)b)cd',b'(?<=ab|xyz)c')
for c in('byte','uflat','u30'):
    rs=[r for r in pickle.load(open(X+'regS3_%s.pkl'%c,'rb')) if r[0] not in G]; print(c,'patterns measured',len(rs),'answers differ',sum(not v[2] for r in rs for v in r[4].values()),'English sum M %.0f -> %.0f'%tuple(sum(r[4]['ENGLISH'][i]-F for r in rs)/1e6 for i in(0,1)))
    for mv in(True,False):
        for t in('ENGLISH','OLD-dense','NEW-dense','LB-only','CONS-only'):
            q=sorted((max(v[1]-F,1)/max(v[0]-F,1),str(r[0])) for r in rs if r[3]==mv for tt,v in r[4].items() if tt==t); m=[x[0] for x in q]
            if q: print('  %-9s %-9s n %2d | gains %2d even %2d loses %2d | median %.2f | best %.3f worst %.2f %s'%('moves' if mv else 'same',t,len(m),sum(x<.95 for x in m),sum(.95<=x<=1.05 for x in m),sum(x>1.05 for x in m),st.median(m),m[0],m[-1],q[-1][1]))
