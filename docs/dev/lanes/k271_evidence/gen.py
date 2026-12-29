"""gen.py SEED N: random patterns with a start anchor on some branches, wide classes and counts."""
import random,sys
r=random.Random(int(sys.argv[1]));N=int(sys.argv[2])
C=[r'\p{L}',r'\w','[ab]','[^x]','.',r'\p{Lu}',r'\d','a',r'\p{N}','[a-m]',r'\p{Greek}',r'\S']
def q():
    k=r.random()
    if k<.3:return ''
    if k<.45:return '+'
    if k<.55:return '*'
    if k<.6:return '?'
    a=r.choice([0,1,1,2,3]);return '{%d,%d}'%(a,a+r.choice([3,7,12,20,33]))
def at(d):
    if d and r.random()<.35:return '(?:%s)%s'%(seq(d-1),r.choice(['{2}','{1,3}','+','','{2,6}']))
    return r.choice(C)+q()
def seq(d):return ''.join(at(d)+r.choice(['','',' ',',','x']) for _ in range(r.randint(1,4)))
seen=set()
while len(seen)<N:
    s=seq(2);f=r.randrange(4)
    p=[r'(?:^|\s)'+s,'^'+seq(2)+'|'+s,r'(?:%s|^a)%s'%(at(1),s),r'(?:^|x)'+s][f]
    if p not in seen:seen.add(p);print(p)
