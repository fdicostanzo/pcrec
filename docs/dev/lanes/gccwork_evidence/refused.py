import sys,collections,subprocess
from concurrent.futures import ThreadPoolExecutor
import os; E=os.path.dirname(os.path.abspath(__file__))   # refused.py SCRATCH: why --engine=dfa refuses, over real.py's population
sys.path.insert(0,E)
import real
def one(x):
    w,(o,p)=x
    try:r=subprocess.run([real.PCREC,'-p','rx','--features','all','--warn-emit-bytes=0',*o,'--engine=dfa','-o','-','--pattern',p],capture_output=True,timeout=60)
    except Exception as e:return ('timeout',w,p)
    m=r.stderr.decode('latin-1').strip().split('\n')[-1]
    return ('ok' if r.returncode==0 else 'finish limit' if "cannot report" in m and 'over a limit' in m else 'search limit' if 'too complex' in m or 'too large' in m or 'more than' in m else 'other',w,p[:90],m[:220])
with ThreadPoolExecutor(2) as ex:R=list(ex.map(one,real.population()))
print(collections.Counter(r[0] for r in R))
for r in R:
    if r[0]=='finish limit' or r[0]=='timeout':print(*r)
