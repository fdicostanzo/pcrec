#!/bin/bash
# rowD4.sh (u3bdplan: u3fixd3 rowD.sh on today's tree, B+D through patch4.py) TAG PAT TOKS [flags] : 3d-D forced-elision drill row, default and lever arms
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3bdplan; E=$(dirname "$(readlink -f "$0")"); H=${H:-/home/pcrec/projects/pcrec/worktrees/u3bdplan/build/pcrec-harness}; O=$S/obD; mkdir -p $O; export U3_ORACLE_DIR=$S/kit
tag=$1; pat=$2; toks=$3; shift 3; N=${N:-3000}; MX=${MX:-10}
u=""; case " $* " in *" -e utf8 "*) u=utf;; esac
line="$tag	$pat"
for arm in def lev; do
  L=""; [ $arm = lev ] && L=--harness=product
  a=$O/$tag.$arm.c
  timeout 120 nice -n 19 $H -p rx -fcomments --features all $L "$@" -o $a --pattern "$pat" >/dev/null 2>&1 || { line="$line | $arm COMPILEFAIL"; continue; }
  st="$(grep -o 'RX_ENGINE "[^"]*"\|RX_REQ_HANDOFF "[^"]*"\|RX_DFA_PREFILTER "[^"]*"' $a | cut -d'"' -f2 | tr '\n' '/')"
  if sh=$(python3 -I $E/patchD.py $a ${a%.c}.Dk.c --keep-accept 2>&1); then
    python3 -I $E/patchD.py $a ${a%.c}.Ds.c --skip-accept >/dev/null
    sh=$(echo "$sh" | grep -o 'shape=[a-z/-]*')
    r1=$(timeout 300 python3 -I $E/fz.py ${a%.c}.Dk.c "$pat" "$toks" $N 21 $MX first $u 2>&1 | head -1 | grep -o 'matched [0-9]* wrong [0-9]*')
    r2=$(timeout 300 python3 -I $E/fz.py ${a%.c}.Dk.c "$pat" "$toks" $N 22 $MX all $u 2>&1 | head -1 | grep -o 'matched [0-9]* wrong [0-9]*')
    r3=$(timeout 300 python3 -I $E/fz.py ${a%.c}.Ds.c "$pat" "$toks" $N 21 $MX first $u 2>&1 | head -1 | grep -o 'wrong [0-9]*')
    line="$line | $arm[$st] $sh keep F[$r1] A[$r2] {ctl skip-accept: $r3}"
  else
    line="$line | $arm[$st] n/a($sh)"
  fi
  # B+D composed (r201 D-2's reach): 3d-B's handoff re-entry (patch3, the 12.2 replay) then the forced elision
  K=$(grep -o 'RX_REQ_HANDOFF "[^"]*"' $a | cut -d'"' -f2)
  if [ $arm = lev ] && grep -q rx_forward_primed_seed_state $a && grep -q 'rx_reqrun(' $a && [[ "$K" =~ ^-?[0-9]+$ ]]; then
    python3 -I $E/patch4.py $a ${a%.c}.B.c hand $K --retest replay >/dev/null 2>&1 && \
    python3 -I $E/patchD.py ${a%.c}.B.c ${a%.c}.BDk.c --keep-accept >/dev/null 2>&1 && python3 -I $E/patchD.py ${a%.c}.B.c ${a%.c}.BDs.c --skip-accept >/dev/null 2>&1 && {
      b1=$(timeout 300 python3 -I $E/fz.py ${a%.c}.BDk.c "$pat" "$toks" $N 21 $MX first $u 2>&1 | head -1 | grep -o 'matched [0-9]* wrong [0-9]*')
      b2=$(timeout 300 python3 -I $E/fz.py ${a%.c}.BDk.c "$pat" "$toks" $N 22 $MX all $u 2>&1 | head -1 | grep -o 'matched [0-9]* wrong [0-9]*')
      b3=$(timeout 300 python3 -I $E/fz.py ${a%.c}.BDs.c "$pat" "$toks" $N 21 $MX first $u 2>&1 | head -1 | grep -o 'wrong [0-9]*')
      line="$line || B+D keep F[$b1] A[$b2] {ctl skip-accept: $b3}"; }
  fi
done
echo "$line"
