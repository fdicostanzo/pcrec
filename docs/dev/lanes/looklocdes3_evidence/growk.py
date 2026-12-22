import sys,os; R='/var/tmp/pcrec-pcrec/scratch/crit-looklocdes2-design/'
import tempfile,subprocess; sys.path.insert(0,R+'tree/tests/litscan'); sys.dont_write_bytecode=True
import gate_growth as g
Z='/var/tmp/pcrec-pcrec/scratch/looklocdes3/'; U=['-I','/var/tmp/pcrec-pcrec/scratch/looklocdes2/an','--analysis','u8flat']
CF={'byte':['-e','byte'],'ub':['-e','utf8']+U,'vm':['-e','byte','--engine=vm'],'fpf':['-e','byte','--engine=vm','-fprefilter'],'ubfpf':['-e','utf8','--engine=vm','-fprefilter']+U}
def loads(bn,cfg,env,p,texts,sizes=(2048,4096,8192)):
    with tempfile.TemporaryDirectory(dir=Z) as d:
        q=subprocess.run(['nice',bn,'--features','all','-p','rx']+CF[cfg]+['-o',d+'/rx.c','--pattern',p],capture_output=True,timeout=60,env=dict(os.environ,PROTO_ROW='1',**env))
        if q.returncode: return q.stderr[:100],None
        g.counter(R+'tree',d); c=open(d+'/rx.c').read()
        import re; sc=(re.findall(r'#define RX_DFA_SCAN +"([^"]*)"',c) or ['-'])[0]; en=(re.findall(r'#define RX_ENGINE +"([^"]*)"',c) or ['-'])[0]; row=(re.findall(rb'PROTO row (\S+)',q.stderr) or [b'-'])[-1].decode()
        return (row,en,sc),[[g.loads(d,pre,u,n,suf)[1] for n in sizes] for pre,u,suf in texts]
