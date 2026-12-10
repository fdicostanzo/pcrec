#!/bin/bash
# run_cell.sh ART_BASENAME MODE ITERS [--utf8] FILES...
# builds drv against art/ART.c and runs perf stat pinned to one core, nice 19, under watchdog.
# prints one TSV line: art mode iters instructions cycles branch-misses L1d-miss LLC-miss
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
R=/home/pcrec/projects/pcrec
art=$1; mode=$2; iters=$3; shift 3
ART=${ARTDIR:-$S/art}
BIN=$S/bin/$art
mkdir -p $S/bin $S/perf
if [ ! -x $BIN ] || [ $ART/$art.c -nt $BIN ]; then
  gcc -O2 -w -include $ART/$art.h -o $BIN $S/drv.c $ART/$art.c || exit 1
fi
out=$S/perf/$art.$mode.$iters.txt
$R/scripts/watchdog -l u3slow-$art -s 300 -m 2g -- \
  taskset -c ${CORE:-5} nice -n 19 perf stat -x, -e instructions:u,cycles:u,branch-misses:u,L1-dcache-load-misses,LLC-load-misses \
  -o $out.perf $BIN $mode $iters "$@" > $out 2>&1
rc=$?
v() { grep ",$1" $out.perf | head -1 | cut -d, -f1; }
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\trc=%s\n' $art $mode $iters "$(v instructions)" "$(v cycles)" "$(v branch-misses)" "$(v L1-dcache-load-misses)" "$(v LLC-load-misses)" $rc
