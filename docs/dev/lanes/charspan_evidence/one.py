"""point 1: one choice at a time. usage: one.py OUTDIR [keys]   -> counts.tsv there"""
import sys,os,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import cs
O=None;keys='abcdefg'
W=os.path.abspath(H+'/../../../..');T=os.environ.get('CS_TEXTS','/var/tmp/pcrec-pcrec/scratch/charspan/t')
TR='/var/tmp/pcrec-pcrec/scratch/wclassdesign4/proto11/build/pcrec'
TE={**os.environ,"WC_A3":"1","WC_LINES":"12,12,68,227,0","WC_SEGIX":"1","WC_GRET":"1","WC_YSIZE":"both","WC_S14F":"1","WC_A2":"p","WC_LAND":"1"}
def cc(f):subprocess.run(['gcc','-O2','-w','-c',f+'.c','-o',f+'.o'],check=True);return f+'.o'
FORMS=[(t,r,s) for t in('utf8','cp','trial') for r in('code','row') for s in(1,0)]
def build(k,p,forms=FORMS,today=True,ucp=False):
    # a form is (test, rep, span) or (test, rep, span, front)
    d=O+'/'+k;os.makedirs(d,exist_ok=True);fs=[];ob=[]
    if today:
        for tag,b,x,e in(('today',W+'/build/pcrec',[],None),('vm',W+'/build/pcrec',['--engine=vm'],None),('trial',TR,[],TE))[:1 if today=='only' else 3]:
            r=subprocess.run([b,'--features','all','-p',tag,'--encoding=utf8',*(['--ucp'] if ucp else[]),*x,'-o',d+'/'+tag+'.c','--pattern',p],capture_output=True,text=True,env=e)
            if r.returncode:print(k,tag,'REFUSED',r.stderr[-200:]);continue
            fs.append(tag+'_search');ob.append(cc(d+'/'+tag))
    for t,r,s,*fr in forms:
        fr=fr[0] if fr else 1
        nm=f'{t}_{r}_{"span" if s else "flat"}'+('' if fr==1 else f'_{fr}');i={}
        open(f'{d}/{nm}.c','w').write(cs.emit(p,nm,t,r,s,fr,ucp=ucp,info=i));fs.append(nm+'_s');ob.append(cc(f'{d}/{nm}'))
    open(d+'/list.h','w').write(''.join(f'V({f})\n' for f in fs))
    subprocess.run(['gcc','-O2','-w','-I'+d,H+'/drv.c',*ob,'-lpcre2-8','-o',d+'/x'],check=True);return d+'/x',i
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);keys=sys.argv[2] if len(sys.argv)>2 else keys
    out=open(O+'/counts.tsv','a')
    for k in keys:
        x,i=build(k,cs.SEVEN[k])
        r=subprocess.run([x,'count',*[T+'/'+t for t in sorted(os.listdir(T))]],capture_output=True,text=True)
        for l in r.stdout.splitlines():out.write(k+'\t'+l+'\n')
        out.flush();print(k,i,r.returncode,flush=True)
