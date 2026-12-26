"""counts, no clock: store-to-load conflicts (ls_bad_status2.stli_other, r0224), instructions, taken branches of ONE pass per text and arm.
 stall.py OUT FLAGS [KEY..]    FLAGS: extra gcc flags for every arm ('-' = the night's own objects)"""
import sys,os,csv,subprocess,re
from multiprocessing import Pool
E='/home/pcrec/projects/pcrec/worktrees/tagcensus/docs/dev/lanes/tagcensus_evidence';sys.path.insert(0,E)
import importlib.util
s=importlib.util.spec_from_file_location('tm',E+'/time.py');tm=importlib.util.module_from_spec(s);s.loader.exec_module(tm)
S=tm.S;D='/var/tmp/pcrec-pcrec/scratch/readtimes';out,fl=sys.argv[1:3];keys=sys.argv[3:]
w=D+'/w_'+os.path.basename(out);os.makedirs(w,exist_ok=True)
src=open(E+'/drv.c').read()
src=src.replace('fd[0]=pe(PERF_COUNT_HW_CPU_CYCLES,-1)','fd[0]=raw(0x0224)').replace('fd[2]=pe(PERF_COUNT_HW_BRANCH_MISSES,fd[0])','fd[2]=raw2(0x00c4,fd[0])')
src=src.replace('static double now(void)','static int raw2(uint64_t c,int g){struct perf_event_attr a={0};a.type=PERF_TYPE_RAW;a.size=sizeof a;a.config=c;a.disabled=g<0;a.exclude_kernel=1;a.exclude_hv=1;a.read_format=PERF_FORMAT_TOTAL_TIME_ENABLED|PERF_FORMAT_TOTAL_TIME_RUNNING;return syscall(SYS_perf_event_open,&a,0,-1,g,0);}\n#define raw(c) raw2(c,-1)\nstatic double now(void)')
assert 'raw(0x0224)' in src and 'raw2(0x00c4' in src
open(w+'/drv.c','w').write(src)
def one(r):
    b=f"{S}/b/{r['key']}";d=f"{w}/{r['key']}";os.makedirs(d,exist_ok=True);arms=r['arms'].split();o=[]
    for n in arms:
        if fl=='-':o.append(f'{b}/{n}.o')
        else:subprocess.run(['gcc','-O2','-w',*fl.split(),'-c',f'{b}/{n}.c','-o',f'{d}/{n}.o'],check=True);o.append(f'{d}/{n}.o')
    subprocess.run(['gcc','-O2','-w',f"-DNG={r['ncaps']}",'-Dagain_search=today_search','-I',b,w+'/drv.c',*o,'-lpcre2-8','-o',d+'/x'],check=True)
    z=subprocess.run([d+'/x','time','0','1','1',*[f'{b}/t/{k}' for k in r['texts'].split()]],capture_output=True,text=True)
    return [f"{r['key']}\t{l}\n" for l in z.stdout.splitlines()] if z.returncode==0 else [f"{r['key']}\tFAIL {z.returncode}\n"]
if __name__=='__main__':
    R=[r for r in tm.pats() if not keys or r['key'] in keys]
    with open(out,'w') as f,Pool(2) as p:
        for x in p.imap(one,R):f.writelines(x)
    print('done',len(R))
