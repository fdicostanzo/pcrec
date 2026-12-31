import sys;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/seam')
exec(open('/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/seam/hand.py').read().split("MS={")[0])
ms=[M([St(way=[(A,1,0),(ALL&~A,DONE,0)]),St(stay=ALL,writes=1,end=(DONE,1))],z(0)),   # (?s)^a.* by the design's table
    M([St(way=[(A,1,0),(ALL&~A,DONE,0)]),St(stay=ALL,writes=0,end=(DONE,1))],z(0)),
    M([St(way=[(A,DONE,0),(N,DONE,1),(B|C|X,DONE,2)])],z(0),(0,1,2,2,2)), M([St(way=[(A,DONE,0),(N,DONE,1),(B|C|X,DONE,2)])],z(0),(0,1,1,1,1))]
TX=[bytes(t) for n in range(7) for t in itertools.product(CH,repeat=n)]
for ch in (1,0):
    so,rf=build(ms,'h2_%d'%ch,'ptrdiff_t',ch);print('checked',ch,rf)
    if so and 0 not in rf: print('wrong',sum(call(so,0,t,len(t),0,0)[1][2]!=(len(t) if t[:1]==b'a' else -1) for t in TX),'of',len(TX))
so,rf=build(ms[:2],'h2_2','ptrdiff_t',0);print('writer alone wrong',[sum(call(so,k,t,len(t),0,0)[1][2]!=(len(t) if t[:1]==b'a' else -1) for t in TX) for k in (0,1)],'of',len(TX))
