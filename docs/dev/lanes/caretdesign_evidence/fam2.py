"""fam2.py -- the shape that defeats a floor at the LAST landing: the fixed text sits in a look-behind and again inside a repeat, so a match begun earlier is in flight while the scan stands in its start state."""
import itertools
S="/var/tmp/pcrec-pcrec/scratch/caretdesign"; out=[]
for run,sep,q,tail in itertools.product(["YZQW","key=","foo"],["b","[bc]","b?","\\d"],["*","?","{0,2}","+"],["[^b]","[^b]x?","[a-z]","\\w","(?:c|$)","(?:c|^)"]):
    out.append("(?<=%s)(?:%s%s)%s%s"%(run,sep,run,q,tail))
open(S+"/fam2.tsv","w").write("".join("ordinary\t-\t-\t-\t-\t%s\n"%p for p in out)); print(len(out))
