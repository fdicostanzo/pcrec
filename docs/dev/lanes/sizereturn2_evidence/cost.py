TUNE='speed'
import sys,os,resource,subprocess,json
R='/var/tmp/pcrec-pcrec/scratch/crit-sizereturn-code/'
sys.dont_write_bytecode=True
src=open(R+'kit/sweep1.py').read().split('def one(')[0].replace('P=sys.argv[1]; out=open(sys.argv[2],\'w\'); seed=int(sys.argv[3]) if len(sys.argv)>3 else 1','seed=5')
exec(src)
sys.path[:0]=['/home/pcrec/projects/pcrec/worktrees/sizereturn2/'+'tests/growth','/home/pcrec/projects/pcrec/worktrees/sizereturn2/'+'scripts']
import run_growth
def cpu(tree,p,fl):
    r0=resource.getrusage(resource.RUSAGE_CHILDREN)
    try: r=subprocess.run([(R+'base/build/pcrec' if tree=='base' else '/var/tmp/pcrec-pcrec/scratch/sizereturn2/pcrec-now'),"-p","rx","--features=all","--warn-emit-bytes=0","--tune="+TUNE,*fl,"-o","-","--pattern",p],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return ('TO',300,'')
    r1=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.returncode,r1.ru_utime+r1.ru_stime-r0.ru_utime-r0.ru_stime,r.stderr.decode('latin1')[:90]
jobs=[]
for l in open(R+'tmp/s1.jsonl'):
    a=json.loads(l)
    if a['kind']=='ok' and not any(a['acc']): jobs.append((a['t'],a['n'],a['f'],SPEC[a['t']](a['n']) if a['t'] in SPEC else a['t'].replace('N',str(a['n']))))
for c in run_growth.build_cells(0,250):
    if c.family in('spine','memory') and len(c.pattern)<100000 and c.expect.startswith('refuse') if hasattr(c,'expect') else len(c.pattern)<100000 and c.family in('spine','memory'): jobs.append((c.cid if hasattr(c,'cid') else 'growth',0,[],c.pattern))
res=[]
for t,n,f,p in jobs:
    s=cpu('subject',p,f)
    if s[0]!=1: continue
    b=cpu('base',p,f); res.append((s[1],b[1],s[1]/max(b[1],.001),str(t)[:50],n,f,s[2]))
print(len(jobs),len(res))
res.sort(key=lambda x:-x[0]); [print("%.2f base %.2f x%.1f %s n=%s %s %s"%x) for x in res[:10]]
print('-- ratio'); res.sort(key=lambda x:-x[2]); [print("%.2f base %.2f x%.1f %s n=%s %s %s"%x) for x in res if x[0]>.3][:0]; [print("%.2f base %.2f x%.1f %s n=%s %s %s"%x) for x in [y for y in res if y[0]>.3][:10]]
