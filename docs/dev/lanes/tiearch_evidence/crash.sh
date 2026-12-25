B=$1; O=$2
for t in 'lm,ma|(\d+)-(\d+)' 'lm,ma|(a+)b' 'masks|(ab+)c\1' 'masks|(["'"'"'])(?:(?!\1)[^\\]|\\.)*\1' 'masks|(a)([b-z]+)\1' 'c1,ma|(cat)' 'c1,ma,span|(cat)' '|(cat)'; do
 PCREC_LIFT=${t%%|*} $B -p rx --features all -o $O/x.c --pattern "${t#*|}" >$O/x.err 2>&1; echo "lift=${t%%|*} pattern=${t#*|} exit=$? $(head -c 150 $O/x.err)"; done
