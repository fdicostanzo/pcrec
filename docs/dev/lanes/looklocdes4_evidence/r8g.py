import sys; sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/looklocdes4'); from ag import *
BASE['SP1']=('P',{'PROTO_PAIR':'2','PROTO_R8':'1'})
P=['(?<=[=:] )'+h+m for h in('host','on','[0-9]','(?i:q)e','x','the ') for m in('','[a-z ]*,','\\d+')]+['(?<=[=:])'+h for h in('host','on[a-z ]*,','x\\d+','(\\w)\\1')]
P=[p for p in P if comp('SP1:G','byte',p)[1]!=comp('SPANNK:G','byte',p)[1]]; print('differ',len(P))
Q=[ans('SP1:G','byte',p,200) for p in P]; print('ok',sum(q.startswith('rc=0') for q in Q),'cells',sum(int(q.split()[1]) for q in Q if q.startswith('rc=0')))
G=[(p,u) for p in P for u in(b'= ',b'= h',b': on ',b'=: ') if (lambda x:x[2]>1 and x[2]>8*x[1])(gr('SP1:G','byte',p,u,b'!'))]; print('growing',G)
