#!/usr/bin/env python3
# census.py BIN -- lane letterrate: LMWALK why / NEXT hunt over corpus + bench, row passed (LR_PASS) and not.
import os,sys,subprocess,collections,json,concurrent.futures as cf,re
W='/home/pcrec/projects/pcrec/worktrees/letterrate';S='/var/tmp/pcrec-pcrec/scratch/letterrate'
sys.path.insert(0,W+'/scripts')
import cls_identity as ci
B=sys.argv[1]
blocks=ci.corpus_blocks(B,W,30)
pats=collections.OrderedDict()
for rel,p,fl,ft,enc,eng in blocks: pats.setdefault((p,ci.flag_tuple(fl)),('corpus',rel))
bn=0
BR='/home/pcrec/projects/pcrec-bench/bench'
for d in sorted(os.listdir(BR)):
    pd=BR+'/'+d+'/patterns'
    if not os.path.isdir(pd):continue
    for fn in sorted(os.listdir(pd)):
        if fn.endswith('.rx'):
            p=open(pd+'/'+fn,'rb').read()
            if p.endswith(b'\n'):p=p[:-1]
            bn+=1
            k=(p,())
            if k not in pats: pats[k]=('bench',d+'/'+fn)
            else: pats[k]=(pats[k][0]+'+bench',d+'/'+fn)
work=[(p,fl,src,enc,mode) for (p,fl),src in pats.items() for enc in ('byte','utf8') for mode in ('default','nc')]
print('patterns',len(pats),'bench files',bn,'compiles',len(work),file=sys.stderr)
def run(a):
    i,(p,fl,src,enc,mode)=a
    def one(pas):
        o='%s/c/%d_%d.c'%(S,i,pas)
        cmd=[B,'-p','rx','-e',enc,'--features','all','-o',o]+(['-i'] if 'i' in fl else [])+(['--no-captures'] if mode=='nc' else [])+['--pattern',p]
        env=dict(os.environ,PCREC_LMWALK_TRACE='1');
        if pas:env['LR_PASS']='1'
        try:r=subprocess.run(cmd,capture_output=True,env=env,timeout=60)
        except subprocess.TimeoutExpired:return None
        err=r.stderr.decode('latin1')
        L=[l.split('\t') for l in err.splitlines() if l.startswith(('LMWALK','LRCF'))]
        why=[l for l in L if l[0]=='LMWALK']
        res={'rc':r.returncode,'why':why[-1][1] if why else None,'at':why[-1][2] if why else None}
        if why:
            res['cf']=[l for l in L if l[0]=='LRCF'][-1][1:]  if any(l[0]=='LRCF' for l in L) else None
            at=int(why[-1][2].split('=')[1])
            for l in L:
                if l[0]=='LMWALK-RARITY' and l[1]=='at=%d'%at: res['h']=int(l[2].split('=')[1])
        if r.returncode==0:
            c=open(o).read()
            res['scan']=(re.search(r'RX_DFA_SCAN "([^"]*)"',c) or [0,'-'])[1]
            res['pf']=(re.search(r'RX_DFA_PREFILTER "([^"]*)"',c) or [0,'-'])[1]
            res['eng']=(re.search(r'RX_ENGINE "([^"]*)"',c) or [0,'-'])[1]
        for f in (o,o[:-2]+'.h'):
            if os.path.exists(f):os.remove(f)
        return res
    a0=one(0)
    out={'i':i,'pat':p.decode('latin1'),'flags':fl,'src':src,'enc':enc,'mode':mode,'base':a0}
    if a0 and a0.get('why') and a0['why'].startswith('next-landmark'): out['pass']=one(1)
    return out
with cf.ThreadPoolExecutor(6) as ex, open(S+'/census.jsonl','w') as f:
    for r in ex.map(run,enumerate(work)): f.write(json.dumps(r)+'\n')
