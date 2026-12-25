import json,sys,subprocess,os,re,tempfile
from concurrent.futures import ThreadPoolExecutor
S='/var/tmp/pcrec-pcrec/scratch/needbyte'
b,inp,out=sys.argv[1:4]; sel=sys.argv[4] if len(sys.argv)>4 else 'dominated'; extra=sys.argv[5:]
R=[r for r in json.load(open(inp)) if sel=='all' or r['REQ_WHY']==sel]
D=tempfile.mkdtemp(dir=S)
def one(ir):
    i,r=ir; c=f'{D}/{i}.c'; x=f'{D}/{i}.x'
    p=r['p'].encode('latin1')
    a=subprocess.run(['nice',b,'-p','rx','--features','all','-e',r['enc'],*extra,'-o',c,'--pattern',p],capture_output=True)
    if a.returncode: return None
    g=subprocess.run(['nice','gcc','-O2','-w','-D_GNU_SOURCE',f'-DART="{c}"','-o',x,f'{S}/drv.c'],capture_output=True)
    if g.returncode: r['lv']='gcc'; return r
    al=set(b'a \nz')|{ch for ch in p if ch not in b'\\()[]{}?*+|^$.' }
    if r['enc']=='utf8': al={ch for ch in al if ch<128}
    q=r['REQ_BYTE']; q=q if q and re.fullmatch(r'\d+',q) else '-1'
    run=r['REQ_RUN'] or 'none'
    run=run if re.fullmatch(r'([0-9a-f]{2})+',run) else '-'
    al=sorted(al)[:14]
    try: o=subprocess.run([x,q,run,bytes(al).hex()],capture_output=True,timeout=60).stdout.decode().strip().split('\t')
    except Exception: o=['timeout']
    r['lv']=o[0]; r['txt']=o[1:]; 
    for f in (c,x): os.unlink(f)
    return r
with ThreadPoolExecutor(3) as ex: res=[r for r in ex.map(one,enumerate(R)) if r]
json.dump(res,open(out,'w'))
