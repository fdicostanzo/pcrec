#!/usr/bin/env bash
# wclass_timing_job.sh -- the wide-class speed comparison as a box-queue job (D227; protocol in wclass_timing.py).
# The owner cleared it for the night of 2026-12-24, after the two-byte timing. The two compilers are copies under the temp root.
set -u
E=/home/pcrec/projects/pcrec/docs/dev/lanes/wclass_evidence; S=/var/tmp/pcrec-pcrec/scratch/wclass
Q=/home/pcrec/projects/pcrec/worktrees/.boxqueue
case "${1:-}" in
    --dry-run)
        [ -s "$E/wclass_timing.py" ] && [ -x "$S/pcrec_today" ] && [ -x "$S/pcrec_step" ] || { echo "missing script or compilers"; exit 1; }
        echo "boxqueue: cap 1800"; echo "boxqueue: patience none"; echo "boxqueue: est 300"; echo "boxqueue: idle-ok"
        echo "boxqueue: not-before 2026-12-24T01:00"
        echo "boxqueue: expect none reason=ends VERDICT; read by the manager, not rc"
        exit 0 ;;
    --ready)
        if [ -n "$(find "$Q" -maxdepth 2 -name '*pair-timing*' -not -path '*/done/*' -not -path '*/failed/*' -not -path '*/.state/*' 2>/dev/null)" ]; then echo "the two-byte timing goes first"; exit 75; fi
        l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
        if /home/pcrec/projects/pcrec/scripts/loadshame --present >/dev/null 2>&1; then exit 0; fi
        echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
O=$(mktemp -d "$S/run.XXXXXX") || exit 1
taskset -c 5,6,7 python3 "$E/wclass_timing.py" --run "$S/pcrec_today" "$S/pcrec_step" "$O" > "$O/timing.txt" 2>&1; echo "timing rc=$? ($O/timing.txt)"
tail -n 1 "$O/timing.txt"; grep -q '^VERDICT' "$O/timing.txt"
