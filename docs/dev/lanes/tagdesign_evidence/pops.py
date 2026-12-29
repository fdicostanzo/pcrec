"""the populations: each yields (name, flags, pattern bytes, utf8, subjects). page, anchored, utf8, family are generated; named is review r412's table and
the shapes of its findings; big, cases, pop, pieces are the first lane's."""
import os,sys,random,csv,itertools
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tagmodel as M,big
csv.field_size_limit(1<<24)
def page(seed,n,ns=1500):                    # loops, options, nested groups over a, b and .
    r=random.Random(seed)
    def g(d):
        q=r.randrange(9 if d else 3)
        return r.choice('ab') if q<2 else '.' if q==2 else '('+g(d-1)+')' if q<5 else g(d-1)+g(d-1) if q<7 else '(?:'+g(d-1)+'|'+g(d-1)+')' if q==7 else '(?:'+g(d-1)+')'+r.choice(['*','+','?','*?','+?','??','{1,3}','{2}'])
    for i in range(n):
        p=g(6)
        while not 6<len(p)<60 or '(' not in p.replace('(?:',''):p=g(6)
        yield 'r%d.%d'%(seed,i),'',p.encode(),False,[bytes(r.choice(b'aabbc') for _ in range(r.randrange(0,14))) for _ in range(ns)]
Q=['*','+','?','*?','+?','??','{1,3}','{2}','{0,2}','{2,}','{1,2}?','{0,3}?','{3}']
def anchored(seed,n,utf=False,ns=900):
    """r412 lens `sound`'s grammar: every one-character assertion, `$` `\\z` `\\Z` also in the middle and quantified, empty branches, nullable bodies, flags,
    newlines, runs to 400 bytes; and every string to length 4 over five letters"""
    r=random.Random(seed*7919+utf)
    zero=['\\b','\\B','(?=a)','(?!a)','(?<=a)','(?<!b)','(?=\\n)','(?<=\\n)','(?![ab])','^','\\A','()','(?m:^)','(?m:$)','(?m:^)','(?m:$)','(?:|a)','(|a)','(a|)','(?<=\\w)','(?!\\n)','(?=[b ])','$','\\z','\\Z','(?:\\b)?','(?:$)*']
    at=['a','b','.','a','b','[ab]','[^a]','\\w','\\W','\\n',' ','(?i:a)','(?s:.)','[a-c]'] if not utf else ['a','é','.','[é-ü]','[aé]','€','[^a]','b','😀','.']
    if utf:zero=[z for z in zero if 'w' not in z and '\\b' not in z and '\\B' not in z]
    def g(d):
        q=r.randrange(14 if d else 4)
        if q<3:return r.choice(at)
        if q==3:return r.choice(zero)
        if q<6:return '('+g(d-1)+')'
        if q<8:return g(d-1)+g(d-1)
        if q==8:return g(d-1)+g(d-1)+g(d-1)
        if q==9:return '(?:'+g(d-1)+'|'+g(d-1)+')'
        if q==10:return '('+g(d-1)+'|'+g(d-1)+(('|'+g(d-1)) if r.random()<.3 else '')+')'
        if q==11:return '(?:'+g(d-1)+')'+r.choice(Q)
        return '('+g(d-1)+')'+r.choice(Q)
    al='aabb A\nc' if not utf else 'aabéü€😀\nc';ex=[''.join(x).encode() for L in range(5) for x in itertools.product('ab \nA' if not utf else 'aé€\nb',repeat=L)]
    for i in range(n):
        while 1:
            p=g(5)
            if r.random()<.2:p+=r.choice(['$','\\z','\\Z','(?:$|b)','(?:\\z|a)','$\\n?'])
            if 4<len(p)<70 and '(' in p.replace('(?',''):break
        f=''.join(c for c in 'ism' if r.random()<.15) if not utf else ''.join(c for c in 'sm' if r.random()<.15);s=[]
        for k in range(ns):
            L=r.randrange(0,14) if k%3 else r.randrange(14,30)
            if k%30==0:L=r.randrange(60,400)
            if k%4==0:
                x=''
                while len(x)<L:x+=r.choice(al)*r.randrange(1,2+L//3)
            else:x=''.join(r.choice(al) for _ in range(L))
            s.append((x+('\n' if k%7==0 else '')).encode())
        yield 'a%d.%d'%(seed,i),f,p.encode(),utf,s+ex
def family(seed,n=0,ns=1500):                # r412's: an optional group, a loop with a group, a tail that takes the loop's last byte
    r=random.Random(seed);s=[bytes(r.choice(b'aabbc') for _ in range(r.randrange(0,14))) for _ in range(ns)]
    for o in['(a)?','(.)?','(b)?','(?:(a)|.)?','(?:(a)b)?','(a|)','(a){0,2}','(.){1,2}','(a)?(b)?']:
        for l in['(.)*','(a)*','(?:(a)|b)*','(.)+','(?:(.))*?','(a|b)+','(?:.(.)?)*']:
            for t in['a','.','(a)','(.)','(.*)','(a|b)','(a)*','(.)(.)','.(.)','b','(.)b']:yield o+l+t,'',(o+l+t).encode(),False,s
NAMED=[(r'(?:(a+)(?=bc)|(a+))','F1'),(r'(?:(a)(?=bc)|(\w))','F1'),(r'(?:(a)(?=bc)|(a))','F1'),(r'(?:(?<=fo)(a+)|(a+))','F2'),(r'(?:\G(a)|(a))','F2'),
 (r'(a+)(\s*$)?','F3'),(r'(\w+)(\s*$)?','F3'),(r'a(?:$()|)','F3'),(r'a(?:\b()|)','F3'),(r'(a+)(\b)?','F3'),(r'(?:(a)\b|.)','F4'),(r'(?:b(?:(\b)|)|a)','F4'),(r'(a(?:$|b))(?!c)','F4'),
 (r'(|a)','F5'),(r'(a)??','F5'),(r'(?:|(a)(b))','F5'),(r'(|a)(b)?','F5'),(r'(a??)(b*)','F5'),(r'(a*?)(b*)','F5'),(r'(a)?(.)*.','F17 shift'),(r'(?:.b|(a))*(a)','F17 label'),
 (r'(.)?.*','first partition'),(r'(?:(?<=a)(b)|(b))','byte before S'),(r'(a*)(b*)','start'),(r'(?m)^(.*),(.*)$','F8'),(r'^(.+)\W(.+)\W(.+)\W(.+)$','F14'),(r'(a+)$\n?','last newline'),(r'(?:(a)$|(a))(\n)?','last newline'),(r'(a)(?:$(\n)|(.))?','last newline')]
def named(seed=1,n=0,ns=4000):
    r=random.Random(seed)
    for p,why in NAMED:
        al='abcfo \n' if why in('F1','F2') else 'ab,\n' if why=='F8' else 'ab c\n' if why in('F3','F4','F14') else 'ab\n' if why=='last newline' else 'abb';ex=[''.join(x).encode() for L in range(6) for x in itertools.product(sorted(set(al))[:5],repeat=L)]
        f='m' if p.startswith('(?m)') else '';yield p,f,p.replace('(?m)','').encode(),False,ex+[''.join(r.choice(al) for _ in range(r.randrange(0,24))).encode() for _ in range(ns)]
def big28(seed=0,n=0,mut=3000):
    for n,f,p,o,t in big.rows():
        r=random.Random(n);L=t.split(b'\n');al=bytes(set(t));mu=[]
        for _ in range(mut):
            x=bytearray(r.choice(L))[:400]
            for _ in range(r.randrange(1,5)):
                i=r.randrange(len(x)+1)
                if r.random()<.5:x[i:i+1]=bytes([r.choice(al)])
                elif r.random()<.5:x[i:i]=bytes([r.choice(al)])
                else:x[i:i+r.randrange(6)]=b''
            mu.append(bytes(x))
        yield n,f,p,False,[t]+[x[:4000] for x in L]+mu
def pieces(seed=0,n=0):                      # two of the 28 whose copies damaged lines never reach: subjects from the pattern's own pieces
    r=random.Random(5);R={x[0]:x for x in big.rows()}
    for n,L in(('py-trace',['File "','a','", line ','1','23',', in ','f','"',' ','\n']),('iso8601-moment',['2024','-','01','02','W','12','T',' ',':','30','.5','+','05','Z','+002024','\n','123'])):
        n,f,p,o,t=R[n];yield n,f,p,False,[''.join(r.choice(L) for _ in range(r.randint(3,16))).encode() for _ in range(200000)]+([''.join(r.choice(x) for x in(['','\n',' '],['2024-','+002024-'],['01-02','W12','W12-3','123','12'],['T',' ',''],['12','12:30','12:30:45','12:30:45.5',''],['+05','-0530','+05:30','Z',' Z','  Z',''],['','\n','\nZ','x'])).encode() for _ in range(20000)] if n[0]=='i' else [])
def study(k):
    import fixcap_fact as F
    if k=='cases':
        import cases;R=[(n,p,f,False,al) for n,p,f,al in cases.CASES]
    else:R=[(r['name'],r['pattern_esc'].encode('latin-1').decode('unicode_escape').encode('latin-1'),r['flags'],r['enc']=='utf8',None) for r in csv.DictReader(open(H+'/../tagcensus_evidence/count.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if r['tracked']=='1']
    for n,p,f,u,al in R:
        r=random.Random(n)
        try:s=list(F.subjects(p,f,u,r))
        except Exception:s=[]
        try:lit=sorted(set(F.literal_bytes(F.parse(p,f,u)[0])))[:8]
        except Exception:lit=[]
        lit=[c for c in lit if c<128] or sorted(set(c for c in p if chr(c).isalnum()))[:6] or [97,98]
        lit=(list(al.encode() if isinstance(al,str) else al) if al else lit);ex=[32,48,10,120]
        s+=[bytes(r.choice(lit+(ex if i%3==0 else [])) for _ in range(r.randint(0,20))) for i in range(3000)];yield n,f,p,u,s
def get(k,seed=1,n=1500):
    if k in('cases','pop'):return study(k)
    if k=='utf8':return anchored(seed,n,True)
    return dict(page=page,anchored=anchored,family=family,named=named,big=big28,pieces=pieces)[k](seed,n)
