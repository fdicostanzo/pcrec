"""corp.py: distinct corpus patterns of tree M plus generated lookbehind shapes; compile(bin,args,pat)->(rc,C,stderr)"""
import sys,subprocess,os,pickle
S='/var/tmp/pcrec-pcrec/scratch/looklocdes2/'
sys.path.insert(0,S+'N/scripts')
def corpus():
    f=S+'corpus.pkl'
    if not os.path.exists(f):
        import emit_sweep as es
        pickle.dump(sorted({p for _,_,p in es.enumerate_corpus(S+'N/build/pcrec',S+'N',30)},key=str),open(f,'wb'))
    return pickle.load(open(f,'rb'))
GEN=[a+b+c+d for a in ['(?<=foo)','(?<=f)','(?<=\\x00\\x01)','(?<=qz)','(?<=a{32})','(?<=é)','(?<=(foo))','(?<!x)(?<=te)','(?<=[xy]z)'] for b in ['','b','[ab]','bar','\\d*','a?'] for c in ['','\\w*','.{0,3}'] for d in ['','(?=bar)','(?=b)','quux','(?:z.|.z)','(?=abc)$','[ab](?=bar)']]
A30=['-I',S+'N/docs/dev/lanes/u8bench_evidence/analyses','--analysis','u8g2s30']
CFG={'uflat':['-e','utf8','-I',S+'an','--analysis','u8flat'],'byte':['-e','byte'],'utf8':['-e','utf8'],'u30':['-e','utf8']+A30,'vm':['-e','byte','--engine=vm'],'vmu8':['-e','utf8','--engine=vm'],
 'fpf':['-e','byte','--engine=vm','-fprefilter'],'nohand':['-e','byte','-fno-req-handoff'],'norun':['-e','byte','-fno-req-run'],'nobyte':['-e','byte','-fno-req-byte'],'nofold':['-e','utf8','-fno-req-run-fold']}
def comp(b,args,p,extra=(),env=None):
    if isinstance(p,str): p=p.encode('utf-8','surrogateescape')
    try: r=subprocess.run([b.encode(),b'--features',b'all',b'-p',b'rx']+[a.encode() for a in args]+[a.encode() for a in extra]+[b'--pattern',p],capture_output=True,timeout=30,env=env)
    except subprocess.TimeoutExpired: return 'TO',b'',b''
    except ValueError: return 'NUL',b'',b''
    return r.returncode,r.stdout,r.stderr
