"""point 4: is the table's pick the best measured form? today's artifact, and the character form as code and as rows, instructions a byte on five texts, bytes of object.
usage: measure.py SIM.tsv OUTDIR FIRST LAST     -> appends to OUTDIR/measure.tsv (one chunk; a chunk is about a minute)"""
import sys,os,random,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cs,one
O=sys.argv[2];os.makedirs(O,exist_ok=True);one.O=O;TX=['english','russian','thai','mixed','nolett']
r=random.Random(3);P=[]
R=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
for pop,want in(('corpus',110),('generated',130)):
    q=[x for x in R if (x[0]=='generated')==(pop=='generated') and x[10]=='-' and x[13] not in('excluded','start-anchored')];r.shuffle(q);n=0
    for x in q:
        try:cs.P(x[1].removeprefix('(*UCP)'),x[2]=='ucp')
        except Exception:continue
        P.append(x);n+=1
        if n>=want:break
def osz(f):return sum(map(int,subprocess.run(['size',f],capture_output=True,text=True).stdout.split('\n')[1].split()[:2]))
if __name__=='__main__':
    out=open(O+'/measure.tsv','a')
    for x in P[int(sys.argv[3]):int(sys.argv[4])]:
        p=x[1].removeprefix('(*UCP)');u=x[2]=='ucp' or p!=x[1]
        try:b,i=one.build('m',p,[('utf8','code',1),('utf8','row',1)],today='only',ucp=u)
        except (cs.No,cs.TooMany,subprocess.CalledProcessError) as e:out.write('\t'.join([x[0],x[1],x[2],'FAILED',str(e)[:60]])+'\n');continue
        z=[osz(f'{O}/m/{n}.o') for n in('today','utf8_code_span','utf8_row_span')]
        try:c=subprocess.run([b,'count',*[one.T+'/'+t for t in TX]],capture_output=True,text=True,timeout=60).stdout.splitlines()
        except subprocess.TimeoutExpired:out.write('\t'.join([x[0],x[1],x[2],'FAILED','over 60 s'])+'\n');continue
        D={}
        for l in c:q=l.split('\t');D.setdefault(q[0],[]).append(q)
        s=[k.split('#define TODAY_')[1] for f in('c','h') for k in open(f'{O}/m/today.{f}') if k.startswith(('#define TODAY_ENGINE ','#define TODAY_DFA_SCAN ','#define TODAY_DFA_PREFILTER ','#define TODAY_REQ_WHY ','#define TODAY_VM_START_SCAN '))]
        st=';'.join(sorted(set(k.strip().replace('"','').split(' ',1)[1] for k in sorted(set(s)))))
        for t,v in D.items():out.write('\t'.join([*x[:5],x[7],x[8] or'0',x[9],x[13],st,t,v[0][2],*map(str,z),*[q[4]+('' if q[2:4]==v[0][2:4] else'!') for q in v],*[q[5] for q in v]])+'\n')
        out.flush()
