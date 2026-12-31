import subprocess,sys,itertools,csv
from concurrent.futures import ThreadPoolExecutor
a,b,W=sys.argv[1:4]
pats=set()
for f in ('tests/bool_ops_d27/cases.tsv','tests/bool_ops/refusals.tsv'):
    for l in open(W+'/'+f,encoding='latin-1'):
        if l[0]!='#': 
            p=l.split('\t')[0]
            if p and '\0' not in p: pats.add(p)
parts=['a+','(a)b','(a+)b','(a)\\1','(a|b)+','\\bab','\\B','(?>a)b','a++','(?1)(a)','^ab','a$','(?=ab)a.','(?<=x)a','\\Gab','a\\Kb','(a){0}b','(?!)','(?:a|b)*a(?:a|b){9}','']
for x,y in itertools.product(parts,parts): pats.add(x+'&'+y)
isl=['\\b(\\w)','\\b\\w+','^\\bfoo','\\bfoo(?=ab)','(a+)\\b','(a)\\1\\b','\\b(?>a)','(\\bfoo)$','\\bfoo\\w+','(?<=ab)\\bx','(a)b\\b(c+)']
arms=[['--engine='+e]+x for e in ('auto','dfa','vm') for x in ([],['-fprefilter'],['--emit-ir'],['-e','utf8','--ucp'],['-e','utf8','--ucp','-fprefilter'],['--no-captures'])]
def one(t):
    p,arm=t
    r=[subprocess.run([x,'-p','rx','--features','all,bool-ops','-o','-',*arm,'--pattern',p],capture_output=True,timeout=60) for x in (a,b)]
    return t,r[0].returncode,(r[0].stdout,r[0].stderr,r[0].returncode)==(r[1].stdout,r[1].stderr,r[1].returncode)
jobs=[(p,m) for p in sorted(pats)+isl for m in arms]
with ThreadPoolExecutor(14) as ex: res=list(ex.map(one,jobs))
bad=[r for r in res if not r[2]]
print(len(pats)+len(isl),'patterns',len(res),'compiles',sum(r[1]==0 for r in res),'ok; differ',len(bad)); print(bad[:10])
