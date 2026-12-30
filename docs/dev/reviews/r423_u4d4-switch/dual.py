import sys, os, subprocess, collections, time
sys.path.insert(0,'/var/tmp/pcrec-pcrec/scratch/crit-u4d4-switch/kit'); import kit
from concurrent.futures import ThreadPoolExecutor
F=kit.F; R=kit.R
ts=kit.tools('subject')
lim=int(sys.argv[1]) if len(sys.argv)>1 else 0
pop={}
for rel,row in F.emit_sweep.corpus_rows(ts.pcrec,F.ROOT,ts.t_cc):
    fl=row['flags']; p=F.emit_sweep.decode_escape(row['pattern'])
    if b'\0' in p: continue
    o=('u' if row['encoding'].startswith('utf') else '')+('i' if 'i' in fl else '')+('p' if 'u' in fl else '')
    pop[o or '-',p]=1
rows=list(pop)[:lim or None]
ARMS=[[],['--tune=+2'],['--tune=-2'],['-fprefilter'],['--vm-entry-shape=1'],['--no-captures'],['--engine=vm','-fprefilter']]
def out(exe,o,p,a):
    c=[exe,'-p','rx','--features','all','-o','-',*a]+(['-e','utf8'] if 'u' in o else [])+(['-i'] if 'i' in o else [])+(['--ucp'] if 'p' in o else [])
    try: r=subprocess.run(['nice','-n','10',*c,'--pattern',p],capture_output=True,timeout=120)
    except subprocess.TimeoutExpired: return 'TIMEOUT'
    return (r.returncode,r.stdout,b'' if r.returncode==0 else r.stderr)
S,B=R+'/subject/build/pcrec',R+'/base/build/pcrec'
def one(x):
    (o,p),a=x
    sd,sn=out(S,o,p,a),out(S,o,p,['-fno-vm-free-search']+a)
    bl,bd=out(B+'-harness',o,p,['--harness=vm-free-search']+a),out(B,o,p,a)
    return sd==bl, sn==bd, sd!=sn, 'TIMEOUT' in (sd,sn,bl,bd), sd!='TIMEOUT' and sd[0]!=0 and sn[0]==0, sd!='TIMEOUT' and sd[0]==0 and sn[0]!=0
with ThreadPoolExecutor(3) as ex:
    for a in ARMS:
        t0=time.time(); n=collections.Counter(); bad=[]
        for (o,p),r in zip(rows,ex.map(one,((x,a) for x in rows))):
            n['rows']+=1; n['moved']+=r[2]; n['default!=base lever']+=not r[0]; n['deny!=base default']+=not r[1]; n['timeout']+=r[3]; n['newly refused']+=r[4]; n['newly compiled']+=r[5]
            if not(r[0] and r[1]) or r[4]: bad.append((o,p,r))
        print('DUAL',' '.join(a) or '(default)',dict(n),'%.0fs'%(time.time()-t0),flush=True)
        for b in bad[:12]: print('   ',b,flush=True)
