import subprocess,sys,os,re,collections
W="/home/pcrec/projects/pcrec/worktrees/dirmap"
files=subprocess.run(["git","-C",W,"ls-files"],capture_output=True,text=True).stdout.split("\n")
files=[f for f in files if f and not f.endswith((".png",".gz"))]
texts={}
for f in files:
    try:
        texts[f]=open(os.path.join(W,f),errors="replace").read()
    except Exception: pass
def cls(f):
    if f=="Makefile" or f.endswith(".mk"): return "make"
    if f.startswith("tests/mech/sabotages"): return "sab"
    if f.startswith("tests/ci/"): return "ci"
    if f.startswith(("docs/dev/reviews","docs/dev/lanes","docs/dev/history","docs/dev/summaries","docs/dev/pred","memfn/docs")) or f.endswith(("dev_journal.md","wake.md")): return "history"
    if f.startswith("docs/spec"): return "spec"
    if f.endswith("CLAUDE.md") or f.endswith("NOTES.md"): return "claude"
    if f.startswith("docs/"): return "docs"
    if f.startswith(("src/","cli/","lib/","memfn/src/")) and f.endswith((".c",".h",".def",".inc")): return "code"
    if f.startswith("scripts/anchor") or f.startswith("tests/codegen"): return "anchor/codegen"
    if f.startswith(("scripts/","tests/","tools/",".claude","analyze","third_party","memfn/")): return "script/test"
    return "other"
def run(d):
    ents=sorted(os.listdir(os.path.join(W,d)))
    out=[]
    for e in ents:
        if e in("CLAUDE.md","NOTES.md"): continue
        full=f"{d}/{e}"
        pat=re.compile(re.escape(full)+r"(?![A-Za-z0-9_-])")
        c=collections.Counter()
        for f,t in texts.items():
            if f==full or f.startswith(full+"/"): continue
            n=len(pat.findall(t))
            if n: c[cls(f)]+=n
        bare=0
        if e.endswith((".h",".inc",".def")):
            p2=re.compile(r'["/<]'+re.escape(e)+r'[">]')
            for f,t in texts.items():
                if f.startswith(("src/","cli/","lib/","memfn/","tests/")) and p2.search(t): bare+=len(p2.findall(t))
        out.append((e,sum(c.values()),bare,dict(c)))
    return out
for d in sys.argv[1:]:
    print("##",d)
    for e,n,b,c in run(d):
        print(f"{e}\t{n}\tinc{b}\t"+" ".join(f"{k}={v}" for k,v in sorted(c.items())))
