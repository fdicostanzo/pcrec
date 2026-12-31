#!/bin/bash
# total.sh SWEEP.tsv -- the counts of one sweep: claims by kind and answer, the plants, refused operands by reason, and every WRONG claim.
awk -F'\t' '$4!="-"&&$4!="none"{k=($6=="empty")?"proved":($6=="some")?"WRONG":($6~/^refused/)?"refused":($6~/^vac/)?"vacuous":"not sayable"; print $4"\t"k; if($6=="empty")print $4"\tplant "(($7=="some")?"caught":($7=="empty")?"also true":"refused")}' "$1" | sort | uniq -c
awk -F'\t' '$4!="-"&&$4!="none"&&$5!=""{b[$1]=1; if($6=="empty")p[$1]=1} END{for(i in b)c++;for(i in p)d++;print "patterns with a claim that could be asked",c,"with a proved claim",d}' "$1"
awk -F'\t' '$4=="-"{r=$6; if(r~/lookaround or word/)r="lookaround or \\b"; else if(r~/subroutine/)r="call"; else if(r~/needs the VM/)r="VM construct"; else if(r~/multiline/)r="multiline anchor"; else if(r~/\\G/)r="\\G"; else if(r~/DFA states|too large|work budget/)r="size"; else r=substr(r,1,60); print r}' "$1" | sort | uniq -c | sort -rn
awk -F'\t' '$4!="-"&&$6=="some"{print "WRONG",$1,$2,$4,$5}' "$1"
