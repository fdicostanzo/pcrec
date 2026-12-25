#!/bin/bash
S=/var/tmp/pcrec-pcrec/scratch/crit-u4d; P=$S/trial/build/pcrec; D=$(mktemp -d -p $S/w); mkdir $D/a $D/b
$P -p rx --features all "$@" -o $D/a/x.c 2>$D/a.err; ra=$?
CAPMODE=splitb TIE=inline CAPTRACE=1 $P -p rx --features all "$@" -o $D/b/x.c 2>$D/b.err; rb=$?
if cmp -s $D/a/x.c $D/b/x.c; then x=SAME; else x=MOVED; fi
echo "[$*] rc $ra/$rb $x $(basename $D) $(head -c 200 $D/b.err)"
[ $x = MOVED ] && [ -n "$N" ] && diff <(grep -E '^#define RX_(ENGINE|DFA|VM|END|REQ)' $D/a/x.c) <(grep -E '^#define RX_(ENGINE|DFA|VM|END|REQ)' $D/b/x.c) | grep '^[<>]' | head -$N
exit 0
