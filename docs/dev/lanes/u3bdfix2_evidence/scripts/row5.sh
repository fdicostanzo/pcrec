#!/bin/bash
# row5.sh TAG PAT TOKS [flags] : u3bdplan's row4.sh with the pin/pinb legs re-modelled (r207 U3BD-6 (a)):
# patch5.py searches the run at the ROW'S OWN signed offset K (row4.sh passed `pin 0 RUN` on every row).
# Only the pin and pinb legs run (the hand leg already used K). CTL=1 adds each leg's control as row4.sh
# (pin: --noreseed; pinb: --retest none), reported IDENTICAL where the control text equals the subject's
# (r207 lesson 2: such a control cannot fail). FORCE=1 drills fact-FAILS rows (the red-on-defect control).
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3bdfix2; P=$(dirname "$(readlink -f "$0")")
E=$(readlink -f "$P/../../u3bdplan_evidence/scripts")
H=${H:-/home/pcrec/projects/pcrec/worktrees/u3bdplan/build/pcrec-harness}; O=${OB:-$S/ob}; mkdir -p $O
export U3_ORACLE_DIR=/var/tmp/pcrec-pcrec/scratch/u3bdplan/kit
tag=$1; pat=$2; toks=$3; shift 3; N=${N:-3000}; MX=${MX:-10}
u=""; utfp=""; case " $* " in *" -e utf8 "*) u=utf; utfp=--utf;; esac
timeout 120 nice -n 19 $H -p rx -fcomments --features all --harness=product "$@" -o $O/$tag.c --pattern "$pat" >/dev/null 2>&1 || { echo "$tag	$pat	COMPILEFAIL"; exit 0; }
K=$(grep -o 'RX_REQ_HANDOFF "[^"]*"' $O/$tag.c | cut -d'"' -f2); RUN=$(grep -o 'RX_REQ_RUN "[^"@]*' $O/$tag.c | cut -d'"' -f2)
EN=$(grep -o 'RX_ENGINE "[^"]*"' $O/$tag.c | cut -d'"' -f2); RB=$(grep -o 'RX_REQ_BYTE "[^"]*"' $O/$tag.c | cut -d'"' -f2)
grep -q rx_forward_primed_seed_state $O/$tag.c && pr=primed || pr=seeded
fact=$(timeout 120 python3 -I $E/fresh_fact2.py $O/$tag.c 2>/dev/null | cut -c1-5)
line="$tag	$pat	eng=$EN K=$K run=$RUN $pr fact=$fact"
if [ "$EN" = dfa ] && [ "$pr" = primed ] && { [ "$fact" = HOLDS ] || [ "${FORCE:-0}" = 1 ]; } && [[ "$K" =~ ^-?[0-9]+$ ]]; then
  [[ "$RUN" =~ ^[0-9a-f]+$ ]] || RUN=""
  [ -z "$RUN" ] && [ -n "$RB" ] && RUN=$(printf '%02x' "$RB")
  if [ -n "$RUN" ]; then
  for m in pin pinb; do
    pa="$m $K $RUN"
    sh=$(python3 -I $P/patch5.py $O/$tag.c $O/$tag.$m.c $pa --retest replay $utfp 2>&1) || { line="$line | $m:nopatch"; continue; }
    sh=$(echo "$sh" | grep -o 'shape=[a-z-]*'); line="$line | $sh"
    r1=$(timeout 300 python3 -I $E/fz.py $O/$tag.$m.c "$pat" "$toks" $N 11 $MX first $u 2>&1 | head -1)
    r2=$(timeout 300 python3 -I $E/fz.py $O/$tag.$m.c "$pat" "$toks" $N 12 $MX all $u 2>&1 | head -1)
    line="$line $m@$K F[$(echo "$r1" | sed 's/N [0-9]* //')] A[$(echo "$r2" | sed 's/N [0-9]* //')]"
    if [ "${CTL:-0}" = 1 ]; then
      case $m in pin) cv="--noreseed"; cn=noreseed;; pinb) cv="--retest none"; cn=noretest;; esac
      if python3 -I $P/patch5.py $O/$tag.c $O/$tag.$m.ctl.c $pa $cv $utfp >/dev/null 2>&1; then
        if cmp -s $O/$tag.$m.c $O/$tag.$m.ctl.c; then line="$line {ctl $cn: IDENTICAL}"
        else line="$line {ctl $cn: $(timeout 300 python3 -I $E/fz.py $O/$tag.$m.ctl.c "$pat" "$toks" $N 11 $MX first $u 2>&1 | head -1 | grep -o 'wrong [0-9]*')}"; fi
      fi
    fi
  done
  else line="$line | n/a(no run)"; fi
fi
echo "$line"
