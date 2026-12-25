# F5 family: D nested groups all called from the core, then N copies of a lookahead with a loop
import subprocess,sys,re
exe=sys.argv[1]
def run(p,o):
    r=subprocess.run(['perf','stat','-x,','-e','instructions:u',exe,'--features','all','-p','rx','-o','/dev/null',*o,'--pattern',p],capture_output=True,text=True)
    m=re.search(r'^(\d+),',r.stderr,re.M); return r.returncode, int(m[1])/1e6 if m else -1, r.stderr.split('\n')[0][:90]
def nest(D): 
    p='c'+''.join('(?%d)?'%i for i in range(1,D+1))
    for i in range(D): p='('+p+'d)'
    return p
for D,N,tail in [(240,800,''),(240,1600,''),(240,800,'(?:(?:a|bc)d?){30}'),(120,800,''),(20,20,''),(60,60,'')]:
    p=nest(D)+'(?=(?:x|(y))*)z'*N+tail
    for o in (['--backtrack-frames=1000000'],[]):
        print(D,N,tail,o,*run(p,['--engine=vm']+o),flush=True)
