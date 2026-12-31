# a DFA whose input is (byte, byte == the byte D back); group and \1 a fixed distance apart; all starts at once
import re,random
random.seed(7)
def build(w,mid,cls,alpha):
    # positions: w group bytes, the middle text, w reference bytes
    D=w+len(mid); N=D+w
    def ok(k,c,eq): return c in cls if k<w else (c==mid[k-w] if k<D else eq)
    states={frozenset():0}; todo=[frozenset()]; T={}
    while todo:
        S=todo.pop()
        for c in alpha:
            for eq in (0,1):
                n=frozenset(k+1 for k in S|{0} if ok(k,c,eq))
                hit=N in n; n=n-{N}
                if n not in states: states[n]=len(states); todo.append(n)
                T[S,c,eq]=(n,hit)
    return D,N,T,len(states)
L='abcdefghijklmnopqrstuvwxyz'
for pat,w,mid,cls,al in [(r'(\w)\1',1,'',L,'aab '),(r'([a-c]{2})x\1',2,'x','abc','abcx'),(r'([a-z]{4})blah\1',4,'blah',L,None),(r'([ab]{3})b\1',3,'b','ab','ab')]:
    D,N,T,ns=build(w,mid,cls,sorted(set(L+' ')))
    r=re.compile(pat,re.A); bad=hits=0
    for _ in range(60000):
        if al: s=''.join(random.choice(al) for _ in range(random.randrange(0,16)))
        else:
            g=''.join(random.choice('blah') for _ in range(4)); h=g if random.random()<.6 else ''.join(random.choice('blah') for _ in range(4))
            s=''.join(random.choice('blah') for _ in range(random.randrange(6)))+g+'blah'+h+random.choice(['','a','bl'])
        S=frozenset(); got=None
        for i,c in enumerate(s):
            S,hit=T[S,c,int(i>=D and s[i-D]==c)]
            if hit: got=(i+1-N,i+1); break
        m=r.search(s); m=m and m.span(); hits+=bool(m); bad+=m!=got
    print(f'{pat}: {ns} states, 60000 texts, {hits} matches, {bad} differ; writing the texts out: {len(cls)**w} group texts')
