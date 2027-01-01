#!/usr/bin/env bash
# linux_place_cmd.sh (lane r69b; r69b_rulings.md R-3 (b), (c), (d)): the placement proof on Linux (gcc 15.2 x86), for main as
# `pcrec`. A LISTING: nothing is timed. Reads only the build dirs named below and this branch; writes only $T.
#   (d) READ : today's timed objects (mkso's so/ID.{O,N}.Z.so, Z = 0 16 32 48): per row and arm, did the walk cycle take four
#              offsets (PROVED) or fewer (PINNED k)? The same read applies to any earlier mkso job's so/ dir (R-67's
#              300-kit-r67time): `placements.py read objdump OUT/c ARM OUT/so ID...`.
#   (b)+(c) BUILD : today's texts, padded DIRECTLY BEFORE the function holding the walk, in gcc's -S text; the proof and the
#              crossing count per arm. This is the instrument v2's timing would use (its .so files are kept in $T/place-*).
# Each output's last line is `placements: COMPLETE rows R proved P pinned Q noloop N | crossing per arm: ARM=k0,..,k4`.
set -u
M=/home/pcrec/projects/pcrec; T=/var/tmp/pcrec-pcrec/scratch/r69b; mkdir -p "$T/tmp"; export TMPDIR=$T/tmp
git -C "$M" fetch -q origin lane/memfn-r69b || exit 1
for f in jumps_all.py placements.py fresh69.tsv fresh69z.tsv; do git -C "$M" show FETCH_HEAD:docs/dev/lanes/r69b_evidence/$f > "$T/$f" || exit 1; done
python3 -I "$T/placements.py" --selftest | tail -1
for p in r69time:fresh69 r69ztime:fresh69z; do
  B=/var/tmp/pcrec-pcrec/scratch/${p%%:*}/build-2e68a0b40; L=${p#*:}; IDS=$(cut -f1 "$T/$L.tsv" | grep -v '^id$')
  for a in O N; do
    # shellcheck disable=SC2086
    timeout 1800 python3 -I "$T/placements.py" read objdump "$B/c" $a "$B/so" $IDS > "$T/$L.$a.read.txt" 2> "$T/$L.$a.read.err"
    # shellcheck disable=SC2086
    OBJDUMP=objdump timeout 3600 python3 -I "$T/placements.py" build gcc "$B/c" $a "$T/place-$L" 8 $IDS > "$T/$L.$a.build.txt" 2> "$T/$L.$a.build.err"
    for k in read build; do printf '%-9s %-2s %-5s ' "$L" "$a" "$k"; tail -1 "$T/$L.$a.$k.txt"; done
  done
done
grep -hP '\t(PINNED|NOLOOP)' "$T"/fresh69*.build.txt | cut -f1-5
tar -C "$T" -czf /var/tmp/pcrec-pcrec/scratch/r69b_place_x86.tgz fresh69.O.read.txt fresh69.N.read.txt fresh69z.O.read.txt fresh69z.N.read.txt fresh69.O.build.txt fresh69.N.build.txt fresh69z.O.build.txt fresh69z.N.build.txt
