import subprocess,sys,re,os
R=sys.argv[1];n=0;bad=0
def go(t,p,e,x):
    r=subprocess.run(['timeout','60',t+'/build/pcrec','-p','rx','--features','all','-fno-comments','-e',e,*x,'-o',R+'/coord/cls/rx.c','--pattern',p],capture_output=True)
    if r.returncode: return ('REFUSED',),''
    c=open(R+'/coord/cls/rx.c',encoding='latin1').read();s=dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"',c))
    return (s.get('ENGINE'),s.get('VM_PREFILTER'),s.get('DFA_SCAN'),s.get('COMPOUND')),c
os.makedirs(R+'/coord/cls',exist_ok=True)
for f,e,x in [('lim','byte',[]),('look','byte',[]),('look8','utf8',[]),('ms','utf8',[]),('ms','utf8',['--size-cap=refuse']),('lim','byte',['--engine=dfa']),('look','byte',['--engine=dfa']),('lim','byte',['-fprefilter'])]:
    for p in open(R+'/unit/'+f+'.txt',encoding='latin1').read().split('\n'):
        if not p: continue
        a,ca=go(R+'/OLD',p,e,x);b,cb=go(R+'/coord/V',p,e,x);n+=1
        w=(a[0]!='REFUSED' and b[0]=='REFUSED') or (a[0]=='dfa' and b[0]=='vm') or (a[0]=='vm'==b[0] and a[1]!='none' and b[1]=='none')
        bad+=w
        if w: print('LOSS',f,e,x,p[:90],a,b)
print(n,'compiled pairs,',bad,'losses')
