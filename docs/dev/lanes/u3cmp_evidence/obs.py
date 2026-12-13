import sys,re,subprocess,codecs,resource
from concurrent.futures import ThreadPoolExecutor
binp,out=sys.argv[1],sys.argv[2]
B='/home/pcrec/projects/pcrec/worktrees/u3cmp/docs/dev/lanes/u3s0a_inputs/tuples.tsv'
rows=[l.rstrip('\n').split('\t') for l in open(B,encoding='latin1')][1:]
def dec(s): return codecs.escape_decode(s.encode('latin1'))[0]
def lim(): resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
def one(r):
    pat=dec(r[0]); argv=[binp,'-p','rx','--features','all']
    if r[1]=='utf8': argv+=['-e','utf8']
    if r[2]: argv.append(r[2])
    argv+=['-o','-','--pattern']
    try:
        p=subprocess.run(argv+[pat],capture_output=True,timeout=60,preexec_fn=lim)
    except subprocess.TimeoutExpired:
        return r[:3]+['timeout','','']
    if p.returncode:
        return r[:3]+['refused','',p.stderr.decode('latin1').replace('\n',' | ')[:400]]
    t=p.stdout.decode('latin1')
    e=re.search(r'#define RX_ENGINE "([^"]*)"',t); s=re.search(r'#define RX_ENGINE_SEL "([^"]*)"',t)
    w=re.search(r'#define RX_ENGINE_WHY "([^"]*)"',t)
    return r[:3]+[e.group(1) if e else '?','"%s"'%s.group(1) if s else '',w.group(1) if w else '']
with ThreadPoolExecutor(8) as ex, open(out,'w',encoding='latin1') as f:
    for x in ex.map(one,rows): f.write('\t'.join(x)+'\n')
