#!/usr/bin/env bash
# r70why timing_cmd.sh: the ONE-CHANGE hand timings (cause.md section 3's predictions, committed before this runs), main's Linux box.
# ONE command, from THIS lane's checkout, box quiet (it refuses at a 1-minute load over 1.5 and stops if the load rises):
#   bash docs/dev/lanes/r70why_evidence/timing_cmd.sh
# Reads the night run's gcc leg dir NR=$PCREC_TMPDIR/scratch/r70time/gcc (read only: x0..x3, drv.o, pads, ta/tb/tn.o, tn.c).
# Runs the plan files beside it (plan_text.tsv; plan_code.tsv when present) through tcheck.py: the night's driver, direct calls,
# `setarch -R taskset -c 6`, 9 rounds of >= 50 ms a unit, placements 0-3, one process at a time. Writes ONLY under
# $OUT=$PCREC_TMPDIR/scratch/r70why/timing/ (times.tsv, variant objects and their -g -S, log) and the tarball r70why_timing.tar.xz.
# Bounded by timeout 5400 (estimate ~15 min). Completion line: `tcheck COMPLETE`.
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [ "${R70W_INNER:-}" != 1 ]; then R70W_INNER=1 exec timeout 5400 bash "${BASH_SOURCE[0]}"; fi
: "${PCREC_TMPDIR:=/var/tmp/pcrec-$(id -un)}"
NR=$PCREC_TMPDIR/scratch/r70time/gcc; OUT=$PCREC_TMPDIR/scratch/r70why/timing
[ -d "$NR" ] || { echo "r70why: no night leg dir $NR" >&2; exit 1; }
[ ! -e "$OUT/times.tsv" ] || { echo "r70why: $OUT/times.tsv exists (a run already): move it aside first" >&2; exit 1; }
mkdir -p "$OUT/tmp" || exit 1; export TMPDIR=$OUT/tmp
l=$(cut -d' ' -f1 /proc/loadavg); awk -v l="$l" 'BEGIN{exit !(l <= 1.5)}' || { echo "r70why: load $l > 1.5: refused"; exit 75; }
{ date -Is; uname -n; gcc --version | head -1; cat /proc/loadavg; git -C "$H" rev-parse HEAD; } > "$OUT/env.txt"
for p in "$H/plan_text.tsv" "$H/plan_code.tsv"; do
  [ -f "$p" ] || continue
  python3 -I "$H/tcheck.py" "$NR" "$OUT" "$p" 2>&1 | tee -a "$OUT/log.txt"
  [ "${PIPESTATUS[0]}" = 0 ] || { echo "r70why: tcheck failed on $p" | tee -a "$OUT/log.txt"; exit 1; }
done
cat /proc/loadavg >> "$OUT/env.txt"
tar -C "$OUT" -cJf "$OUT/r70why_timing.tar.xz" times.tsv log.txt env.txt $(cd "$OUT" && ls -d var 2>/dev/null) && ls -la "$OUT/r70why_timing.tar.xz"
