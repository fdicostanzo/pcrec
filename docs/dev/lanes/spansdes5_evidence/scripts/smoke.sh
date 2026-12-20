#!/bin/bash
# smoke.sh REFBIN BIN OUT [extra args...]: 15 patterns x {default, vm}; prints differing cells
REF=$1 BIN=$2 O=$3; shift 3; rm -rf "$O"; n=0; d=0
pats=('.*=.*' '\W+x' 'a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f' 'a(b|c)+d' '[a-z]{3,10}' '(?i)foo.*bar' 'x[^\n]*y' 'a[\x41-\xff]*\n' 'a[\x40-\xff]*\n' 'foo[^\n]*bar' '[^\n]*x' 'x[a-z]{2,40}y' '(?:ab)+c' '[0-9]{4}-[a-z]*q' '.*a.*b.*c')
for i in "${!pats[@]}"; do for e in default vm; do n=$((n+1)); a=(); [ $e = vm ] && a=(--engine=vm)
 mkdir -p $O/r/$i$e $O/b/$i$e
 "$REF" -p rx "${a[@]}" "$@" -o $O/r/$i$e/x.c --pattern "${pats[$i]}" 2>$O/r/$i$e/err; r1=$?
 "$BIN" -p rx "${a[@]}" "$@" -o $O/b/$i$e/x.c --pattern "${pats[$i]}" 2>$O/b/$i$e/err; r2=$?
 if [ $r1 != $r2 ] || ! cmp -s $O/r/$i$e/x.c $O/b/$i$e/x.c || ! cmp -s $O/r/$i$e/x.h $O/b/$i$e/x.h; then d=$((d+1)); echo "DIFF ${pats[$i]} $e rc=$r1/$r2"; fi
done; done; echo "smoke: $n compiles, $d differ"
