#!/bin/bash
# mech_anchor_grep.sh REPO SHA : every mech sabotage whose SAB_BEFORE's first line occurs in
# seed_emit_primed's body at SHA (3d-A's rewritten emitter) -- r201 A-3's reader list.
M=$1; R=$2; tmp=$(mktemp -p "${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}")
git -C $M show $R:src/gen/emit_dfa.c > $tmp.src
s=$(grep -n '^static void seed_emit_primed' $tmp.src | cut -d: -f1); e=$(awk -v s=$s 'NR>s && /^}/{print NR; exit}' $tmp.src)
echo "seed_emit_primed: emit_dfa.c:$s-$e"; sed -n "${s},${e}p" $tmp.src > $tmp.fn
for f in $(git -C $M grep -l 'SAB_BEFORE' $R -- tests/mech/sabotages | sed "s/^$R://"); do
  b=$(git -C $M show $R:$f | grep -m1 "^SAB_BEFORE=" | sed "s/^SAB_BEFORE='//; s/'$//")
  [ -n "$b" ] && grep -qF -- "$b" $tmp.fn && echo "$(basename $f)	first line: $b"
done
rm -f $tmp $tmp.src $tmp.fn
