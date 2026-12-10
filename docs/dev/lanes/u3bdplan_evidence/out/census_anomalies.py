import sys
rows=[l.rstrip("\n").split("\t") for l in open(sys.argv[1]+"/census.tsv")][1:]
A={"dflt":1,"lev":7,"plnt":13}
err={a:{r[0] for r in rows if r[A[a]]=="ERR"} for a in A}
print("ERR sets equal across arms:", err["dflt"]==err["lev"]==err["plnt"], len(err["dflt"]))
open(sys.argv[2]+"/err_patterns.txt","w").write("\n".join(sorted(err["dflt"]))+"\n")
for r in rows:
    if r[A["lev"]+5]=="primed" and r[A["plnt"]]!="ERR" and r[A["plnt"]+1]!=r[A["lev"]+1] and r[19] not in("HOLDS","FAILS"):
        print("UNREAD", bytes.fromhex(r[0]).decode("latin1"), "lev",r[7:13],"plnt",r[13:19],r[19])
for r in rows:
    if r[19].startswith("NOT-PRIMED"):
        print("NPOU", bytes.fromhex(r[0]).decode("latin1"), r[7:13], "plnt", r[13:19])
