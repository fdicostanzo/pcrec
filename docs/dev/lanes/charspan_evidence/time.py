"""OWED timing: cycles a byte, best of 9, pinned, for the programs one.py built (both text sets). a cell where any form takes over 300 instructions a byte is left out.
usage: time.py [--dry]      -> scratch/charspan/time.tsv: set, pattern, text, form, matches, hash, cycles/byte ; load is noted first and last"""
import subprocess,collections,os,sys
S='/var/tmp/pcrec-pcrec/scratch/charspan';E=os.path.dirname(os.path.abspath(__file__));J=[]
for st,cf,tx in(('one','one_counts.tsv','t'),('one2','two_counts.tsv','t2')):
    m=collections.defaultdict(float)
    for l in open(E+'/'+cf):f=l.split('\t');m[f[0],f[1]]=max(m[f[0],f[1]],float(f[5]))
    for k in 'abcdefg':
        t=[f'{S}/{tx}/{x}' for (a,x),v in sorted(m.items()) if a==k and v<300 and x not in('nolett',)]
        if t and os.path.exists(f'{S}/{st}/{k}/x'):J.append((st,k,f'{S}/{st}/{k}/x',t))
n=sum(len(j[3]) for j in J)
if '--dry' in sys.argv:print(len(J),'programs',n,'cells');sys.exit(0)
with open(S+'/time.tsv','w') as o:
    print('load',os.getloadavg())
    for st,k,x,t in J:
        for y in t:
            r=subprocess.run(['taskset','-c','6',x,'time',y],capture_output=True,text=True)
            for l in r.stdout.splitlines():o.write(f'{st}\t{k}\t{l}\n')
            print('cell',st,k,os.path.basename(y),'rc',r.returncode,'load %.1f'%os.getloadavg()[0],flush=True)
    print('load',os.getloadavg())
print('time.py COMPLETE cells %d'%n)
