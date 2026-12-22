#!/usr/bin/env bash
# 350-dfacost-timing: wall time of table-DFA walks by footprint and by layout option (studies/dfa_cost, D213).
# Quiet-gated, one core, no compile inside the timed part. The owner cleared the night of 2026-12-21
# (rulings R-1); the manager queues it, not before 01:00, after main-unit4-retime.
set -u
TREE=/home/pcrec/projects/pcrec/worktrees/dfacost
S=/var/tmp/pcrec-pcrec/scratch/dfacost; D=$TREE/studies/dfa_cost; OUT=$S/timing
case "${1:-}" in
    --dry-run)
        [ -x "$S/walk.timed" ] && [ -s "$S/m/machines.tsv" ] && [ -s "$S/check.out" ] && [ -s "$S/trace_all.tsv" ] && [ -s "$S/count.tsv" ] || { echo "missing walk.timed, machines or check.out" >&2; exit 1; }
        tail -1 "$S/check.out" | grep -q '^RESULT: PASS' || { echo "answers check is not PASS" >&2; exit 1; }
        n=$(cat "$D/time_rows.expected") || exit 1
        echo "would run: $D/time.sh $S/walk.timed $S/m $OUT 9 6, then analyze.py"
        echo "boxqueue: not-before 2026-12-22T01:00"
        echo "boxqueue: cap 1800"; echo "boxqueue: patience none"; echo "boxqueue: est 960"; echo "boxqueue: idle-ok"
        echo "boxqueue: expect rows=$n log=$OUT/all.tsv lines=^TIME"
        exit 0 ;;
    --ready)
        h=$(date +%H); h=${h#0}
        if [ "${h:-0}" -ge 20 ] || [ "${h:-0}" -lt 1 ]; then echo "owner evening hold 20:00-01:00"; exit 75; fi
        # wait only while the earlier timing job is pending or running (75); green, failed or gone: go on
        bash "${BOXQUEUE:-/home/pcrec/projects/pcrec/scripts/boxqueue}" after main-unit4-retime.job >/dev/null 2>&1; [ $? = 75 ] && { echo "after main-unit4-retime"; exit 75; }
        /home/pcrec/projects/pcrec/scripts/loadshame --present >/dev/null 2>&1 && exit 0
        echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
rm -f "$OUT"/time.*.tsv "$OUT/err" "$OUT/all.tsv"
bash "$D/time.sh" "$S/walk.timed" "$S/m" "$OUT" 9 6 || exit 1
cat "$OUT"/time.[0-9]*.tsv > "$OUT/all.tsv"
python3 -I "$D/analyze.py" "$S/m" "$S/trace_all.tsv" "$S/count.tsv" "$OUT"/time.[0-9]*.tsv > "$OUT/verdict.txt" || exit 1
grep '^A/A' "$OUT/verdict.txt"; [ ! -s "$OUT/err" ]
