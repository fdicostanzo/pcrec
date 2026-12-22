import random,subprocess,sys,collections,re
import concurrent.futures as cf
S='/var/tmp/pcrec-pcrec/scratch/lmspine'; R=random.Random(20261221)
at=['[a-z]','[a-c]','[0-9]','x','ab','(?:ab)','(?:a|bb)','(?:a(?:b(?:c)))','\\b','\\B','(?=a)','(?!q)','(?<=a)','(?>a|b)','(c)','(?:[a-z][0-9])','\\d','(?i:k)','(?:)','é','[à-é]','(?:x|yy|z{2})','\\K','(?:\\G)?','$','(?:a\\bb)']
q=['','','','+','*','?','{2}','{1,3}','*?','++']
def pat():
    s=''.join(R.choice(at)+R.choice(q) for _ in range(R.randint(1,5)))
    for _ in range(R.randint(1,2)):
        s+=R.choice(['@','#','[@#]','(?:@)','(?:@x)','-','_[0-9]'])+''.join(R.choice(at)+R.choice(q) for _ in range(R.randint(0,2)))
    return s
P=[pat() for _ in range(4000)]
def one(a):
    p,e=a; r=[]
    for b in 'base','new':
        x=subprocess.run([f'{S}/pcrec.{b}','-p','rx','--features','all','-e',e,'-o','-','--pattern',p],capture_output=True,timeout=60)
        r.append((x.returncode,x.stdout,x.stderr))
    m=re.search(rb'LOCATE\S*\s+"([^"]+)"',r[1][1])
    return a,r[0]==r[1],r[1][0],m and m.group(1), b'landmark-walk' in r[1][1]
C=collections.Counter()
with cf.ThreadPoolExecutor(6) as ex:
    for a,same,rc,loc,lm in ex.map(one,[(p,e) for p in P for e in('byte','utf8')]):
        C['same' if same else 'DIFF']+=1; C['rc%d'%rc]+=1; C['landmark %s'%lm]+=1
        if not same: print('DIFF',a)
print(C)
