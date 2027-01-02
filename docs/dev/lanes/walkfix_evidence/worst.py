"""gcc's time on the lists just under PCREC_MAX_ATTEMPT_DFA_CELLS (ruling R-11): each family's largest list, up to 600 words, that is still a DFA; the compiler's own CPU seconds, stopped at 60.   worst.py MAIN NEW SCRATCH"""
import sys,re,subprocess,resource,os
H=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path[:0]=[H]; import most
S=sys.argv[3]; M,N=sys.argv[1:3]
def cpu(cc):
    a=resource.getrusage(resource.RUSAGE_CHILDREN); r=subprocess.run(['bash','-c','ulimit -t 60; exec %s -w -std=gnu11 -O2 -c -o %s/wo.o %s/wo.c'%(cc,S,S)],capture_output=True); b=resource.getrusage(resource.RUSAGE_CHILDREN); return '%.1f%s'%(b.ru_utime+b.ru_stime-a.ru_utime-a.ru_stime,'' if r.returncode==0 else ' stopped')
def size(): return os.path.getsize(S+'/wo.c')//1000
for enc in ('byte','utf8'):
    for f in most.FAM:
        o=['-e',enc]; n=most.most((N,o,f,'^.*(?:%s)')); w=most.words(f)[:int(n.strip('+'))]; p='^.*(?:%s)'%'|'.join(w); out=[]
        for b in (N,M):
            t=subprocess.run([b,'-p','rx','--features','all',*o,'-o',S+'/wo.c','--pattern',p],capture_output=True); e='DFA' if b'RX_ENGINE "dfa"' in open(S+'/wo.c','rb').read() else 'VM'; out.append('%s %d kB, gcc 15 %s s, gcc 14 %s s'%(e,size(),cpu('gcc'),cpu('gcc-14')))
        print('%-5s %-16s %4s words: now %s; main %s'%(enc,f,n,*out),flush=True)
