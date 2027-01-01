import sys;sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/seam')
from m import *
# lists: 1 last=at 2 last=at-1 3 r0=at-2 4 r0=at-1 5 r1=at-2 6 r1=r0;r0=at-1 7 last=at-4 8 r0=at-1->..
P=lambda k,d=2:(d,POS,0,k)
LS=[[],[P(0)],[P(-1)],[P(-2,0)],[P(-1,0)],[P(-2,1)],[(1,REG,0,0),P(-1,0)],[P(-2)]]
F=(FAIL,0);Dn=(DONE,0);W=A|B
def M(st,start,cmap=(0,1,2,3,4),nread=0): return dict(cmap=cmap,nread=nread,lists=LS,st=st,start=start)
z=lambda s:[(0,[[0,s,0]])]
# word = {a,b} ; x is not a word byte here, so \w -> [ab]
bnd=lambda s:s
MS={
 # ^[ab]+\B': accept only where next byte is a word byte (split); no end stays (condition 2)
 r'^[ab]+(?=[ab])':M([St(way=[(W,1,0),(ALL&~W,DONE,0)]),St(way=[(W,1,2),(ALL&~W,DONE,0)])],z(0)),
 r'^[ab]+(?![ab])':M([St(way=[(W,1,0),(ALL&~W,DONE,0)]),St(stay=W,end=(DONE,1),way=[(ALL&~W,DONE,2)])],z(0)),
 # ^[^,]*$\n : last newline: accept before it, then the \n step; loop leaves \n out
 r'^[^,]*$\n':M([St(stay=ALL&~C&~N,last_nl=(1,0),way=[(C,DONE,0),(N,0,0)]),St(writes=1,end=(DONE,1),way=[(ALL,DONE,0)])],z(0),(0,0,1,0,0)),
 r'^[^,]*$':M([St(stay=ALL&~C&~N,end=(DONE,1),last_nl=(0,2),way=[(C,DONE,0),(N,0,0)])],z(0),(0,0,1,0,0)),
 r'(?m)^[^b]*':None,
 r'^(?:\n(?m:^))*':None,
 r'\Ga|^b':None,
 r'^ab,\nab':M([St(way=[(A,1,0),(ALL&~A,DONE,0)]),St(way=[(B,2,0),(ALL&~B,DONE,0)]),St(way=[(C,3,0),(ALL&~C,DONE,0)]),St(way=[(N,4,0),(ALL&~N,DONE,0)]),St(way=[(A,5,0),(ALL&~A,DONE,0)]),St(way=[(B,6,0),(ALL&~B,DONE,0)]),St(end=(DONE,1),writes=1,way=[(ALL,DONE,0)])],z(0)),
 # accept by three views, three ways, a switch whose way writes and ends
 r'^a(?:(?=,)|b|(?=\n))':M([St(way=[(A,1,0),(ALL&~A,DONE,0)]),St(way=[(B,2,0),(C|N,DONE,2),(X|A,DONE,0)]),St(end=(DONE,1),writes=1,way=[(ALL,DONE,0)])],z(0)),
 # ^[ab]*,(?!\Z)|... condition 4: loop over writes with an end that writes nothing
 r'^a*(?!\Z)':M([St(stay=A,sw=2,writes=1,way=[(ALL&~A,DONE,0)])],z(0)),
 # distance: ab(?=,x) records one or two back
 r'^a(?:b(?=,)|(?=b))':M([St(way=[(A,1,0),(ALL&~A,DONE,0)]),St(way=[(B,2,2),(ALL&~B,DONE,0)]),St(way=[(C,DONE,2),(ALL&~C,DONE,0)])],z(0)),
}
TX=[bytes(t) for n in range(7) for t in itertools.product(CH,repeat=n)]
def pyre(p): return re.compile(p.replace(r'\Z',r'\Z').encode())
ms=[];names=[]
for p,m in MS.items():
    if m: ms.append(m);names.append(p)
# several starts: (?m)^[^b]*  : at 0 / byte before \n -> state 0, else dead
ms.append(M([St(stay=ALL&~B,end=(DONE,1),writes=1,way=[(B,DONE,0)])],[(0,[[0,0,0]]),(2,[[N,0,0],[ALL&~N,DONE,0]])]));names.append(r'(?m)^[^b]*')
# ^(?:\n(?m:^))*: python: ^\n* with (?m:^) true behind \n, except (PCRE) at the text's very end; python's (?m)^ holds there too
ms.append(M([St(stay=N,end=(DONE,1),writes=1,way=[(ALL&~N,DONE,0)])],z(0)));names.append(r'^(?:\n(?m:^))*')
# PCRE's (?m)^ is false at the very end: \n counted unless it is the last byte
ms.append(M([St(stay=0,end=(DONE,1),writes=1,last_nl=(DONE,2),way=[(N,0,0),(ALL&~N,DONE,0)])],z(0)));names.append(r'^(?:\n(?!\Z))*')
ms.append(M([St(writes=1,end=(DONE,1),way=[(N,1,0),(ALL&~N,DONE,0)]),St(stay=N,sw=2,end=(DONE,0),writes=1,way=[(ALL&~N,DONE,0)])],z(0)));names.append(r'^(?:\n(?!\Z))*')
# \Ga|^b
G=M([St(way=[(A|B,2,0),(ALL&~W,DONE,0)]),St(way=[(A,2,0),(ALL&~A,DONE,0)]),St(end=(DONE,1),writes=1,way=[(ALL,DONE,0)])],[(0,[[0,0,0]]),(1,[[0,1,0]]),(2,[[0,DONE,0]])])
nG=len(ms);ms.append(G)
# \G\ba|b : both families by the byte before
H=M([St(way=[(W,2,0),(ALL&~W,DONE,0)]),St(way=[(B,2,0),(ALL&~B,DONE,0)]),St(end=(DONE,1),writes=1,way=[(ALL,DONE,0)])],[(0,[[0,0,0]]),(1,[[W,1,0],[ALL&~W,0,0]]),(2,[[0,1,0]])])
ms.append(H)
T1=M([St(end=F,way=[(W,1,0),(ALL&~W,FAIL,0)]),St(stay=W,end=F,way=[(C,2,0),(N|X,FAIL,0)]),St(end=F,way=[(W,3,3),(ALL&~W,FAIL,0)]),St(stay=W,end=(DONE,1),last_nl=(DONE,2),way=[(ALL&~W,FAIL,0)])],z(0));ms.append(T1)
T2=M([St(stay=ALL&~W,end=F,way=[(W,1,4)]),St(stay=W,end=F,way=[(C,2,0),(N|X,0,0)]),St(end=F,way=[(W,3,5),(ALL&~W,0,0)]),St(stay=W,writes=1,end=(DONE,1),way=[(ALL&~W,DONE,0)])],[(2,[[0,0,0]])]);ms.append(T2)
for ty in ('ptrdiff_t','__SIZE_TYPE__'):
    so,rf=build(ms,'hand_'+ty[:4],ty);print(ty,'refused',rf)
    if not so: sys.exit(1)
    for k,p in enumerate(names):
        rx=pyre(p);bad=[];h=0;q=0
        for t in TX:
            for s in ([0] if '(?m)^' not in p else range(len(t)+1)):
                m=rx.match(t,s);g=call(so,k,t,len(t),s,s)[1][2];e=m.end() if m else -1;h+=e>=0;q+=1
                if g!=e: bad.append((t,s,g,e))
        print('%-28s asked %d hits %d wrong %d %s'%(p,q,h,len(bad),bad[:2]))
    bad=[0]*4;q=[0]*4
    for t in TX:
        for f in range(len(t)+1):
            for s in range(f,len(t)+1):
                nx=t[s:s+1];w=s and t[s-1:s] in(b'a',b'b')
                q[0]+=1;q[1]+=1
                e=s+1 if (nx==b'a' and s==f) or (nx==b'b' and s==0) else -1;bad[0]+=call(so,nG,t,len(t),s,f)[1][2]!=e
                e=s+1 if nx==b'b' or (nx==b'a' and s==f and not w) else -1;bad[1]+=call(so,nG+1,t,len(t),s,f)[1][2]!=e
        rc,o=call(so,nG+2,t,len(t),0,0);m=re.match(rb'([ab]+),([ab]+)$',t);q[2]+=1
        bad[2]+=(rc,o[0],o[2])!=((1,m.end(1),m.end()) if m else (0,o[0],o[2]))
        m=re.search(rb'([ab]+),([ab]+)',t);rc,o=call(so,nG+3,t,len(t),0,0);q[3]+=1
        bad[3]+=(rc!=0)!=bool(m) or bool(m and (o[0],o[1],o[2])!=(m.start(1),m.end(1),m.end()))
    print(r'\Ga|^b, \G\ba|b, table 1, table 2: asked',q,'wrong',bad)
