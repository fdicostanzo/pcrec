"""the population of the R-66 timing (r66time_rule.md). No figure in here decides anything.
rows() yields dicts: key, grp, enc, pat (str, latin1), harness (0/1), texts [(name, bytes)]
groups: shape (the kit's ten less the back rows) | back (9, 10 and the kit's supplement 11, 12) | control | ordinary | caret"""
import os,random,ast
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');K=65536;BIG=262144
LOW='abcdefghijklmnopqrstuvwxyz'
def rep(u,n=K,pre=''):return (pre+u*(n//len(u)+1))[:n].encode()
def gen(seed,f,n=BIG):
    """a long text whose gaps are drawn at random: 256 KiB, so the branch predictor cannot learn it between passes"""
    r=random.Random('r66 '+seed);o=[];k=0
    while k<n:s=f(r);o.append(s);k+=len(s)
    return ''.join(o)[:n].encode()
w=lambda r,a,b,s=LOW:''.join(r.choice(s) for _ in range(r.randint(a,b)))
NOTA=LOW[1:]
# Four of the kit's texts never, or hardly ever, reach the changed line (build.py counts it): 1 on words (the prefilter hits, the VM refuses, and after 64 of those the search drops its
# prefilter: 67 looks in 64 KiB), 8 to 11 because a byte or run the pattern must have is absent and the search ends first. 1 gets a filler that is no letter; the others get HEAD at
# the start of every 48 bytes (a short subject of call P): the needed bytes, where they cannot match.
HEAD={'8':b'x','9':b'xb','10':b'ax','11':b'xab'}
def head(n,b):
    b=bytearray(b);h=HEAD.get(n,b'')
    for i in range(0,len(b)-48,48):b[i:i+len(h)]=h
    return bytes(b)
# (group, name, pattern, given: (unit, prefix), gap: (r, lo) -> one block). lo = 1: the sought byte is never at a restart, as the kit gives it; lo = 0: sometimes it is ("mixed")
SHAPES=[
 ('shape','1',r' \w?+\b',(';;; ',''),lambda r,lo:';'*r.randint(lo,5)+' '),
 ('shape','2',r'"(?:[a-z]b?)+(?<=(a))',('"xxx','x'),lambda r,lo:'"'+'x'*r.randint(lo,5)),
 ('shape','3',r'"(\w+)(?<=(a))',('"bcdefg',''),lambda r,lo:'"'+w(r,lo,11,NOTA)),
 ('shape','4',r'$|a',('xaxxaxx',''),lambda r,lo:'x'*r.randint(lo,3)+'a'),
 ('shape','5',r'((?!a)z)',('za',''),lambda r,lo:'z'+'a'*r.randint(lo,2)),
 ('shape','6',r'(?:a+)+b',('aaacbaaa',''),lambda r,lo:'cb'+'b'*(not lo and r.random()<.25)+'a'*r.randint(1,11)),
 ('shape','7',r'(?:\p{L}+[ ,.]*){3,8}\?',('ab?cd ef?gh ',''),lambda r,lo:w(r,lo,4)+r.choice(('',' '))*lo+w(r,lo,4)+'?'),
 ('shape','8',r'(?:ab|cd)+@x',('ab@',''),lambda r,lo:''.join(r.choice(('ab','cd')) for _ in range(r.randint(lo,3)))+'@'),
 ('back','9',r'(?<=a)(?:c\G)?+b',('xaxx',''),lambda r,lo:'x'*r.randint(lo,5)+'a'),
 ('back','10',r'(?:\A|(?<=\n)(?!\z))x',('abc\nabcd\nab\n',''),lambda r,lo:w(r,lo,6,'abcd')+'\n'),
 ('back','11',r'((?m)^a+b)',('xy\nx\nxyz\n',''),lambda r,lo:w(r,lo,3,'xyz')+'\n'),
 ('back','12',r'(?:(?m:^a)|^b)',('cdef\ncdefcd\n',''),lambda r,lo:w(r,lo,8,'cdef')+'\n')]
def draw():
    """patterns without `^`: R-66's byte movers with caret 0, distinct, in the order of random.Random(66).shuffle; build.py takes the first 12 whose site runs often enough"""
    seen=[]
    for l in open(H+'/../r66build_evidence/movers_none.tsv'):
        x=l.rstrip('\n').split('\t')
        if x[0]=='byte|default|none' and x[2]=='0' and x[1] not in seen:seen.append(x[1])
    used={s[2] for s in SHAPES}|{r'(?:a+|\b)+x'}
    p=[q for q in (ast.literal_eval(x) for x in seen) if q not in used];random.Random(66).shuffle(p);return p
def ordinary():
    doc=b''.join(open(W+'/'+f,'rb').read() for f in('docs/spec/tuning.md','docs/spec/match_api.md','docs/spec/limits.md'));src=open(W+'/src/ir/dfa.c','rb').read()
    log=open('/home/pcrec/projects/pcrec-bench/bench/loglines/throughput/t-064k-syslog.bin','rb').read()
    return [('spec',doc[:K]),('source',src[:K]),('log',log[:K])]
def rows():
    for g,n,p,(u,pre),f in SHAPES:
        yield dict(key='s'+n,grp=g,enc='byte',pat=p,harness=0,texts=[(t,head(n,b)) for t,b in(('given',rep(u,K,pre)),('random',gen(n+'r',lambda r:f(r,1))),('mixed',gen(n+'m',lambda r:f(r,0))))])
    yield dict(key='c1',grp='control',enc='byte',pat=r'(?:a+|\b)+x',harness=0,texts=[('all-x',rep('x')),('x-runs',rep('xxxxxxxxy'))])
    yield dict(key='c2',grp='control',enc='byte',pat=r'((?!a)z)',harness=0,texts=[('all-z',rep('z'))])
    # the one-pass `^` search (D243) is not this base's default: both arms come from build/pcrec-harness --harness=one-pass-caret
    for k,e,p,t in(('h1','byte',r'(?:^|x)q[^;]*;(?:$|\s)',rep('q',K,'xqa;')),('h2','byte',r'(?:^|\W).*=\d(?:$|\s)',rep('=a')),('h3','utf8',r'(?:^|x)q[^;]*;(?=;)',rep('q',K,'xqa;'))):
        yield dict(key=k,grp='caret',enc=e,pat=p,harness=1,texts=[('slow',t)])
    o=ordinary()
    for i,p in enumerate(draw()):yield dict(key='o%03d'%i,grp='ordinary',enc='byte',pat=p,harness=0,texts=o)
