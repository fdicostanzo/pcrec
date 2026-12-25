"""which ordinary patterns run as a small table machine today: every plain `pattern` line of tests/**/*.rxt and every bench pattern file
usage: survey.py OUT.tsv   (one process; the bench is only read)"""
import sys,os,re,glob,subprocess
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(H+'/../../../..');B='/home/pcrec/projects/pcrec-bench/bench'
src={}
for f in sorted(glob.glob(W+'/tests/**/*.rxt',recursive=True)):
    for l in open(f,errors='replace'):
        if l.startswith('pattern '):src.setdefault(l[8:].rstrip('\n'),os.path.relpath(f,W))
for f in sorted(glob.glob(B+'/*/patterns/*.rx')):
    try:src.setdefault(open(f).read().rstrip('\n'),'bench/'+os.path.relpath(f,B))
    except UnicodeDecodeError:pass
out=open(sys.argv[1],'w');n=0
for p,f in src.items():
    if '\0' in p or '\n' in p or not p:continue
    try:r=subprocess.run([W+'/build/pcrec','--features','all','-p','rx','-o','-','--pattern',p],capture_output=True,text=True,timeout=10,errors='replace')
    except subprocess.TimeoutExpired:continue
    if r.returncode:continue
    c=r.stdout
    def st(k):
        m=re.search(r'#define RX_%s "?([^"\n]*)'%k,c);return m[1] if m else '-'
    if st('ENGINE')!='dfa':continue
    def ns(w):
        m=re.search(r'rx_%s_next_state\[(\d+)\]'%w,c);k=re.search(r'rx_%s_byte_class\[256\] = \{([^}]*)\}'%w,c)
        if not m:return 0
        return int(m[1])//(max(map(int,k[1].replace('\n','').strip().rstrip(',').split(',')))+1) if k else -1
    n+=1;out.write('\t'.join([str(ns('forward')),str(ns('reverse'))]+[st('DFA_'+x) for x in('SCAN','PREFILTER','TABLE','SCAN_EDGE','START')]+[st('REQ_WHY'),f,p])+'\n')
print(len(src),'patterns',n,'dfa')
