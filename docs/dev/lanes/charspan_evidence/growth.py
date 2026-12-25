"""point 3: what makes the states explode. forward states built, kept after merging; reverse; how the count moves with the repeat bound, and with an ASCII class in the wide one's place"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cs
def one(p,cap=40000):
    t=cs.P(p).tree;K=cs.Kinds(t);o=[]
    for rev in(False,True):
        try:T,s,q=cs.machine(t,K,rev=rev,cap=cap);M,_=cs.minimize(T,s,q and not rev);o.append('%d (kept %d)%s'%(len(T),len(M),'' if rev else ' one-start' if q else' many starts'))
        except cs.TooMany:o.append('over %d'%cap)
    print('%-44s kinds %d  forward %s  reverse %s'%(p,K.charkinds,*o),flush=True)
for n in(2,4,6,8,10,12):one(r'\p{Lu}.{0,%d}x'%n)
one(r'[A-Z].{0,10}x');one(r'\p{Lu}[^\p{Lu}]{0,14}x');one(r'\p{Lu}.*x');one(r'\p{Lu}.{0,14}');one(r'\p{Lu}.{10}x')
for n in(2,3,4,5,6):one(r'(?:\p{Lu}\p{L}{1,%d} ){2,4}\d'%n)
for a in('2','3','4'):one(r'(?:\p{Lu}\p{L}{1,4} ){%s}\d'%a)
one(r'(?:[A-Z][A-Za-z]{1,5} ){2,4}\d');one(r'(?:\p{Lu}\p{Ll}{1,20} ){2,4}\d');one(r'(?:\p{Lu}\p{L}+ ){2,4}\d');one(r'(?:\p{Lu}\p{L}* ){2,4}\d');one(r'(?:\b\p{Lu}\p{L}{1,20} ){2,4}\d');one(r'\p{L}{2,30}@');one(r'\p{L}{2,30} \p{L}{2,30}@')
