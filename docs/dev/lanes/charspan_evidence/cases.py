"""point 2: the untested cases. Answers of the form (code and row, span on and off) against libpcre2 10.46 and today's compiler, legal and broken text.
usage: cases.py OUTDIR [first last]"""
import sys,os,re,random,struct,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import cs,one
C=[ # group, pattern, --ucp
('negated',r'[^\p{L}]',0),('negated',r'[^\p{L}]+',0),('negated',r'\P{L}{2,}é',0),('negated',r'.',0),('negated',r'.+',0),('negated',r'é.{1,3}@',0),('negated',r'[^\p{L}é@]+@',0),('negated',r'(?s).{2}',0),
('caseless',r'(?i)\p{Lu}+@',0),('caseless',r'(?i)[à-ö]k+',0),('caseless',r'(?i)stra[ßs]+e',0),('caseless',r'(?i)[^k]+k',0),
('word-boundary',r'\b\p{L}+\b',1),('word-boundary',r'\w+',1),('word-boundary',r'\bé',1),('word-boundary',r'\p{L}+\b.',1),('word-boundary',r'\Bж+',1),('word-boundary',r'\b\w{2,5}\b@',1),
('lookbehind',r'(?<=é)\p{L}+',0),('lookbehind',r'(?<!\p{L})ж',0),('lookbehind',r'(?<=@)\p{L}+',0),('lookbehind',r'\p{L}+(?<=ж)@',0),('lookbehind',r'(?<![^\p{L}])\p{L}{2}',0),
('lookahead',r'\p{L}+(?=@)',0),('lookahead',r'\p{L}+(?!\p{L})@?',0),
('capture',r'(\p{L}+)@',0),('capture',r'(\p{Lu})(\p{L}*)',0),
('lazy',r'\p{L}+?@',0),('lazy',r'\p{L}*?ж',0),('lazy',r'\p{L}+?',0),('lazy',r'.*?\p{Lu}',0),('lazy',r'\p{L}{2,5}?@?',0),
('dollar',r'\p{L}+$',0),('dollar',r'\p{L}+\z',0),('dollar',r'(?m)\p{L}+$',0),('dollar',r'[^\p{L}]*$',0),('dollar',r'\p{L}+\Z@?',0),('dollar',r'^\p{L}+',0),('dollar',r'(?m)^\p{L}+@$',0),
('overlap',r'[\p{L}@]+\p{Lu}',0),('overlap',r'\p{L}+\p{Lu}\p{Cyrillic}',0),('overlap',r'[\p{L}\p{N}]+\p{Lu}[\p{Cyrillic}é]',0),('overlap',r'\p{Lu}+\p{L}+\p{Ll}@',0),('overlap',r'(?:\p{Lu}|\p{Ll}+\p{N})+@',0),
('literal-in-class',r'foo\p{L}+',0),('literal-in-class',r'\p{L}+foo',0),('literal-in-class',r'\p{L}+foo\p{L}*@',0),('literal-in-class',r'ж\p{L}{1,3}ж',0),
('empty',r'\p{L}*',0),('empty',r'(?:\p{L}|é)*',0),('empty',r'@|\p{L}*',0),('empty',r'\b',1),
('alternation',r'\p{L}+@|\pN+é',0),('alternation',r'(?:foo|\p{L}{3})@|é',0),('alternation',r'\p{L}|\p{L}+@',0),('alternation',r'(?:\p{L}+@|\p{L}+\.)+',0),
]
al=['a','f','o','é','ж','漢','𐐀','Ж','Z','@','@','.',' ','1','٣','k','K','K','ß','ſ','s','\n','İ','ก','\u2028','«','_']
def texts(f,seed,n=3000,pat=''):
    # the pattern's own literals, singly and as runs, are drawn half of the time: without them foo\p{L}+ was asked and never matched
    q=re.sub(r'\\p\{\^?\w+\}|\\[pP]\w|\\\w|\(\?[a-z<=!:]*|\{[\d,]*\}|[][()*+?|^$.\\-]',' ',pat).split();lit=[x for x in q]+[c for x in q for c in x]
    r=random.Random(seed);o=[]
    for i in range(n):
        a=r.sample(al,r.randint(2,7))+(r.choices(lit,k=5) if lit and r.random()<.5 else[]);b=bytearray(''.join(r.choice(a if r.random()<.85 else al) for _ in range(r.randint(0,12))).encode())
        if r.random()<.2:b+=b'\n'
        if i*5>=n*3:
            for _ in range(r.randint(1,3)):
                z=r.choice([0x80,0xbf,0xc3,0xe0,0xed,0xf0,0xff,0xc0,0x40,0xa9,0xd0,0xe6,0xf4])
                if b and r.random()<.6:b[r.randrange(len(b))]=z
                else:b.insert(r.randint(0,len(b)),z)
        o.append(struct.pack('<I',len(b))+bytes(b))
    k=n*3//5;open(f+'.legal','wb').write(b''.join(o[:k]));open(f+'.broken','wb').write(b''.join(o[k:]))
FM=[('utf8','code',1),('utf8','row',1),('utf8','code',0)]
if __name__=='__main__':
    O=sys.argv[1];a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else(0,len(C));one.O=O;os.makedirs(O,exist_ok=True)
    for j,(g,p,u) in list(enumerate(C))[a:b]:
        i={}
        try:x,i=one.build('c%d'%j,p,FM,today='only',ucp=u)
        except cs.No as e:print(g,p,'NO',e);continue
        t=O+'/t%d'%j;texts(t,j,pat=p);out=[]
        for w in('legal','broken'):
            r=subprocess.run([x,'answers',t+'.'+w,p,'u' if u else'-'],capture_output=True,text=True)
            for l in r.stdout.splitlines():
                if l.startswith('   '):out.append(l)
                else:
                    f=l.split('\t');q=f[1].split();out.append('  %-7s %-22s %s calls %s matched  libpcre2 %s  today %s'%(w,f[0],q[0],q[2],f[2].split()[-1],f[3].split()[-1]) if len(f)>3 else l)
            if r.returncode:out.append('  rc %d'%r.returncode)
        print('%s\t%s%s\tkinds %d fwd %d rev %d one-start %s'%(g,p,' --ucp' if u else'',i['kinds'],i['fwd'],i['rev'],i['one']));print('\n'.join(out),flush=True)
