"""compile cost (user instructions of one compile, perf stat; not time) and object bytes (from build.py's rows) of today against the one-pass search, on the timed patterns.
usage: cost.py OUT.tsv      env J, BUILD (default scratch/carettime/b).   A tie-break for reading: the largest are listed with their patterns."""
import os,sys,csv,subprocess,re,statistics as st,collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True;H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');B=os.environ.get('BUILD','/var/tmp/pcrec-pcrec/scratch/carettime/b');csv.field_size_limit(1<<24)
R=[r for r in csv.DictReader(open(B+'.rows.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if not r['why']]
def cost(r,tool,*x):
    p=r['pat'].encode('latin1').decode('unicode_escape').encode('latin1')
    q=subprocess.run(['perf','stat','-x,','-e','instructions:u','timeout','60',W+'/build/'+tool,*x,'-p','rx','--features','all','-e',r['enc'],'-o','-','--pattern',p],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,errors='replace')
    m=re.search(r'^(\d+),,instructions',q.stderr,re.M);return int(m[1]) if m and q.returncode==0 else 0
def one(r):return r,cost(r,'pcrec-harness'),cost(r,'pcrec-harness','--harness=one-pass-caret')
D=collections.defaultdict(list)
with open(sys.argv[1],'w') as f,ThreadPoolExecutor(int(os.environ.get('J','4'))) as ex:
    f.write('grp\tenc\tmoved\tcompile_today\tcompile_new\tobject_today\tobject_new\tpattern\n')
    for r,a,b in ex.map(one,R):
        x,y=map(int,r['size'].split());f.write('\t'.join(map(str,(r['grp'],r['enc'],r['moved'],a,b,x,y,r['pat'])))+'\n')
        g=r['grp'] if r['moved']=='1' else r['grp']+' (not moved)'
        if a and b:D[g,r['enc'],'compile'].append((b/a,a,b,r['pat']))
        else:print('no count',r['grp'],r['enc'],a,b,r['pat'])
        D[g,r['enc'],'object'].append((y/x,x,y,r['pat']))
for k,v in sorted(D.items()):
    v.sort();print('%-22s %-5s %-8s n %3d  median %.2f  largest %.2f  %d -> %d  %s'%(*k,len(v),st.median(x[0] for x in v),*v[-1][:3],v[-1][3][:70]))
print('COST COMPLETE',len(R))
