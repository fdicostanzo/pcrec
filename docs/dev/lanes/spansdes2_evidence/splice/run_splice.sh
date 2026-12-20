#!/bin/sh
# usage: run_splice.sh PCREC SCRATCH  (gcc-16; prints each witness's TODAY vs SPLICED answer hashes, then VERDICT)
set -e
P=$1; D=$2; H=$(dirname "$0"); mkdir -p "$D"; ok=1
one() {  # name pattern mode splice-mode
    "$P" -p rx --features all --emit-main -o "$D/$1.c" --pattern "$2"
    head -1 "$D/$1.c"
    python3 -I "$H/splice.py" "$4" "$D/$1.c" "$D/$1_s.c"
    gcc-16 -O2 -w -Dmain=rx_emitted_main -o "$D/$1_t" "$D/$1.c" "$H/drv.c"
    gcc-16 -O2 -w -Dmain=rx_emitted_main -o "$D/$1_s" "$D/$1_s.c" "$H/drv.c"
    a=$("$D/$1_t" "$3"); b=$("$D/$1_s" "$3")
    echo "$1 today:   $a"; echo "$1 spliced: $b"
    [ "$a" = "$b" ] || ok=0
}
one view 'a.*b\b' 0 pair-view
one view2 'a.*x\b' 0 pair-view
one prime '(?<!x{300})c+' 1 word-prime
[ $ok = 1 ] && echo "VERDICT: PASS (spliced answers identical to today's on every witness; no in-situ cursor mismatch)" || echo "VERDICT: FAIL"
