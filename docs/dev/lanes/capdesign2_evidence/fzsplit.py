"""r354 critic's generator (crit-capdesign-design/fz.py), kept as written except: the compiler runs under CAPMODE=splitb and
a pattern is kept only when that artifact differs from today's, so every kept one takes the split; EXTRA adds compiler
flags; each binary runs under the watchdog. The answers are libpcre2's.  python3 fzsplit.py TRIAL SEED BATCHES OUTDIR"""
import random,subprocess,sys,os,json
R=os.path.dirname(os.path.abspath(__file__)); TOP=R+"/../../../.."; SP=dict(os.environ,CAPMODE="splitb"); EXTRA=os.environ.get("EXTRA","").split()
BIN=sys.argv[1]; seed=int(sys.argv[2]); nb=int(sys.argv[3]); out=sys.argv[4]; ENG=sys.argv[5] if len(sys.argv)>5 else 'auto'
per=60; rnd=random.Random(seed); os.makedirs(out,exist_ok=True)
def lit(u):
    base=['a','b','c','a','b','[ab]','[^a]','.','\\w','x']
    if u: base+=['é','€','𝄞','K','ſ','[é€]','[éñ]','(?i:k)','(?i:s)','[^é]','(?i:é)','\\x{20AC}']
    else: base+=['(?i:a)','\\d','\\R']
    return rnd.choice(base)
def fixed(d,u): # mostly fixed
    r=rnd.random()
    if d<=0 or r<.34: return lit(u)
    if r<.60: return '('+seq(d-1,u)+')'
    if r<.63: return rnd.choice(['()','(\\b)','(|)','((?=a))','((?<=a))','(^)','($)','(?<n%d>)'%rnd.randrange(999)])
    if r<.72: return '(?:'+seq(d-1,u)+')'+rnd.choice(['{2}','{3}','{1}','{0}','{2}?','{2}+','+','+?','++','{1,2}','{2,}'])
    if r<.78: return '('+seq(d-1,u)+')'+rnd.choice(['{2}','{3}','+','+?','++','{1,3}','{2,4}?'])
    if r<.82: return '(?>'+seq(d-1,u)+')'
    if r<.87: return '('+lit(u)+'|'+lit(u)+')'
    if r<.90: return rnd.choice(['(?=','(?!','(?<=','(?<!'])+rnd.choice(['a','b','ab','c$','^a','[ab]c'])+')'
    if r<.95: return rnd.choice(['\\b','\\B','^','$','\\z','\\Z','\\A','(?m:^)','(?m:$)','\\G'])
    if r<.97: return rnd.choice(['(?1)','(?2)','(?(DEFINE)(b))'])
    return '(?:'+seq(d-1,u)+'|'+seq(d-1,u)+')'
def seq(d,u): return ''.join(fixed(d,u) for _ in range(rnd.choice([1,1,2,2,3])))
def vary(u):
    return rnd.choice(['a*','b+','[ab]*','a?','.*','[^b]*?','(?:ab|c)','(?:a|bc)+','\\w+','b*?','(?:a|)','a{1,3}+','(?>a*)'])
def pat(u):
    s=''
    k=rnd.random()
    parts=[seq(2,u) for _ in range(rnd.choice([1,2,2]))]
    if k<.7: parts.insert(rnd.randrange(len(parts)+1),rnd.choice([vary(u),'('+vary(u)+')','('+vary(u)+seq(1,u)+')']))
    s=''.join(parts)
    if rnd.random()<.1: s=rnd.choice(['^','\\b','\\G','(?m)^'])+s
    if rnd.random()<.12: s+=rnd.choice(['$','\\b','\\z','(?=b)','(?!a)','(?m:$)'])
    if rnd.random()<.08: s='(?i)'+s
    if rnd.random()<.05: s='(?s)'+s
    return s
tot=dict(gen=0,kept=0); seen=set()
for b in range(nb):
    d=f'{out}/b{seed}_{b}'; os.makedirs(d,exist_ok=True); rows=[]; tries=0
    while len(rows)<per and tries<20000:
        tries+=1; u=rnd.random()<.35; p=pat(u)
        if (p,u) in seen or '(' not in p: continue
        seen.add((p,u)); i=len(rows)
        cmd=[BIN,'-p',f'p{i}','--features','all','-e','utf8' if u else 'byte']+EXTRA
        if ENG!='auto': cmd.append('--engine='+ENG)
        try: r=subprocess.run(cmd+['-o',f'{d}/p{i}.c','--pattern',p],capture_output=True,timeout=10,env=SP)
        except subprocess.TimeoutExpired: print('CTIMEOUT',p); continue
        tot['gen']+=1
        if r.returncode:
            if b'internal' in r.stderr: print('INTERNAL',p,r.stderr[:200])
            continue
        h=open(f'{d}/p{i}.h',encoding='latin1').read(); nc=int(h.split(f'#define P{i}_NCAPS ')[1].split()[0])
        if nc<2: continue
        t0=subprocess.run(cmd+['-o',f'{d}/t{i}.c','--pattern',p],capture_output=True,timeout=10)
        if t0.returncode or open(f'{d}/t{i}.c','rb').read().replace(b't%d.h'%i,b'p%d.h'%i)==open(f'{d}/p{i}.c','rb').read(): continue
        rows.append((p,u,nc)); 
    tot['kept']+=len(rows)
    t=open(f'{d}/tab.h','w')
    for i in range(len(rows)): t.write(f'#include "p{i}.h"\n')
    t.write('typedef struct{const char*pat;int utf,nc;int(*search)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);ptrdiff_t(*mcaps)(const rx_ctx*,ptrdiff_t(*)[2]);int(*next)(rx_iter*,ptrdiff_t(*)[2]);const char*opt;const char**al;}Row;\n')
    for i,(p,u,nc) in enumerate(rows):
        al=['a','b','c','x'] if not u else ['a','k','é','€','K']
        if u:
            if '𝄞' in p: al[3]='𝄞'
            if 'ſ' in p or 's' in p: al[1]='ſ'
            if 'b' in p: al[1]='b'
        if any(z in p for z in('^','$','\\Z','\\R')): al[-1]='\n'
        if '\\d' in p: al[2]='1'
        if '(?i' in p and not u: al[2]='A'
        t.write(f'static const char*a{i}[]={{'+','.join('"'+''.join('\\%03o'%c for c in x.encode())+'"' for x in al)+',0};\n')
    t.write('static const Row P[]={\n'+''.join('{"'+''.join('\\%03o'%c for c in p.encode())+f'",{int(u)},{nc},p{i}_search,p{i}_match_caps,p{i}_next,"{"utf8" if u else "byte"}",a{i}}},\n' for i,(p,u,nc) in enumerate(rows))+'};\n#define NP (int)(sizeof P/sizeof*P)\n'); t.close()
    fs=[f'{d}/p{i}.c' for i in range(len(rows))]
    r=subprocess.run(['gcc','-O1','-w',f'-I{d}',f'{R}/fzdrv.c']+fs+['-lpcre2-8','-o',f'{d}/t'],capture_output=True,text=True)
    if r.returncode: print('GCC',r.stderr[:500]); continue
    r=subprocess.run([TOP+'/scripts/watchdog','-s','300','-m','2g','-c','280','-S','capdesign2','--',f'{d}/t','4',str(seed)],capture_output=True)
    print(r.stdout.decode('utf8','replace'),end=''); 
    if r.returncode: print('RC',r.returncode,d)
    sys.stdout.flush()
print('TOT',json.dumps(tot))
