"""states, registers, operations of the large patterns under each identity.   IDENTS=thread,tag,value sizes.py [name ..]"""
import os,sys,time,subprocess
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');sys.path.insert(0,H)
import big
for id in os.environ.get('IDENTS','thread').split(','):
    print('# identity',id)
    for n,f,p,o,_ in big.rows():
        if sys.argv[1:] and n not in sys.argv[1:]:continue
        q=subprocess.run([W+'/scripts/watchdog','-s','120','-m','4g','-c','120','-S','tagsize','--','python3',H+'/tagmodel.py','size',f,p.decode()],capture_output=True,text=True,env=dict(os.environ,IDENT=id,RAWCAP='20000',PCRE='1'))
        l=[x for x in q.stdout.splitlines() if x.strip()];print(n,'groups=%d'%(p.replace(b'(?:',b'').replace(b'\\(',b'').count(b'(')),l[-1] if l else 'watchdog rc %d (over 120 s or 4 GB)'%q.returncode,sep='\t');sys.stdout.flush()
