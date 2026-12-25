#!/usr/bin/env bash
# again_job.sh -- PAIR timed again with its two repairs, as a box-queue job (D221 addendum 3; protocol and verdict rule in again.py). NOT QUEUED by the lane.
# The manager clears a window with the owner first, then: scripts/boxqueue add <this file>.
# It builds the compiler of the commit named in PAIR_REF (default: this checkout's HEAD) under the temp root, counts nothing again
# (again_counted.tsv is committed) and writes again_raw_<UTC time>.tsv beside again.py (commit it). The verdict is the last line, read by the manager.
set -u
P=/home/pcrec/projects/pcrec     # the queue runs a COPY of this file: absolute paths, the main tree once PAIR has landed
E=$P/docs/dev/lanes/pairland_evidence; [ -s "$E/again.py" ] || E=$P/worktrees/pairfix/docs/dev/lanes/pairland_evidence
R=$(git -C "$E" rev-parse --show-toplevel)
T=/var/tmp/pcrec-$(id -un)/scratch/pairagain
case "${1:-}" in
    --dry-run)
        [ -s "$E/again.py" ] && [ -s "$E/again_counted.tsv" ] || { echo "missing script or counts in $E"; exit 1; }
        echo "boxqueue: cap 3600"; echo "boxqueue: patience none"; echo "boxqueue: est 900"; echo "boxqueue: idle-ok"
        echo "boxqueue: expect none reason=ends VERDICT; read by the manager, not rc"
        exit 0 ;;
    --ready)
        l=$(cut -d. -f1 /proc/loadavg); if [ "$l" -ge 2 ]; then echo "box not quiet: load $l"; exit 75; fi
        if "$R/scripts/loadshame" --present >/dev/null 2>&1; then exit 0; fi
        echo "box not quiet (loadshame --present names a loader)"; exit 75 ;;
esac
mkdir -p "$T" || exit 1
O=$(mktemp -d "$T/run.XXXXXX") || exit 1
C=$(git -C "$R" rev-parse "${PAIR_REF:-HEAD}") || exit 1
git -C "$R" archive -o "$O/src.tar" "$C" && mkdir "$O/src" && tar -xf "$O/src.tar" -C "$O/src" && make -C "$O/src" -j4 > "$O/build.log" 2>&1 || { echo "build failed: $O/build.log"; exit 1; }
taskset -c 7 python3 "$E/again.py" --run "$O/src/build/pcrec" "$O/work" "$C" > "$O/timing.txt" 2>&1; echo "timing rc=$? ($O/timing.txt)"; tail -n 1 "$O/timing.txt"
grep -q '^VERDICT' "$O/timing.txt"
