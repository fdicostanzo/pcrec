#!/usr/bin/env bash
# linux_p2_cmd.sh (lane r69br): the x86 jump listing of R-69's bar for P2 (6def6554c, lane r69b's one-arm walk loop) against O, over
# ALL THREE draws: fresh69.tsv (190), fresh69z.tsv (133), fresh69b.tsv (270) = 593 rows. For main on the Linux dev box, as `pcrec`.
# Nothing is timed. Writes ONLY under $S (/var/tmp/pcrec-pcrec/scratch/r69br/) and the detached worktree $WT. About 5-15 minutes.
#   (0) fetch lane/memfn-r69br; the reader (r69br_evidence/jumps_all.py) and the three lists come from FETCH_HEAD, fresh69b.tsv
#       checked against r69bt's sha256 (fc6e8b9b...)
#   (1) P2: `git worktree add --detach $WT 6def6554c` (or reuse one at that sha), `make -j12 all` there (no borrowtree)
#   (2) texts, as the R-69 jobs emit them (u2time_lib.compile_c: `pcrec -p rx --features all ARGS -o ID.c --pattern PAT`, ARGS `-`
#       = none and `_` = a space, PAT python-unescaped): P2 for all 593 rows -> $S/p2/c/P2/; O for fresh69b's 270 rows with the
#       bO pcrec of r69time/build-2e68a0b40 (O = c51bc6c0a, the jobs' O) -> $S/ob/c/O/
#   (3) objects, as the jobs' `so` step builds placement 0: `.p2align 6` + `.skip 0` prefix, `gcc -O2 -w -shared -fPIC -I c/ARM`
#       -> $S/p2/so/ID.P2.0.so and $S/ob/so/ID.O.0.so. O for fresh69 / fresh69z = the jobs' own so/ID.O.0.so (r69time / r69ztime)
#   (4) jumps_all.py --mode so (GNU objdump): O vs P2 per draw; every COMPLETE line, every non-ok row, z0090 explicitly, and the
#       taken-branch column (r69br rulings R-0 item 2: Otk/Ntk per row, `jumps_all tk:` counts by set and class wd|z)
#   (5) tar of the listings -> $S/r69br_p2_x86.tgz
# Env overrides exist ONLY for the lane's Mac dry run (M S WT CC OBJDUMP MODE J P2BIN OB OBZ NOFETCH); main sets none of them.
set -u
P2SHA=6def6554c75699f5b5f664985d411d98adb9cd08
B69SHA=fc6e8b9b32474defd35ff9694ab66aefbe550262d2cbc9b5df0e93515aaf338e
M=${M:-/home/pcrec/projects/pcrec}
S=${S:-/var/tmp/pcrec-pcrec/scratch/r69br}
WT=${WT:-$M/worktrees/r69b-p2}
CC=${CC:-gcc} OBJDUMP=${OBJDUMP:-objdump} MODE=${MODE:-so} J=${J:-12}
OB=${OB:-/var/tmp/pcrec-pcrec/scratch/r69time/build-2e68a0b40}    # fresh69's O (c/O, so/ID.O.0.so) and the bO pcrec
OBZ=${OBZ:-/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40} # fresh69z's O
mkdir -p "$S/tmp" || exit 1; export TMPDIR=$S/tmp
if command -v sha256sum >/dev/null 2>&1; then S256=(sha256sum); else S256=(shasum -a 256); fi
say() { echo "== r69br $(date +%H:%M:%S) $*"; }
# (0)
if [ -z "${NOFETCH:-}" ]; then git -C "$M" fetch -q origin lane/memfn-r69br || exit 1; REF=FETCH_HEAD; else REF=${NOFETCH}; fi
git -C "$M" show "$REF:docs/dev/lanes/r69br_evidence/jumps_all.py" > "$S/jumps_all.py" || exit 1
git -C "$M" show "$REF:docs/dev/lanes/r69br_evidence/fresh69b.tsv" > "$S/fresh69b.tsv" || exit 1
for f in fresh69 fresh69z; do git -C "$M" show "$REF:docs/dev/lanes/r69b_evidence/$f.tsv" > "$S/$f.tsv" || exit 1; done
h=$("${S256[@]}" < "$S/fresh69b.tsv" | cut -d' ' -f1); [ "$h" = "$B69SHA" ] || { echo "fresh69b.tsv sha256 $h, not $B69SHA"; exit 1; }
say "reader $("${S256[@]}" < "$S/jumps_all.py" | cut -c1-16) rows $(cat "$S"/fresh69.tsv "$S"/fresh69z.tsv "$S"/fresh69b.tsv | wc -l | tr -d ' ')"
python3 -I -B "$S/jumps_all.py" --selftest > "$S/selftest.txt" 2>&1; tail -1 "$S/selftest.txt"
CHK=("$OB/c/O/g0000.c" "$OBZ/c/O/z0000.c" "$OB/bO/pcrec"); [ "$MODE" = so ] && CHK+=("$OB/so/g0000.O.0.so" "$OBZ/so/z0000.O.0.so")
for x in "${CHK[@]}"; do [ -e "$x" ] || { echo "missing $x"; exit 1; }; done
# (1)
if [ -n "${P2BIN:-}" ]; then PC=$P2BIN; say "P2 pcrec given: $PC"
else
  if [ -d "$WT" ]; then
    [ "$(git -C "$WT" rev-parse HEAD)" = "$P2SHA" ] || { echo "$WT exists and is not at $P2SHA"; exit 1; }
  else
    git -C "$M" worktree add -q --detach "$WT" "$P2SHA" || exit 1
  fi
  say "make -j$J all in $WT"
  make -C "$WT" -s -j"$J" CC="$CC" all > "$S/build_p2.log" 2>&1 || { tail -20 "$S/build_p2.log"; exit 1; }
  PC=$WT/build/pcrec
fi
[ -x "$PC" ] || { echo "no $PC"; exit 1; }
# (2)
emit() { # PCREC OUTDIR TSV...: OUTDIR/ID.c for every row
  python3 -I -B - "$@" <<'EOF'
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
pc, d = sys.argv[1:3]; os.makedirs(d, exist_ok=True)
args = lambda a: [] if a in ('', '-') else [x.replace('_', ' ') for x in a.split()]          # u2time_lib.args
unesc = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')            # u2time_lib.unesc
R = [l.rstrip('\n').split('\t') for t in sys.argv[3:] for l in open(t, encoding='latin-1') if l.strip()]
def one(f):
    r = subprocess.run([pc, '-p', 'rx', '--features', 'all', *args(f[4]), '-o', os.path.join(d, f[0] + '.c'), '--pattern', unesc(f[3])],
                       capture_output=True, timeout=120)
    return f[0], r.returncode, r.stderr.decode('latin-1')[-200:].strip()
with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as ex:
    out = list(ex.map(one, R))
for i, rc, e in out:
    if rc: print('EMIT FAILED', i, rc, e)
print('emit: COMPLETE %s rows %d failed %d' % (d, len(out), sum(1 for x in out if x[1])))
EOF
}
export J
say "emit P2 (593) and O for fresh69b (270)"
emit "$PC" "$S/p2/c/P2" "$S/fresh69.tsv" "$S/fresh69z.tsv" "$S/fresh69b.tsv" || exit 1
emit "$OB/bO/pcrec" "$S/ob/c/O" "$S/fresh69b.tsv" || exit 1
# (3)
mkso() { # DIR ARM ID: placement 0 as the jobs' mkso builds it
  { printf '__asm__(".text\\n.p2align 6\\n.skip %d,0x90\\n");\n' 0; cat "$1/c/$2/$3.c"; } > "$1/so/$3.$2.0.c"
  $CC -O2 -w -shared -fPIC -I "$1/c/$2" -o "$1/so/$3.$2.0.so" "$1/so/$3.$2.0.c" || echo "SO FAILED $1 $2 $3"; }
export -f mkso; export CC
mkdir -p "$S/p2/so" "$S/ob/so" || exit 1
say "compile $CC -O2 -shared: P2 593, O(fresh69b) 270"
{ cut -f1 "$S/fresh69.tsv" "$S/fresh69z.tsv" "$S/fresh69b.tsv" | sed "s|^|$S/p2 P2 |"; cut -f1 "$S/fresh69b.tsv" | sed "s|^|$S/ob O |"; } |
  xargs -P "$J" -L1 bash -c 'mkso $0 $1 $2' > "$S/so.log" 2>&1
grep -c 'SO FAILED' "$S/so.log" | sed 's/^/so failures: /'
echo "objects: P2 $(find "$S/p2/so" -name '*.so' | wc -l | tr -d ' ') O(fresh69b) $(find "$S/ob/so" -name '*.so' | wc -l | tr -d ' ')"
# (4)
JA=(python3 -I -B "$S/jumps_all.py" -j "$J" --mode "$MODE")
[ "$MODE" = so ] || [ "$MODE" = obj ] && JA+=(--objdump "$OBJDUMP")
[ "$MODE" = s ] || [ "$MODE" = obj ] && JA+=(--cc "$CC")
for p in fresh69:"$OB" fresh69z:"$OBZ" fresh69b:"$S/ob"; do
  L=${p%%:*} O=${p#*:}
  say "jumps_all $L: O=$O P2=$S/p2"
  timeout 1800 "${JA[@]}" --work "$S/w-$L" "$O:O" "$S/p2:P2" "$S/$L.tsv" > "$S/$L.p2.txt" 2> "$S/$L.p2.err"
  echo "  rc $? err-lines $(wc -l < "$S/$L.p2.err" | tr -d ' ')"
done
echo "--- COMPLETE lines"
for L in fresh69 fresh69z fresh69b; do printf '%-9s ' "$L"; tail -1 "$S/$L.p2.txt"; done
echo "--- every non-ok row (id wt site O N VERDICT Otk Ntk)"
grep -hv -e '^#' -e '^jumps_all:' "$S"/fresh69.p2.txt "$S"/fresh69z.p2.txt "$S"/fresh69b.p2.txt | awk -F'\t' '$2 != "#" && $6 !~ /^ok/' | cut -f1-8
echo "--- z0090 (and z0071, the history test's row)"
grep -h -e '^z0090' -e '^z0071' "$S/fresh69z.p2.txt" || echo "z0090: NO LINE"
echo "--- taken-branch shape (R-0 items 2/3): which branch a non-stop byte takes, O and P2; END = the loop-bound test,"
echo "    BYTE = the class test, BOTH = some byte takes both or bytes differ, NONE = no conditional taken; per set and class"
grep -h '^jumps_all tk:' "$S"/fresh69.p2.txt "$S"/fresh69z.p2.txt "$S"/fresh69b.p2.txt
# (5)
tar -C "$S" -czf "$S/r69br_p2_x86.tgz" selftest.txt fresh69.p2.txt fresh69z.p2.txt fresh69b.p2.txt fresh69.p2.err fresh69z.p2.err \
  fresh69b.p2.err so.log && echo "tar: $S/r69br_p2_x86.tgz $("${S256[@]}" < "$S/r69br_p2_x86.tgz" | cut -c1-16)"
