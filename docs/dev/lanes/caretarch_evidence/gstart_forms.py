import sys,os,re,subprocess,collections
E=sys.argv[1]; sys.path.insert(0,E+"/../reread_evidence"); import census
t=collections.Counter()
for p,tag in census.population(None):
    if "\\G" not in p: continue
    r=subprocess.run([sys.argv[2],"-p","rx","--features","all","-fno-comments","-o",sys.argv[3]+"/g2.c","--pattern",p.encode("latin1")],capture_output=True)
    if r.returncode: t["refused"]+=1; continue
    c=open(sys.argv[3]+"/g2.c",encoding="latin1").read(); s=dict(re.findall(r'#define RX_(\w+) "([^"\n]*)"',c)); m=re.search(r"start_max = (\w+)",c)
    k=(tag,s["ENGINE"],s.get("COMPOUND"),s.get("DFA_SCAN"),m and m[1]); t[k]+=1
    if m and m[1]=="subject_length": print(p)
for k,n in t.items(): print("#",n,k)
