"""r62build: the kit's B-walk-table text against loopmend's timed text (arms.py), per pattern of a TSV
(columns id src flags cmps ... pattern, escaped). For each: BASE and TIP compile; on BASE arms.find gives the loop and its
compares; TIP must be BASE with the loop replaced by arms.loop() and arms.table() added at file scope, iff cmps >= FLOOR;
else TIP == BASE. Usage: python3 -I textcheck.py LMDIR BASE_PCREC TIP_PCREC TSV OUTDIR FLOOR"""
import os,re,subprocess,sys
LM,BP,TP,TSV,OUT,FLOOR=sys.argv[1:7];FLOOR=int(FLOOR);sys.path.insert(0,LM)
import arms
from pop0 import args
os.makedirs(OUT,exist_ok=True)
def comp(p,fl,pat,tag):
    f=f'{OUT}/x.c';r=subprocess.run([p,*args(fl),'-o',f,'--pattern',pat],capture_output=True,timeout=120)
    if r.returncode:return None
    return open(f).read()
bad=0;n=0;moved=0;by={}
for l in list(open(TSV))[1:]:
    c=l.rstrip('\n').split('\t');fl=c[2] if c[2]!='-' else '';pat=c[-1].encode().decode('unicode_escape').encode('latin-1')
    b=comp(BP,fl,pat,'b');t=comp(TP,fl,pat,'t')
    if b is None or t is None:print('NOCOMPILE',c[0]);bad+=1;continue
    n+=1;r=arms.find(b);k=r['n'] if r else -1
    exp=b
    if r and r['h'] and k>=FLOOR:
        a,e=r['m'].span();exp=b[:a]+arms.loop(r)+b[e:]
        tl=arms.table(r)
        if tl not in t:print('NOTABLE',c[0],k);bad+=1;continue
        t=t.replace(tl,'',1);moved+=1
    by.setdefault(k,[0,0]);by[k][0]+=1;by[k][1]+=exp!=b
    if t!=exp:
        bad+=1;print('DIFF',c[0],'cmps',k,'tsv',c[3])
    elif str(k)!=c[3]:print('CMPS-DIFFER',c[0],k,c[3])
print('patterns',n,'moved',moved,'bad',bad,'by-cmps',sorted(by.items()))
sys.exit(1 if bad else 0)
