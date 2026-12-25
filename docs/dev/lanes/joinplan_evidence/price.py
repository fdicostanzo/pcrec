#!/usr/bin/env python3
"""joinplan: each whole path of a sample, built and run: user instructions of find-all on three 8 KB texts, answers on 1,500 short
subjects (hash), so (1) a path that answers differently from today's is seen, (2) step by step and whole choice can be compared.
  BASE=.. TESTS=.. BENCH=.. J=2 python3 -B price.py FULL.jsonl OUT.jsonl EVERY OFFSET MAXPATHS"""
import json,os,random,re,subprocess,sys,tempfile,hashlib
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import paths as P
S=os.environ['SCR'];LOG=open(os.path.join(D,'drv.c'),'rb')
WORDS=b"the error at line 42 of server.log: connection to 10.0.0.7 lost, user=alice@example.com retry in 30s; see http://a.example/x?id=7 and [note] or \"quoted text\" (a, b) foo bar cat color 2026-12-25T10:11:12Z".split(b' ')
def texts(p,u8,r):
    al=[bytes([c]) for c in sorted(set(p)) if c<128 and (chr(c).isalnum() or c in b' _-@.:;,#<>"/\'')] or [b'a']
    if u8:al+=[x.encode() for x in {c for c in p.decode('utf8','ignore') if ord(c)>127}]
    lit=re.findall(rb'[A-Za-z0-9]{2,}',re.sub(rb'\\.|\{[^}]*\}|\(\?[a-zA-Z<!=:]*','(?:' and b' ',p))
    pool=al*3+lit*2+[b' ',b'\n',b'a',b'1']
    prose=b''
    while len(prose)<8192:prose+=r.choice(WORDS)+(b'\n' if r.random()<.1 else b' ')
    dense=b''
    while len(dense)<8192:dense+=r.choice(pool)
    mix=b''
    while len(mix)<8192:mix+=b''.join(r.choice(pool) for _ in range(12)) if r.random()<.15 else r.choice(WORDS)+b' '
    sh=[b''.join(r.choice(pool) for _ in range(r.randint(0,14))) for _ in range(1500)]
    return [prose,mix,dense],sh
def one(a):
    rec,mx=a
    k=(rec['p'].encode('latin-1'),rec['fl'],'' if rec['enc']=='byte' else rec['enc'],rec['bo']);u8=rec['enc'].startswith('utf')
    d=tempfile.mkdtemp(dir=S+'/w');r=random.Random(rec['i'])
    T,sh=texts(k[0],u8,r);fs=[]
    for i,t in enumerate(T):open(f'{d}/t{i}','wb').write(t);fs.append(f'{d}/t{i}')
    open(d+'/s','wb').write(b''.join(x.replace(b'\0',b'')+b'\0' for x in sh))
    seen={};out=[]
    for ban,q in rec['paths']:
        if q['rc']!=0 or q['h'] in seen or len(seen)>=mx:continue
        seen[q['h']]=1;n=len(seen)
        o=P.run(k,ban,text=True)
        if o['rc']!=0:continue
        c=f'{d}/{n}.c';t=re.sub(r'#include "[^"]*"','',o['t']) if 0 else o['t']
        # self-contained: write source and header with -o
        env=dict(os.environ);env['JP_BAN']=','.join(ban);ex=['-fno-req-handoff'] if any(b.startswith('handoff') for b in ban) else []
        subprocess.run(P.base(k)+ex+['-o',c,'--pattern',k[0]],capture_output=True,env=env)
        g=subprocess.run(['gcc','-O2','-w',f'-DART="{c}"','-I',d,'-o',f'{d}/{n}',D+'/drv.c'],capture_output=True)
        if g.returncode:out.append([ban,{'gcc':g.stderr.decode()[:120]}]);continue
        try:x=subprocess.run([f'{d}/{n}',str(int(u8)),d+'/s']+fs,capture_output=True,timeout=20)
        except subprocess.TimeoutExpired:out.append([ban,{'run':'timeout'}]);continue
        out.append([ban,{'rc':x.returncode,'r':[l.split() for l in x.stdout.decode().split('\n') if l],'p':q['p']}])
        os.unlink(f'{d}/{n}')
    return json.dumps({'i':rec['i'],'p':rec['p'],'enc':rec['enc'],'src':rec['src'],'out':out})
if __name__=='__main__':
    ev,of,mx=map(int,sys.argv[3:6]);os.makedirs(S+'/w',exist_ok=True)
    R=[json.loads(l) for l in open(sys.argv[1]) if l.endswith('\n')]
    R=[r for r in R if r['paths'] and len({q['h'] for b,q in r['paths'] if q['rc']==0})>=2 and '(?C' not in r['p'] and not r['bo']]
    R=R[of::ev];print('sample',len(R),flush=True)
    with Pool(int(os.environ.get('J','2'))) as p,open(sys.argv[2],'w') as f:
        for l in p.imap(one,[(r,mx) for r in R]):f.write(l+'\n');f.flush()
    print('DONE')
