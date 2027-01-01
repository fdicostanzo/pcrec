#!/usr/bin/env bash
# linux_cmd.sh (lane r69b): the x86 listing of R-69 v2's bar on TODAY'S builds (gcc 15.2), for main on the Linux dev box, as
# `pcrec`. Reads only the two build dirs and this branch; writes only $T. Nothing is timed. About 2-5 minutes.
#   (1) so    : the TIMED objects (so/ID.{O,N}.0.so, placement 0), GNU objdump -> the cause's test: N 2 taken where O 1
#   (2) Nelse : N's TEXT through its #else branch (gcc -O2 -S -D__clang__), against O's text compiled the same way (gcc -O2 -S):
#               the one-change check, Nelse must read as O (every row `ok worse=0 better=0` or equal figures)
#   (3) s     : O and N texts compiled by gcc -O2 -S (no -D): the .s reading of (1), a cross-check of the two input forms
# Each output's last line is `jumps_all: COMPLETE rows R read D fail F ...`; per row `ID wt siteK O j=.. N j=.. VERDICT`.
set -u
M=/home/pcrec/projects/pcrec; T=/var/tmp/pcrec-pcrec/scratch/r69b; mkdir -p "$T/tmp"; export TMPDIR=$T/tmp
git -C "$M" fetch -q origin lane/memfn-r69b || exit 1
for f in jumps_all.py fresh69.tsv fresh69z.tsv; do git -C "$M" show FETCH_HEAD:docs/dev/lanes/r69b_evidence/$f > "$T/$f" || exit 1; done
python3 -I "$T/jumps_all.py" --selftest > "$T/selftest.txt"; tail -1 "$T/selftest.txt"
for p in r69time:fresh69 r69ztime:fresh69z; do
  B=/var/tmp/pcrec-pcrec/scratch/${p%%:*}/build-2e68a0b40; L=${p#*:}
  timeout 1800 python3 -I "$T/jumps_all.py" -j 8 --mode so --objdump objdump --work "$T/w-$L-so" "$B:O" "$B:N" "$T/$L.tsv" > "$T/$L.so.txt" 2> "$T/$L.so.err"
  timeout 1800 python3 -I "$T/jumps_all.py" -j 8 --mode s --cc gcc --cflags-N -D__clang__ --work "$T/w-$L-else" "$B:O" "$B:N" "$T/$L.tsv" > "$T/$L.Nelse.txt" 2> "$T/$L.Nelse.err"
  timeout 1800 python3 -I "$T/jumps_all.py" -j 8 --mode s --cc gcc --work "$T/w-$L-s" "$B:O" "$B:N" "$T/$L.tsv" > "$T/$L.s.txt" 2> "$T/$L.s.err"
  for k in so Nelse s; do printf '%-9s %-5s ' "$L" "$k"; tail -1 "$T/$L.$k.txt"; done
done
grep -hP '\t(BAR FAIL|FAILV|UNMATCHED|UNPARSED)' "$T"/fresh69*.so.txt | cut -f1,3-6
tar -C "$T" -czf /var/tmp/pcrec-pcrec/scratch/r69b_x86.tgz selftest.txt fresh69.so.txt fresh69.Nelse.txt fresh69.s.txt fresh69z.so.txt fresh69z.Nelse.txt fresh69z.s.txt fresh69.so.err fresh69z.so.err
