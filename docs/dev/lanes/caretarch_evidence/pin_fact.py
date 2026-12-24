import sys,subprocess,collections,re
sys.path.insert(0,sys.argv[1]+"/../reread_evidence"); import census
t=collections.Counter(); ex=[]
for p,tag in census.population(None):
    if "^" not in p and "\\A" not in p: continue
    r=subprocess.run(["timeout","20",sys.argv[2],"-p","rx","--features","all","-o",sys.argv[3],"--pattern",p.encode("latin1")],capture_output=True)
    if r.returncode or b'RX_COMPOUND "split"' in open(sys.argv[3],"rb").read(): continue
    m=re.findall(rb"DBGPIN fact=(\d) machine=(\d)",r.stderr)
    if not m: continue
    k=tuple(map(int,m[-1])); t[k]+=1
    if k==(0,1): ex.append(p)
print({"fact %d machine %d"%k:v for k,v in t.items()}); print("machine only:",ex)
