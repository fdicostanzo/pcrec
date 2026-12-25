import subprocess,sys,re
S="/var/tmp/pcrec-pcrec/scratch/ceiling2"; TREES=sys.argv[1].split(",")
def run(t,p,*o):
    q=subprocess.run(['perf','stat','-x,','-e','instructions:u','timeout','100',t+"/build/pcrec",'--features','all','--engine=vm','-p','rx','-o',S+'/g.c',*o,'--pattern',p],capture_output=True,text=True)
    m=re.search(r'^(\d+),',q.stderr,re.M); e=[l for l in q.stderr.splitlines() if 'instructions' not in l]
    c=''
    if q.returncode==0: c=re.search(r'subject_ceiling = (\d+)',open(S+'/g.c').read())[1]
    return '%9.1fM rc%d c=%s'%(int(m[1])/1e6,q.returncode,c), (e or [''])[0][:90]
def deep(d,inner): return lambda n:'('*d(n)+inner(n)+')'*d(n)
F=[
('xcounter',lambda n:'('*240+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(240))+'|d)'+'(?=(?:x|(y))*)z'*n+')'*240+'(?:(?:a|bc)d?){30}',[400,800],['--backtrack-frames=1000000']),
('xdeep',lambda n:'('*240+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(240))+'|d)'+'(?=(?:x|(y))*)z'*n+')'*240,[200,400,800,1600],['--backtrack-frames=1000000']),
('xdeepdef',lambda n:'('*240+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(240))+'|d)'+'(?=(?:x|(y))*)z'*n+')'*240,[400,1600],[]),
('deepcalls',lambda n:'('*n+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(n))+')'+')'*n,[30,60,120,240],[]),
('deepzero',lambda n:'('*n+'a|(?:'+'|'.join('(?%d)?b'%(i+1) for i in range(n))+')'+')'*n,[30,60,120,240],[]),
('deepbig',lambda n:'('*100+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(100))+'|d)'+'(?:x|y)?'*n+')'*100,[100,200,400,800],[]),
('deepbiglook',lambda n:'('*100+'a|b(?:'+'|'.join('c(?%d)'%(i+1) for i in range(100))+'|d)'+'(?=(?:x|(y))*)z'*n+')'*100,[50,100,200],['--backtrack-frames=1000000']),
('looks',lambda n:'(?:'+'(?=(?:x|(y))*)z'*n+')*',[100,200,400],['--backtrack-frames=1000000']),
('cycle',lambda n:''.join('(a(?%d)?b|c)'%((i+1)%n+1) for i in range(n)),[20,40,80],[]),
('cyclelook',lambda n:''.join('(a(?%d)?b(?=(?:x|(?:y|z))*)|c)'%((i+1)%n+1) for i in range(n)),[20,40,80],['--backtrack-frames=1000000']),
]
for k,f,ns,o in F:
    if len(sys.argv)>2 and k not in sys.argv[2:]:continue
    for n in ns:
        p=f(n); r=[run(t,p,*o) for t in TREES]; print(k,n,len(p)," | ".join(x[0] for x in r),r[-1][1],flush=True)
