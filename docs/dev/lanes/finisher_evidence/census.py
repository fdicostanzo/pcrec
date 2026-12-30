import subprocess,sys,collections,glob,importlib.util
from concurrent.futures import ThreadPoolExecutor
W,T,D=sys.argv[1:4]
# corpus lines through --list-source, the way emit_sweep reads them
pats=set()
import re
def dec(b):
    return re.sub(rb'\\x([0-9a-fA-F]{2})|\\(.)',lambda m: bytes([int(m[1],16)]) if m[1] else {b'n':b'\n',b't':b'\t',b'r':b'\r',b'\\':b'\\'}.get(m[2],b'\\'+m[2]),b)
for f in glob.glob(W+'/tests/**/*.rxt',recursive=True):
    for l in open(f,'rb'):
        m=re.match(rb'(?:pattern|re)\s*[:=]?\s+(.*)\n',l)
        if m: pats.add(m[1])
def one(t):
    p,arm=t
    try: r=subprocess.run([T.encode(),b'-p',b'rx',b'--features',b'all,bool-ops',b'-o',b'/dev/null']+arm+[b'--pattern',p],capture_output=True,timeout=60)
    except ValueError: return []
    return [tuple(l.split(b'\t')[2:4]) for l in r.stderr.split(b'\n') if l.startswith(b'CANDTRACE\tfinisher')]
extra=[l.split('\t')[0].encode('latin-1') for f in ('tests/bool_ops_d27/cases.tsv','tests/bool_ops/refusals.tsv') for l in open(W+'/'+f,encoding='latin-1') if l[0]!='#']
pats|=set(extra); pats=sorted(p for p in pats if b'\0' not in p and p)
print(len(pats),'patterns')
for name,arm in (('default',[]),('--engine=dfa',[b'--engine=dfa']),('--engine=vm',[b'--engine=vm']),('-e utf8 --ucp',[b'-e',b'utf8',b'--ucp'])):
    with ThreadPoolExecutor(14) as ex: r=list(ex.map(one,[(p,arm) for p in pats]))
    c=collections.Counter()
    for x in r:
        for k in set(x): c[(k[0].decode(),k[1].decode())]+=1
    print(name,sum(1 for x in r if x)); 
    for k,v in sorted(c.items()): print('   ',k,v)
