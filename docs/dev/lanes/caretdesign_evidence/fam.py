import itertools,subprocess,re,sys,os
S="/var/tmp/pcrec-pcrec/scratch/caretdesign"
out=[]
for pre,run,a,mid,b,tail in itertools.product(["\\w{0,3}","[^#]{0,2}","(?:ab|c)?","\\d?","[a-z]","(?<=k)","(?:^|\\s)"],["foo","foob="],["1","","x?"],["[^#]*-","[^#]*","[a-z]*\\s","\\s"],["2","[a-z]+","2?"],["","\\b","(?:$|\\s)"]):
    out.append("(?:%s%s%s%s)?%s%s%s%s"%(pre,run,a,mid,pre,run,b,tail))
k=[]
for p in out:
    r=subprocess.run([S+"/bin/last","-p","rx","--features","all","-fno-comments","-o",S+"/mv/fam.c","--pattern",p],capture_output=True)
    if r.returncode: continue
    c=open(S+"/mv/fam.c").read()
    if "floor_position = scan_position" in c and "search_from = floor_position" in c: k.append(p)
print(len(out),len(k)); open(S+"/fam.tsv","w").write("".join("ordinary\t-\t-\t-\t-\t%s\n"%p for p in k))
