#!/bin/bash
# row4.sh TAG PAT TOKS [flags] : u3fixd3 row3.sh on TODAY's tree (patch4.py: the reseed through 3d-A's walk). FORCE=1 drills fact-FAILS rows too (the red-on-defect control: 3d-B's admission removed).
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3bdplan; E=$(dirname "$(readlink -f "$0")"); H=${H:-/home/pcrec/projects/pcrec/worktrees/u3bdplan/build/pcrec-harness}; O=$S/ob; mkdir -p $O; export U3_ORACLE_DIR=$S/kit
tag=$1; pat=$2; toks=$3; shift 3; N=${N:-3000}; MX=${MX:-10}
u=""; utfp=""; case " $* " in *" -e utf8 "*) u=utf; utfp=--utf;; esac
timeout 120 nice -n 19 $H -p rx -fcomments --features all --harness=product "$@" -o $O/$tag.c --pattern "$pat" >/dev/null 2>&1 || { echo "$tag	$pat	COMPILEFAIL"; exit 0; }
K=$(grep -o 'RX_REQ_HANDOFF "[^"]*"' $O/$tag.c | cut -d'"' -f2); RUN=$(grep -o 'RX_REQ_RUN "[^"@]*' $O/$tag.c | cut -d'"' -f2)
EN=$(grep -o 'RX_ENGINE "[^"]*"' $O/$tag.c | cut -d'"' -f2); RB=$(grep -o 'RX_REQ_BYTE "[^"]*"' $O/$tag.c | cut -d'"' -f2)
grep -q rx_forward_primed_seed_state $O/$tag.c && pr=primed || pr=seeded
fact=$(timeout 120 python3 -I $E/fresh_fact2.py $O/$tag.c 2>/dev/null | cut -c1-5)
line="$tag	$pat	eng=$EN K=$K run=$RUN $pr fact=$fact"
if [ "$EN" = dfa ] && [ "$pr" = primed ] && { [ "$fact" = HOLDS ] || [ "${FORCE:-0}" = 1 ]; } && [ "$K" != none ] && [ -n "$K" ] && { grep -q 'rx_reqrun(' $O/$tag.c || [ -n "$RB" ]; }; then
  [[ "$RUN" =~ ^[0-9a-f]+$ ]] || RUN=""
  for m in hand pin pinb; do
    case $m in hand) if grep -q 'rx_reqrun(' $O/$tag.c; then pa="hand $K"; else pa="memchr $RB $K"; fi;; pin|pinb) [ -z "$RUN" ] && { [ -n "$RB" ] && RUN=$(printf '%02x' "$RB") || continue; }; pa="$m 0 $RUN";; esac
    sh=$(python3 -I $E/patch4.py $O/$tag.c $O/$tag.$m.c $pa --retest replay $utfp 2>&1) || { line="$line | $m:nopatch"; continue; }
    sh=$(echo "$sh" | grep -o 'shape=[a-z-]*'); line="$line | $sh"
    r1=$(timeout 300 python3 -I $E/fz.py $O/$tag.$m.c "$pat" "$toks" $N 11 $MX first $u 2>&1 | head -1)
    r2=$(timeout 300 python3 -I $E/fz.py $O/$tag.$m.c "$pat" "$toks" $N 12 $MX all $u 2>&1 | head -1)
    line="$line $m F[$(echo "$r1" | sed 's/N [0-9]* //')] A[$(echo "$r2" | sed 's/N [0-9]* //')]"
    if [ "${CTL:-0}" = 1 ]; then
      case $m in hand) case "$sh" in *plain*|*edge-entry*) cv="--retest none"; cn=noretest;; *) cv="--retest plain"; cn=plaintext;; esac;; pin) cv="--noreseed"; cn=noreseed;; pinb) cv="--retest none"; cn=noretest;; esac
      python3 -I $E/patch4.py $O/$tag.c $O/$tag.$m.c.ctl.c $pa $cv $utfp >/dev/null 2>&1 && \
      line="$line {ctl $cn: $(timeout 300 python3 -I $E/fz.py $O/$tag.$m.c.ctl.c "$pat" "$toks" $N 11 $MX first $u 2>&1 | head -1 | grep -o 'wrong [0-9]*')}"
    fi
  done
fi
echo "$line"
