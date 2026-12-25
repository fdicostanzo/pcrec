# meas.py BIN PATFILE(json list of [pattern, opts]) OUT [seed]
import sys,json,re,subprocess,os,random,tempfile,itertools
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/ceiling'
B,PF,OUT=sys.argv[1:4]
D=tempfile.mkdtemp(dir=S,prefix='m')
def letters(p):
    q=re.sub(r'\\[xuNpPgkKQEQCRXz]|\(\?[<P:=!>|&DR^imsxnJU0-9+-][^)a-z]*|\{[\d,]*\}|\\[dwshvDWSHVbBAZzG]|\(\*\w+\)','',p)
    out=[]
    for c in q:
        if ord(c)<127 and (c.isalnum() or c in ' ,"\'-_/<>@.=&;') and c not in out: out.append(c)
    if '\\d' in p: out.append('1')
    if '\\s' in p: out.append(' ')
    if not out: out=['a','b']
    return out[:5]
def words(p):
    L=letters(p); rnd=random.Random(p)
    ws=[c for c in L]+[a+b for a in L[:4] for b in L[:4] if a!=b]
    ws+=[''.join(t) for t in itertools.product(L[:2],repeat=3)]
    for k in(3,4,5,7,9): ws+=[''.join(rnd.choice(L) for _ in range(k)) for _ in range(3)]
    return list(dict.fromkeys(ws)),L
def one(iv):
    i,(p,opts)=iv
    d=f'{D}/{i}'; os.mkdir(d)
    r=subprocess.run(['timeout','60',B,'-p','rx','--features','all',*opts,'-o',d+'/gen.c','--pattern',p],capture_output=True,text=True)
    if r.returncode: return [p,opts,'refused',r.stderr.strip()[-120:]]
    t=open(d+'/gen.c').read(); m=re.search(r'\.subject_ceiling = (-?\d+)',t); c=int(m[1])
    if '_CALLOUT' in t and 'rx_callout' in t: pass
    if len(t)>1500000: return [p,opts,'big',c]
    r=subprocess.run(['timeout','200','gcc','-O2','-w','-I',d,'-o',d+'/t',S+'/drv.c',d+'/gen.c'],capture_output=True,text=True)
    if r.returncode: return [p,opts,'cc',r.stderr[:200]]
    ws,L=words(p)
    r=subprocess.run([W+'/scripts/watchdog','-s','15','-m','500m','-c','12','-S','ceil','--',d+'/t','0',''.join(L[:3])+'!',*ws],capture_output=True,text=True)
    o=r.stdout.split()
    return [p,opts,'ok' if r.returncode==0 else 'rc%d'%r.returncode,int(o[0]) if o else c,int(o[1]) if o else None,*(o[2:])]
W='/home/pcrec/projects/pcrec/worktrees/ceiling'
P=json.load(open(PF))
with ThreadPoolExecutor(3) as ex: rows=list(ex.map(one,enumerate(P)))
json.dump(rows,open(OUT,'w'))
bad=[r for r in rows if r[2]=='ok' and r[4]!=-1 and (r[3]==0 or r[4]<=r[3]) and r[3]!=1]
print(len(rows),'by status',{s:sum(r[2]==s for r in rows) for s in {r[2] for r in rows}},'give up at or below the stamp:',len(bad))
