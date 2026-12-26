"""more answers: 3000 random strings a pattern over its own literal bytes only (length to 24), which reach the register writes build.py's texts miss.   wide.py OUT   (OUT = b, pdrop or plate)"""
import sys,os,random,subprocess,struct,csv,collections
sys.argv,A=[sys.argv[0]],sys.argv[1:]
import build as B,fixcap_fact as F
S=B.S;R={r['key']:r for r in B.rows()};bad=n=q=h=0;red=set();ks=[]
for r in csv.DictReader(open(f'{S}/{A[0]}.build.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
    if 'code' not in r['arms'].split() or r['why']:continue
    p=R[r['key']];rnd=random.Random(r['key']);u=p['enc']=='utf8'
    try:lit=sorted(set(F.literal_bytes(F.parse(p['pat'],p['flags'],u)[0])))[:8]
    except Exception:lit=[]
    lit=[bytes([c]) for c in lit if c<128] or [b'a',b'b'];s=[b''.join(rnd.choice(lit+([b' ',b'0'] if i%3==0 else [])) for _ in range(rnd.randint(1,24))) for i in range(3000)]
    f=f'{S}/wide.{A[0]}.sub'
    B.wr(f,s);op=(8 if 'i' in p['flags'] else 0)|(0x20 if 's' in p['flags'] else 0)|(0x80 if 'x' in p['flags'] else 0)|(0x80000 if u else 0)
    z=subprocess.run(['timeout','60',f"{S}/{A[0]}/{r['key']}/x",'answers',str(op),p['pat'],f],capture_output=True);ls=z.stdout.decode('latin-1').splitlines();n+=1;ks.append(r)
    if z.returncode:print('rc',z.returncode,r['pat'][:60])
    for l in ls:
        g=l.split('\t')
        if len(g)>4:q+=int(g[1]);h+=int(g[2]);e=dict(x.split('=') for x in g[3:]);w=[k for k,v in e.items() if int(v)];red|={r['key']} if w else set()
        elif 'BAD' in l and A[0]=='b':print(r['pat'][:60],l[:120])
print(A[0],'patterns',n,'searches',q,'matches',h,'patterns with a wrong answer',len(red))
if A[0]!='b':     # a planted run: red on the first texts or on these; `writes` = the sound machine has one
    first={l.split('\t')[0] for l in open(f'{S}/{A[0]}.answers.txt') if '\tBAD t' in l or '\tBAD c' in l};W={r['key'] for r in csv.DictReader(open(f'{S}/b.build.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if r['ops'] not in('','0')}
    ks=[r for r in ks if r['key'] in W];print('  with a write:',len(ks),'caught:',sum(r['key'] in red|first for r in ks),'not caught:',[r['pat'][:50] for r in ks if r['key'] not in red|first])
