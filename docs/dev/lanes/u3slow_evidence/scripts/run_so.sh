#!/bin/bash
# run_so.sh ART MODE ITERS [--utf8] FILES... : the bench's own shim.c + artifact as a .so (phase-2 flags),
# driven by drvso; perf stat pinned to one core, nice 19, under watchdog. One TSV line.
set -u
S=/var/tmp/pcrec-pcrec/scratch/u3slow
R=/home/pcrec/projects/pcrec
SHIM=/home/pcrec/projects/pcrec-bench/testees/pcrec/shim.c
art=$1; mode=$2; iters=$3; shift 3
ART=${ARTDIR:-$S/art}
mkdir -p $S/so $S/perfso
[ -x $S/so/drvso ] || gcc -O2 -o $S/so/drvso $S/drvso.c -ldl
lib=$S/so/$art.so
if [ ! -f $lib ] || [ $ART/$art.c -nt $lib ]; then
  gcc -O2 -std=gnu11 -fPIC -shared -w -DPB_ARTIFACT="\"$ART/$art.c\"" -I $ART -o $lib $SHIM || exit 1
fi
out=$S/perfso/$art.$mode.$iters.txt
$R/scripts/watchdog -l u3slow-so-$art -s 300 -m 2g -- \
  taskset -c ${CORE:-5} nice -n 19 perf stat -x, -e instructions:u,cycles:u,branch-misses:u,L1-dcache-load-misses \
  -o $out.perf $S/so/drvso $lib $mode $iters "$@" > $out 2>&1
rc=$?
v() { grep ",$1" $out.perf | head -1 | cut -d, -f1; }
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\trc=%s\n' $art $mode $iters "$(v instructions)" "$(v cycles)" "$(v branch-misses)" "$(v L1-dcache-load-misses)" $rc
