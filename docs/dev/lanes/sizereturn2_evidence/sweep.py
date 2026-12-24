import re,subprocess,sys,random,time,json
from concurrent.futures import ThreadPoolExecutor
P=sys.argv[1]; out=open(sys.argv[2],'w'); seed=int(sys.argv[3]) if len(sys.argv)>3 else 1
random.seed(seed)
T=["min-size","size","balanced","speed","max-speed"]
U=["-e","utf8"]
FAM=[ # (template, hi)
(r"(?:\p{L}{1,N} ){3}",4000),(r"\p{L}{1,N}@",4000),(r"(\p{L}{1,N}) \p{Lu}",4000),(r"(?:\p{Greek}|\p{Cyrillic}x|\p{Han}{2}){1,N}",2000),
(r"(\p{L})(?:[^\p{Lu}]\1){N}",6000),(r"(?:(?:(a|b)c{1,N}){N}){N}",60),(r"(?:(?:(?:(a|bc|d[ef])){N}x){N}y){N}\1",40),
(r"(?:[a-z]+\d|x[^ ]y){N}z",6000),(r"a.{N}b",40),(r"(a)(?:\w+\d\1|[^x]y){N}",6000),
(r"(?i)(?:straße|größe|\w+é){N}q",4000),(r"[\p{Lu}\d_]{N}(?:foo|bar)+",8000),(r"(?:\b\w+\b\s*){N}$",4000),(r"(?=.*\d)(?:[a-z]{2,N}-){4}x",3000),
(r"(?<=\p{L}{3})(?:\p{N}|\p{P}){1,N}z",3000),(r"((?:ab|c)\p{L}){N}(?1)",3000),(r"(?:(?:(?:(ab|c)){N}){N}){N}",60),(r"^(?:\p{Lu}\p{Ll}{1,N}\s?)+$",3000),
(r"(?:a|b|[^\p{L}]){N}(?:\p{Sc}|\p{Sm})",5000),(r"\p{L}{N}|\p{N}{N}",3000),(r"(?:.{0,N}\p{Lu}){2}",3000),(r"x(?:\p{L}\p{M}*){N}",4000),
(r"(?:[\x00-\x20\p{Z}]+[^\p{Z}]{1,9}){N}",4000),(r"(?>\p{L}+|\d){N}(\w)\1",5000),(r"[ab]*a[ab]{N}c?d?e?f?",20),
(r"(?:\p{L}{1,N}[-']){2}\p{Lu}(?!\p{Nd})",3000)]
WORDS=lambda n:"|".join("".join(random.Random(i).choice("abcdefghijklmnopqrstuvwxyz") for _ in range(7)) for i in range(n))
F=[[],U,U+["--ucp","-i"],["--ucp"],U+["--engine=vm"],["--engine=vm"],U+["--engine=dfa"],["--engine=dfa","--no-captures"],U+["--unroll=1"],U+["--unroll=8"],["--unroll=4"],U+["-fno-size-term"],
U+["--no-captures"],U+["-fprefilter"],U+["-fno-prefilter"],["--max-emit-code-bytes=900000"],U+["--max-emit-bytes=1500000"],U+["--emit-main"],U+["--vm-entry-shape=4"],U+["--vm-entry-shape=1"],["-fcomments"],U+["-fno-cls-kit"],U+["-fprefilter-collapse"],U+["-fno-prefilter-collapse"],U+["-fno-possessify"],U+["-fno-altcls-merge"],U+["--trace"]]
def CLS(n):
    r=random.Random(n//1000000+7); o=[]
    for i in range(n):
        k=r.randrange(5)
        a=r.randrange(0x100,0x9000); o.append([r"\p{%s}"%r.choice("Lu Ll Lo N P S M L Greek Han Cyrillic Arabic Hebrew Thai".split()),"[\\x{%x}-\\x{%x}\\x{%x}\\p{Nd}]"%(a,a+r.randrange(1,900),a+2000),r"[^\p{L}%s]"%chr(97+r.randrange(26)),r"(?:\p{Lo}|%s)"%chr(97+r.randrange(26)),r"[\x{%x}\p{Lu}]"%a][k])
    return o
SPEC={"WORDS":WORDS,"CAT":lambda n:"".join(CLS(n)),"ALT":lambda n:"|".join(a+b for a,b in zip(CLS(n),CLS(n+1)[1:])),"ALTS":lambda n:"(?:"+"|".join(CLS(n))+"){1,3}x","CATQ":lambda n:"".join(c+"+" for c in CLS(n))}
def one(t,pat,fl,to=300):
    t0=time.time()
    try: r=subprocess.run(["nice",P,"-p","rx","--features=all","--warn-emit-bytes=0","--tune="+t,*fl,"-o","/dev/null" if 0 else "-","--pattern",pat],capture_output=True,timeout=to)
    except subprocess.TimeoutExpired: return ("TO",0,"timeout",time.time()-t0)
    return (r.returncode,len(r.stdout),r.stderr.decode('utf8','replace')[-400:],time.time()-t0)
def job(a):
    tmpl,hi,fl=a
    mk=lambda n: tmpl.replace("N",str(n)) if tmpl not in SPEC else SPEC[tmpl](n)
    lo,h=1,hi
    a0=one("min-size",mk(1),fl)
    if a0[0]!=0: return [dict(kind="skip",p=mk(1),f=fl,why=a0[2][-160:])]
    if one("min-size",mk(h),fl)[0]==0: lo=h
    else:
        while h-lo>max(1,lo//200):
            m=(lo+h)//2
            if one("min-size",mk(m),fl)[0]==0: lo=m
            else: h=m
    ns=sorted({max(1,lo+d) for d in(-1,0,1,2)}|{max(1,int(lo*f)) for f in(.5,.8,.93,1.1,1.5,3)})
    res=[dict(kind="thr",t=tmpl,f=fl,n=lo)]
    for n in ns:
        g=[one(t,mk(n),fl) for t in T]
        acc=[x[0]==0 for x in g]
        res.append(dict(kind="UNEVEN" if len(set(acc))>1 else "odd" if any(x[0] not in(0,1) or "internal" in x[2] for x in g) else "ok",t=tmpl,n=n,f=fl,acc=acc,second=[(re.findall(r"built at --tune=(\S+)",x[2]) or [""])[0] for x in g],err=[x[2][:200] for x in g] if len(set(acc))>1 else "",s=round(max(x[3] for x in g),2)))
    return res
jobs=[(t,h,f) for t,h in FAM+[("WORDS",3000),("CAT",600),("ALT",300),("ALTS",300),("CATQ",300)] for f in F]
random.shuffle(jobs)
part,parts=int(sys.argv[4]),int(sys.argv[5]); jobs=jobs[part::parts]; lim=len(jobs)
with ThreadPoolExecutor(1) as ex:
    for r in ex.map(job,jobs[:lim]):
        for x in r: out.write(json.dumps(x)+"\n")
        out.flush()
out.write('{"kind":"END"}\n')
