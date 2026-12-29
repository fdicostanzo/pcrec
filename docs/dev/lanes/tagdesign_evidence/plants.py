"""every planted mistake: which named patterns turn red (all of them, the shortest first), and how many of each population do.   plants.py [plant ..]"""
import os,sys,subprocess,re
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import tagmodel as M
POP=[('named',),('big',),('cases',),('family',),('page','21','1500'),('anchored','21','1500')]
def run(a):
    p,k=a;q=subprocess.run([sys.executable,H+'/lab.py',*k],capture_output=True,text=True,env=dict(os.environ,PLANT=p,SHOW='9999',J='2',OUT=os.environ.get('OUT','/var/tmp/pcrec-pcrec/scratch/tagdesign2')+'/pl_'+(p or 'none')+k[0]))
    m=re.search(r'with a wrong answer (\d+)',q.stdout);return(m[1] if m else 'ERROR '+q.stderr[-200:]),sorted((l.split('\t')[2] for l in q.stdout.splitlines() if l.startswith('WRONG')),key=len)
W=sys.argv[1:] or ['']+list(M.PLANTS);J=[(p,k) for p in W for k in POP]
with ThreadPoolExecutor(4) as P:R=dict(zip(J,P.map(run,J)))
print('plant','what',*(k[0] for k in POP),'named patterns that catch it',sep='\t')
for p in W:print(p or '(none)',M.PLANTS.get(p,'nothing planted'),*(R[(p,k)][0] for k in POP),'  '.join(R[(p,POP[0])][1]) or '-',sep='\t')
if any(R[(p,POP[0])][0]=='0' for p in W if p) or any(R[('',k)][0]!='0' for k in POP if '' in W):sys.exit('RED')
