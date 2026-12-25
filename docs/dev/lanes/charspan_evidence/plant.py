"""control of cases.py: a planted fault must go red. fault: a broken byte is taken as a member of every set that holds U+2028 (a negated class). usage: plant.py OUTDIR"""
import sys,os,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cs,one,cases
O=sys.argv[1];os.makedirs(O,exist_ok=True);one.O=O;good=cs.Kinds.__init__
def bad(k,tree):
    good(k,tree);S=[];cs.walk(tree,lambda t:S.append(t[1]) if t[0]=='c' and t[1] not in S else None)
    probe=max(k.vec[:k.charkinds],key=sum)
    k.vec[k.BADL]=k.vec[k.BADC]=probe
for nm,f in(('as built',good),('planted',bad)):
    cs.Kinds.__init__=f;cs.PLANT=nm=='planted'
    for j,p in enumerate((r'[^\p{L}]+',r'.+',r'[^\p{L}é@]+@')):
        x,i=one.build('p%d'%j,p,[('utf8','code',1),('utf8','row',1)],today='only');t=O+'/t%d'%j;cases.texts(t,j,pat=p)
        for w in('legal','broken'):
            r=subprocess.run([x,'answers',t+'.'+w,p,'-'],capture_output=True,text=True).stdout.splitlines()
            print(nm,p,w,[int(l.split()[-1]) for l in r if 'from today' in l],flush=True)
